from pathlib import Path
p=Path('index.html')
s=p.read_text(encoding='utf-8')
if 'rules-live.js' in s:
 print('Already patched'); raise SystemExit(0)
assert 'loadRemoteRules();' in s and 'revisionHealth' in s and '</body>' in s, 'Unsupported index.html layout'
s=s.replace('loadRemoteRules();','''window.zvejokApplyRules=function(data){
 rules=data.rules;four=data.four;two=data.two;special=data.special;
 refreshRiverOptions();render();
};''',1)
# Prevent the old, independent status updater from racing the new one.
needle='update();\n})();\n</script></body>'
assert needle in s, 'Status updater not found'
s=s.replace(needle,'/* Status is managed by rules-live.js */\n})();\n</script><script src="rules-live.js?v=3"></script></body>',1)
s=s.replace('2026 m. bendrųjų vidaus vandenų taisyklių santrauka.','Demonstracinė dydžių ir kiekių santrauka (automatiškai neatnaujinama).')
s=s.replace('Šiuo metu automatinis duomenų sinchronizavimas neįjungtas.','Taisyklių duomenys tikrinami internetu.')
p.write_text(s,encoding='utf-8')
print('Patched index.html')
