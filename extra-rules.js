(()=>{'use strict';
const panel=document.getElementById('rulePanel');if(!panel)return;
const box=document.createElement('section');box.className='card';box.id='fullRules';box.innerHTML='<h2>📚 Papildomi taisyklių duomenys</h2><p id="extraState">Kraunami duomenys...</p><div id="extraContent"></div>';
panel.append(box);
const content=document.getElementById('extraContent'),state=document.getElementById('extraState');
function section(title){const d=document.createElement('details');const s=document.createElement('summary');s.textContent=title;d.append(s);content.append(d);return d}
function line(parent,text){const p=document.createElement('p');p.textContent=text;parent.append(p)}
function show(d){content.replaceChildren();
 const sizes=d.sizes_cm||{};const limits=d.catch_limits||{};const annex=d.annexes||{};
 if(Object.keys(sizes).length){const x=section('Žuvų dydžiai');for(const [name,v] of Object.entries(sizes))line(x,name+': '+(v.min||0)+' cm'+(v.max?' – '+v.max+' cm':' ir daugiau')+(v.exception?' ('+v.exception+')':''));}
 if(Object.keys(limits).length){const x=section('Laimikio kiekiai');for(const [name,n] of Object.entries(limits.fish_per_trip||{}))line(x,name+': '+n+' vnt.');line(x,'Bendras nurodytų rūšių limitas: '+limits.combined_limit+' vnt.; svoris: '+limits.weight_kg+' kg, Kuršių mariose '+limits.weight_kg_kursiu_marios+' kg. Taikomos išimtys.');}
 for(const [id,a] of Object.entries(annex)){const x=section(id+' priedas');if(a.period)line(x,'Laikotarpis: '+a.period.join(' – '));if(a.rule)line(x,a.rule);for(const item of (a.items||[]))line(x,Array.isArray(item)?item.join(': '):item);if(a.waterbodies)line(x,'Telkiniai: '+a.waterbodies.join(', '));if(a.conditions)line(x,a.conditions);for(const item of a.exceptions||[])line(x,item);if(a.entries)line(x,'Įrašų skaičius: '+a.entries+'; detalūs duomenys pateikiami upių sąraše.');}
 state.textContent='⚠️ Informacija iš '+(d.edition||'nežinomos')+' redakcijos struktūruoto rinkinio. Teisinis aktualumas nepatvirtintas.';
}
async function sync(){try{const r=await fetch('rules-data.json?v='+Date.now(),{cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();if(d.schema_version!==2)throw Error('Schema');show(d)}catch(e){state.textContent='⚠️ Papildomų taisyklių nepavyko įkelti.'}}
sync();window.addEventListener('online',sync);document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync()});
})();
