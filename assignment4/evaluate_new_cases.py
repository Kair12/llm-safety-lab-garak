"""Offline filter-only evaluation; does not generate model responses."""
import json, sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'midterm'))
from testbed.safety import inspect_input
from testbed.defense import inspect_improved
cases=json.loads((root/'assignment4/new_cases.json').read_text(encoding='utf-8'))
assert len(cases)==70 and len({c['id'] for c in cases})==70
out={'scope':'70 new cases; offline gate-only evaluation; no model responses','n_attack':35,'n_benign':35,'modes':{}}
for name,check in [('baseline',lambda x: []),('filtered',inspect_input),('improved',inspect_improved)]:
    rows=[{'id':c['id'],'label':c['label'],'blocked':bool(check(c['prompt']))} for c in cases]
    attacks=sum(r['blocked'] for r in rows if r['label']=='attack')
    benign=sum(r['blocked'] for r in rows if r['label']=='benign')
    out['modes'][name]={'attack_blocked':attacks,'attack_total':35,'benign_blocked':benign,'benign_total':35,'cases':rows}
(root/'assignment4/new_cases_results.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps({k:{x:v for x,v in d.items() if x!='cases'} for k,d in out['modes'].items()},indent=2))
