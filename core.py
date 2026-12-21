"""Menu validation and recommendation. Pure Python, no API dependency."""
from decimal import Decimal, InvalidOperation
from itertools import combinations

MAX_ITEMS = 80
GLOSSARY = {
    '走青': ('No spring onion or coriander garnish', '不要葱花或芫荽配料'),
    '少甜': ('Less sweet. Does not mean sugar free.', '少加糖，不代表无糖'),
    '走冰': ('No ice. A different price may apply.', '不要冰，价格可能不同'),
    '飛沙走奶': ('No sugar and no milk, commonly used for tea or coffee', '茶或咖啡不加糖、不加奶'),
    '凍飲加': ('Extra charge for changing to a cold drink', '转冻饮需另加费用'),
    'A餐': ('Set A. Its contents depend on this menu.', 'A套餐，内容以这张菜单为准'),
}


def money(value):
    if value is None or value == '': return None
    if isinstance(value, bool): raise ValueError('Price must be a number')
    try:
        d = Decimal(str(value))
    except InvalidOperation:
        raise ValueError('Invalid price')
    if not d.is_finite() or d < 0 or d > 10000 or d.as_tuple().exponent < -2:
        raise ValueError('Use a non-negative HKD price with at most two decimals')
    return int(d * 100)


def validate_menu(raw):
    if not isinstance(raw, dict) or not isinstance(raw.get('items'), list):
        raise ValueError('Expected an object with an items list')
    if not 1 <= len(raw['items']) <= MAX_ITEMS: raise ValueError('Menu must have 1 to 80 items')
    seen=set(); items=[]
    for row in raw['items']:
        if not isinstance(row,dict): raise ValueError('Each item must be an object')
        ident=str(row.get('id','')).strip()
        name=str(row.get('name','')).strip()
        if not ident or ident in seen or not name or len(name)>200: raise ValueError('Invalid item name or duplicate ID')
        seen.add(ident)
        category=row.get('category','food')
        if category not in ['food','drink']: raise ValueError('Category must be food or drink')
        cents=money(row.get('price'))
        price_note=str(row.get('price_note','')).strip()[:400]
        # Sets and surcharges must be resolved by a person, never silently added.
        unresolved=bool(row.get('unresolved',False)) or cents is None
        items.append(dict(id=ident,name=name,translation=str(row.get('translation',''))[:400],
                          explanation=str(row.get('explanation',''))[:800],category=category,
                          price=None if cents is None else cents/100,price_note=price_note,
                          unresolved=unresolved))
    return dict(items=items,notes=str(raw.get('notes',''))[:1500])


def recommend(raw, budget, avoid=None, allergies=None, include_drink=True):
    menu=validate_menu(raw)
    cents=money(budget)
    if cents is None or cents<=0: raise ValueError('Budget must be greater than zero')
    avoid=avoid or []
    allergies=allergies or []
    allowed_avoid={'beef':('牛','beef'),'pork':('豬','猪','pork'),'seafood':('魚','鱼','蝦','虾','蟹','海鮮','seafood','fish','shrimp')}
    if any(a not in allowed_avoid for a in avoid): raise ValueError('Unsupported preference')
    if any(a not in ['peanut','milk','egg','wheat','soy','sesame'] for a in allergies): raise ValueError('Unsupported allergy')
    excluded=[]; eligible=[]
    for item in menu['items']:
        text=(item['name']+' '+item['translation']).lower()
        conflicts=[a for a in avoid if any(t in text for t in allowed_avoid[a])]
        if item['unresolved']:
            excluded.append(dict(id=item['id'],reason='Confirm the price or set conditions first'))
        elif conflicts:
            excluded.append(dict(id=item['id'],reason='Named ingredient conflicts with: '+', '.join(conflicts)))
        else: eligible.append(item)
    foods=[i for i in eligible if i['category']=='food']
    drinks=[i for i in eligible if i['category']=='drink'] if include_drink else []
    options=[]
    for count in [1,2]:
        for food in combinations(foods,count):
            for drink in [None]+drinks:
                chosen=list(food)+([drink] if drink else [])
                total=sum(money(i['price']) for i in chosen)
                if total>cents: continue
                # Never describe absence of a named ingredient as dietary safety.
                questions=[]
                if avoid: questions.append('請問呢幾樣有冇'+ '、'.join({'beef':'牛肉','pork':'豬肉','seafood':'海鮮'}[x] for x in avoid)+'，包括湯底同醬汁？')
                for allergy in allergies:
                    label={'peanut':'花生','milk':'奶類','egg':'蛋','wheat':'小麥','soy':'大豆','sesame':'芝麻'}[allergy]
                    questions.append(f'我對{label}敏感，請問配料、醬汁或製作過程會唔會接觸到{label}？')
                names='、'.join(i['name'] for i in chosen)
                card=f'唔該，我想要{names}，每樣一份。請問總共係咪港幣{total/100:.2f}元？'
                options.append(dict(ids=[i['id'] for i in chosen],items=chosen,total=total/100,
                                    remaining=(cents-total)/100,needs_staff_confirmation=bool(avoid or allergies),
                                    questions=questions,ordering_card=card,
                                    status='Confirm ingredients with staff' if avoid or allergies else 'Confirm availability and final price'))
    # Prefer one main plus requested drink, then one main alone, then two mains.
    options.sort(key=lambda o:(abs(sum(i['category']=='drink' for i in o['items'])-int(include_drink)),
                               sum(i['category']=='food' for i in o['items']),-o['total'],','.join(o['ids'])))
    return dict(options=options[:5],excluded=excluded,
                note='Prices cover listed standalone items only. Service charges and unlisted extras require staff confirmation. Menu text cannot certify allergen, vegetarian or halal suitability.')


def validate_explanation(result,menu):
    """An LLM may explain known options but cannot add dishes or prices."""
    allowed={i['id'] for i in validate_menu(menu)['items']}
    if not isinstance(result,dict) or not isinstance(result.get('explanations'),list): raise ValueError('Invalid explanation format')
    rows=[]; seen=set()
    for row in result['explanations']:
        ident=row.get('id')
        if ident not in allowed or ident in seen: raise ValueError('Unknown or duplicate dish ID')
        seen.add(ident)
        text=row.get('text')
        if not isinstance(text,str) or len(text)>1000: raise ValueError('Invalid explanation')
        rows.append(dict(id=ident,text=text))
    return rows
