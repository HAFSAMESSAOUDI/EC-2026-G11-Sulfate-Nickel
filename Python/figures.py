from pathlib import Path
import re,csv
root=Path(__file__).resolve().parents[1]
p=root/'docs/_static'
def start(w,h):
 return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial,sans-serif"><rect width="100%" height="100%" fill="#f0f6f6"/><defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#187566"/></marker></defs>']
def txt(x,y,t,size=16,c="#12364a",anchor="middle"):
 s.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{c}">{t}</text>')
def line(d):s.append(f'<path d="{d}" fill="none" stroke="#187566" stroke-width="2.5" marker-end="url(#arr)"/>')
def box(x,y,a,b,color="#12364a"):
 s.append(f'<rect x="{x}" y="{y}" width="182" height="68" rx="7" fill="{color}"/>')
 txt(x+91,y+26,a,16,"white");txt(x+91,y+49,b,15,"#b6efe2")
s=start(1000,660)
txt(26,35,'01    CONCENTRATION SOUS VIDE',17,'#187566','start')
for i,(a,b) in enumerate([('S01 · Alimentation','1 902,7 g'),('E-101 · Chauffage','25 → 50 °C'),('E-102 / V-101','123 mbar'),('E-103 · Condenseur','S05 · 930,6 g')]):
 x=26+255*i;box(x,65,a,b)
 if i<3:line(f'M{x+182} 99h73')
txt(753,84,'S04',14)
line('M627 133v67');txt(643,171,'S06 · 972,1 g',15,anchor='start')
box(536,200,'P-101 · Reprise','101,3 kPa');line('M536 234H463')
box(281,200,'CR-101 · Maturation','Cible de 50 °C','#187566')
line('M281 234H208');box(26,200,'Lavage · F/D-101','S14 · 208,4 g')
txt(795,223,'02    CRISTALLISATION',16,'#187566','start')
txt(795,247,'ET SÉPARATION',16,'#187566','start')
line('M117 268v118');txt(128,324,'Cristaux bruts',15,anchor='start')
txt(967,322,'03    PURIFICATION EN DEUX ÉTAPES',17,'#187566','end')
for i,(a,b) in enumerate([('Repulpage 1','15 % de solides'),('Lavage · F/D-102','S22 · 179,9 g'),('Repulpage 2','15 % de solides'),('Lavage · F/D-103','S30 · 148,3 g')]):
 x=26+i*255;box(x,386,a,b,'#187566' if i==3 else '#12364a')
 if i<3:line(f'M{x+182} 420h73')
 if i%2==0:
  line(f'M{x+91} 512v-58');txt(x+91,534,['S15 · 1 180,9 g','S23 · 1 019,4 g'][i//2]);txt(x+91,555,'Solution saturée',14)
 else:
  line(f'M{x+91} 454v58');txt(x+91,534,['S19 · Filtrat 1','S27 · Filtrat 2'][i//2]);txt(x+91,555,['1 218,9 g','1 058,8 g'][i//2],14)
txt(26,601,'F/D regroupe filtration et séchage. Les masses sont exprimées par lot.',17,anchor='start')
txt(26,628,'Les eaux de lavage, eaux mères et humidités extraites figurent dans le tableau des courants.',16,anchor='start')
(p/'pfd.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
s=start(850,295)
txt(26,36,'Apport thermique externe estimé à 60 % d’évaporation',21,anchor='start')
for i,row in enumerate(list(csv.reader(open(root/'Resultats/scenarios.csv',encoding='utf8')))[3:7]):
 y=65+i*48;w=float(row[-1])*.23
 txt(71,y+21,row[1]+' %',17,anchor='end')
 s.append(f'<rect x="95" y="{y}" width="{w}" height="29" fill="{("#12364a" if i==0 else "#187566")}"/>')
 txt(108+w,y+21,row[-1].replace('.',',')+' kJ',17,anchor='start')
txt(25,277,'Part de chaleur latente réutilisée  •  Hors auxiliaires',16,anchor='start')
(p/'energie.svg').write_text(''.join(s)+'</svg>',encoding='utf8')
log=(root/'Resultats/solve.txt').read_text(encoding='utf8')
assert log.count(' True')==58
data={k:(float(t.replace(',','.'))-273.15,float(pr)/1000) for k,m,pr,t in re.findall(r'(.+?) True  g=(\S+) P=(\d+) T=(\S+)',log)}
with open(root/'Resultats/courants.csv','w',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','Courant','g/lot','°C simulés','kPa abs.','Nature visée'])
 for i,(k,m) in enumerate(list(csv.reader(open(root/'DWSIM/flux.csv',encoding='utf-8-sig'),delimiter=';'))[1:],1):
  t,pr=data[k];nature='Solution' if i in [1,2,6,7,11,15,19,23,27] else 'Suspension' if i in [8,10,16,18,24,26] else 'Gâteau humide' if i in [12,20,28] else 'Hexahydrate' if i in [14,22,30] else 'Diphasique' if i==3 else 'Vapeur' if i in [4,13,21,29] else 'Eau liquide'
  w.writerow([f'S{i:02}',k,round(float(m.replace(',','.')),3),round(t,2),pr,nature])


