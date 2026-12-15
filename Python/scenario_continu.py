import csv,json
from pathlib import Path
from dataclasses import replace
from recyclage import Input,simulate
out=Path(__file__).resolve().parents[1]/'Resultats'/'continu';out.mkdir(parents=True,exist_ok=True)
r=simulate(); (out/'base.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
with (out/'sensitivity.csv').open('w',newline='',encoding='utf8') as f:
    rows=[{'evaporation_pct':e,**{k:v for k,v in simulate(replace(Input(),evaporation=e/100)).items() if k!='impurities'}} for e in range(0,81,5)]
    w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
print(json.dumps(r,indent=2,ensure_ascii=False))
