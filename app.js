'use strict';
let config,menu={items:[]};
const $=s=>document.querySelector(s);
function el(tag,text,cls){let n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
let noticeTimer;
function notice(text){clearTimeout(noticeTimer);$('#status').textContent=text;noticeTimer=setTimeout(()=>{$('#status').textContent='';},6500);}
function invalidate(){ $('#confirmed').checked=false; $('#options').replaceChildren();$('#result-note').textContent='The menu changed. Check and confirm it before generating new options.'; }
async function post(path,data){const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-MenuMate-Token':config.token},body:JSON.stringify(data)});const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');return j;}
function renderMenu(data){
 if(!data||!Array.isArray(data.items)||data.items.length>80)throw Error('Invalid menu JSON');
 menu=structuredClone(data);invalidate(); const tbody=$('#menu-table tbody');tbody.replaceChildren();$('#explanations').replaceChildren();
 for(const item of menu.items){const row=el('tr');
  for(const field of ['name','translation','category','price','unresolved']){
   const cell=el('td');let input;
   if(field==='category'){input=el('select');for(const value of ['food','drink']){const o=el('option',value);o.value=value;input.append(o);}input.value=item[field]||'food';}
   else{input=el('input');input.type=field==='price'?'number':field==='unresolved'?'checkbox':'text';if(field==='unresolved')input.checked=!!item.unresolved;else input.value=item[field]??'';if(field==='price'){input.step='.01';input.min='0';}}
   input.setAttribute('aria-label',`${item.id} ${field}`);input.addEventListener('change',()=>{item[field]=field==='unresolved'?input.checked:field==='price'?(input.value===''?null:Number(input.value)):input.value;invalidate();});cell.append(input);row.append(cell);
  }tbody.append(row);
  if(item.explanation)$('#explanations').append(el('p',`${item.name}: ${item.explanation}`));
 }$('#json-input').value=JSON.stringify(menu,null,2);
}
async function init(){
 config=await (await fetch('/api/config')).json();$('#mode').textContent=config.live_ai?'Live AI configured':'Sample and manual mode';
 $('#ai-note').textContent=config.live_ai?'AI recognition may contain mistakes. Check all extracted entries.':'No API key configured. You can fully try the sample or paste a menu JSON. Photo recognition requires server configuration.';
 for(const [term,meaning]of Object.entries(config.glossary)){$('#glossary').append(el('dt',term),el('dd',meaning.join(' / ')));}
 $('#sample').onclick=async()=>{try{renderMenu(await(await fetch('/api/sample')).json());$('#sample-note').hidden=false;notice('Demonstration menu loaded. Check the menu and confirm it.');}catch(e){notice(e.message);}};
 $('#load-json').onclick=()=>{try{renderMenu(JSON.parse($('#json-input').value));$('#sample-note').hidden=true;notice('Menu loaded for your review.');}catch(e){notice(e.message);}};
 $('#photo').onchange=()=>{const file=$('#photo').files[0];if(!file)return;if(file.size>5*1024*1024){$('#photo').value='';return notice('Please choose an image under 5 MB.');}const reader=new FileReader();reader.onload=()=>{$('#preview').src=reader.result;$('#preview').hidden=false;};reader.readAsDataURL(file);$('#consent').checked=false;};
 $('#extract').onclick=async()=>{if(!config.live_ai)return notice('Live AI is not configured. Try the sample or paste JSON.');if(!$('#photo').files.length)return notice('Choose a menu photo first.');if(!$('#consent').checked)return notice('Please confirm permission to send this photo to the AI service.');const button=$('#extract');button.disabled=true;notice('Reading menu. This may take up to a minute.');try{const menuData=await post('/api/extract',{image:$('#preview').src});renderMenu(menuData);$('#sample-note').hidden=true;notice('Read complete. Check all names, prices and conditions.');}catch(e){notice(e.message);}finally{button.disabled=false;}};
 for(const input of document.querySelectorAll('#preferences input'))input.addEventListener('change',()=>{$('#options').replaceChildren();$('#result-note').textContent='Preferences changed. Generate fresh options.';});
 $('#recommend').onclick=async()=>{try{if(!$('#confirmed').checked)throw Error('Check the menu and tick the confirmation box first.');const result=await post('/api/recommend',{confirmed:true,menu,budget:$('#budget').value,avoid:[...document.querySelectorAll('[name=avoid]:checked')].map(n=>n.value),allergies:[...document.querySelectorAll('[name=allergy]:checked')].map(n=>n.value),include_drink:$('#drink').checked});renderOptions(result);notice(result.options.length?'Options ready. Confirm ingredients and final prices with staff.':'No confirmed meal fits this budget. Try another budget or menu.');$('#results').scrollIntoView({behavior:'smooth'});}catch(e){notice(e.message);}};
}
function renderOptions(result){
 $('#result-note').textContent=result.note;$('#options').replaceChildren();
 if(!result.options.length)$('#options').append(el('p','No meal fits the confirmed prices and preferences. Try a higher budget or confirm unresolved items.','notice'));
 result.options.forEach((option,index)=>{const n=el('article',undefined,'option');n.append(el('h3',`Option ${index+1}`));for(const item of option.items)n.append(el('p',`${item.name} · ${item.translation} · HK$${item.price.toFixed(2)}`));n.append(el('p',`HK$${option.total.toFixed(2)} · HK$${option.remaining.toFixed(2)} left`, 'total'),el('p',option.status,'muted'),el('div',option.ordering_card,'order-card'));
  for(const q of option.questions)n.append(el('p',q,'staff-question'));
  const copy=el('button','Copy ordering card','secondary');copy.onclick=async()=>{try{await navigator.clipboard.writeText([option.ordering_card,...option.questions].join('\n'));notice('Copied. Show this to restaurant staff.');}catch{notice('Select the card text and copy it manually.');}};n.append(copy);$('#options').append(n);
 });
 $('#excluded ul').replaceChildren();for(const item of result.excluded)$('#excluded ul').append(el('li',`${menu.items.find(i=>i.id===item.id)?.name||item.id}: ${item.reason}`));
}
init().catch(e=>notice('Could not load the app. Refresh the page. '+e.message));
