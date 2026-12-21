import copy
import json
import random
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'app'))
from core import money,recommend,validate_menu,validate_explanation
from ai import extract_image

class MenuTests(unittest.TestCase):
    def setUp(self): self.menu=json.loads((ROOT/'app/sample_menu.json').read_text(encoding='utf-8'))
    def test_sample_budget(self):
        result=recommend(self.menu,60,['beef'],[],True)
        self.assertTrue(result['options'])
        for o in result['options']:
            self.assertLessEqual(o['total'],60)
            self.assertNotIn('M2',o['ids'])
            self.assertNotIn('M5',o['ids'])
            self.assertTrue(o['needs_staff_confirmation'])
    def test_source_membership(self):
        allowed={i['id'] for i in self.menu['items']}
        for o in recommend(self.menu,100)['options']: self.assertTrue(set(o['ids'])<=allowed)
    def test_low_budget(self): self.assertEqual(recommend(self.menu,1)['options'],[])
    def test_no_drink(self):
        for o in recommend(self.menu,60,include_drink=False)['options']:
            self.assertTrue(all(i['category']=='food' for i in o['items']))
    def test_exact_boundary(self):
        r=recommend(self.menu,56,['beef'],include_drink=True)
        self.assertEqual(r['options'][0]['total'],56)
    def test_unknown_price_excluded(self):
        for i in self.menu['items']: i['price']=None
        self.assertFalse(recommend(self.menu,100)['options'])
    def test_conditions_excluded(self):
        self.menu['items'][0]['unresolved']=True
        for o in recommend(self.menu,60)['options']: self.assertNotIn('M1',o['ids'])
    def test_decimal(self): self.assertEqual(money('0.29'),29)
    def test_duplicate_ids(self):
        self.menu['items'][1]['id']='M1'
        with self.assertRaises(ValueError):validate_menu(self.menu)
    def test_negative_price(self):
        self.menu['items'][0]['price']=-1
        with self.assertRaises(ValueError):validate_menu(self.menu)
    def test_nonfinite_price(self):
        for v in ['NaN','Infinity','-Infinity']:
            with self.assertRaises(ValueError):money(v)
    def test_fraction_cent(self):
        with self.assertRaises(ValueError):money('.001')
    def test_invalid_category(self):
        self.menu['items'][0]['category']='upgrade'
        with self.assertRaises(ValueError):validate_menu(self.menu)
    def test_empty_menu(self):
        with self.assertRaises(ValueError):validate_menu({'items':[]})
    def test_zero_budget(self):
        with self.assertRaises(ValueError):recommend(self.menu,0)
    def test_allergen_questions(self):
        for o in recommend(self.menu,60,allergies=['peanut'])['options']:
            self.assertTrue(o['needs_staff_confirmation'])
            self.assertIn('花生',o['questions'][0])
    def test_unknown_preference(self):
        with self.assertRaises(ValueError):recommend(self.menu,60,['vegan'])
    def test_bounded_menu(self):
        with self.assertRaises(ValueError):validate_menu({'items':self.menu['items']*11})
    def test_injected_explanation_id(self):
        with self.assertRaises(ValueError):validate_explanation({'explanations':[{'id':'INVENTED','text':'Free lobster'}]},self.menu)
    def test_image_format(self):
        import os
        old=os.environ.get('OPENAI_API_KEY')
        os.environ['OPENAI_API_KEY']='test-key-not-used'
        try:
            with self.assertRaises(ValueError):extract_image('data:text/html;base64,AA==')
        finally:
            if old is None:os.environ.pop('OPENAI_API_KEY',None)
            else:os.environ['OPENAI_API_KEY']=old
    def test_random_budget_invariants(self):
        rng=random.Random(550)
        for _ in range(100):
            budget=rng.randint(1,15000)/100
            for o in recommend(self.menu,budget,['beef'],['egg'])['options']:
                self.assertLessEqual(money(o['total']),money(budget))
                self.assertEqual(money(o['total']),sum(money(i['price']) for i in o['items']))
                self.assertEqual(len(o['ids']),len(set(o['ids'])))
                self.assertIn('包括湯底同醬汁',o['questions'][0])

if __name__=='__main__': unittest.main(verbosity=2)
