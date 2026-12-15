(()=>{'use strict';
const el=id=>document.getElementById(id);
const set=(id,text)=>{const n=el(id);if(n)n.textContent=text};
function valid(d){
 if(!d||d.schema_version!==2)return false;
 for(const [k,n] of Object.entries({rules:4,four:2,two:2,special:4})){
  if(!Array.isArray(d[k])||!d[k].every(r=>Array.isArray(r)&&r.length===n&&r.every(x=>typeof x==='string'&&x.trim())))return false;
 }
 return true;
}
async function sync(){
 try{
  const token=Date.now();
  const [a,b]=await Promise.all([
   fetch('rules-data.json?v='+token,{cache:'no-store'}),
   fetch('revision-status.json?v='+token,{cache:'no-store'})
  ]);
  if(!a.ok||!b.ok)throw Error('HTTP '+a.status+'/'+b.status);
  const [d,r]=await Promise.all([a.json(),b.json()]);
  if(!valid(d))throw Error('Neteisinga JSON struktūra');
  if(typeof window.zvejokApplyRules!=='function')throw Error('Nerasta taisyklių sąsaja');
  window.zvejokApplyRules(d);
  const verified=d.status==='verified'&&typeof d.verified_revision==='string'&&
   d.verified_revision===r.revision&&r.status==='no_detected_change'&&Boolean(d.verified_at);
  const message=verified?'✅ Patvirtinti duomenys, redakcija '+r.revision:
   '⚠️ Taisyklių aktualumas nepatvirtintas. Prieš žvejybą tikrink oficialų teisės aktą.';
  set('ruleHealthMain',message);set('revisionHealth',message);
  set('syncStatus','Duomenys atnaujinti iš rules-data.json. '+(d.verified_at?'Patvirtinta: '+d.verified_at:'Patvirtinimo datos nėra')+'.');
 }catch(e){
  set('ruleHealthMain','⚠️ Nepavyko atnaujinti taisyklių: rodoma nepatvirtinta demonstracinė informacija.');
  set('revisionHealth','⚠️ Duomenų patikra nepavyko.');
  set('syncStatus','Nepavyko sinchronizuoti: '+e.message);
 }
}
sync();document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync()});
window.addEventListener('online',sync);
})();
