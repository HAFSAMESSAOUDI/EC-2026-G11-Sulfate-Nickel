"""Choi et Azimi 2023, tableaux 5 et 7 (g/kg sec) et figure 4 (g).
Les inventaires croisant mesures et masses sont des estimations."""
import csv
from pathlib import Path
from parametres import M_NI, M_SEL, M_HYDRATE, M_EAU
from math import isclose, isfinite
from modele import F, W, energie
ROOT = Path(__file__).resolve().parents[1]
ELEMENTS = ("Mg","Cu","Zn","Ca","K","Na")

def analyser():
    with (ROOT/"Python/choi_solides.csv").open(encoding="utf8") as f:
        rows = list(csv.DictReader(f,delimiter=";"))
    if len(rows)!=3:
        raise ValueError("Trois solides attendus")
    data = [{k:float(v) for k,v in r.items() if k not in ("source","etape")} for r in rows]
    if any(not isfinite(x) or x<0 for d in data for x in d.values()):
        raise ValueError("Mesure invalide")
    titres = [["Solide","Mg","Cu","Zn","Ca","K","Na","Somme"]]
    bilan = [["Solide","Ni (g)","Mg (mg)","Cu (mg)","Zn (mg)","Baisse Mg (titre, %)","Baisse Mg (masse, %)"]]
    for i,(r,d) in enumerate(zip(rows,data)):
        nom = r["etape"]
        t = [round(1000*d[k],6) for k in ELEMENTS]
        titres.append([nom,*[f"{x:g}" for x in t],f"{sum(t):g}"])
        inv = [d["solide_g"]*d[k] for k in ELEMENTS[:3]]
        delta = ["—","—"] if not i else [f"{100*(1-d['Mg']/avant['Mg']):.2f}",f"{100*(1-inv[0]/ancien_mg):.2f}"]
        bilan.append([nom,d["Ni_figure_g"],*[f"{x:.3f}" for x in inv],*delta])
        avant,ancien_mg=d,inv[0]
    for name,table in [("teneurs",titres),("inventaires",bilan)]:
        with (ROOT/f"Resultats/{name}.csv").open("w",encoding="utf8",newline="") as file:
            csv.writer(file).writerows(table)
    return data

def cristallisation(titre,evap=60):
    """Modèle binaire sans pertes avant filtration. Titre du liquide en g Ni/kg."""
    masse = F-energie(evap)[0]
    fraction = M_NI/(M_HYDRATE)
    c = titre/1000
    if not 0<c<fraction:
        raise ValueError("Titre hors domaine")
    sec = (133.4-masse*c)/(fraction-c)
    if not 0<=sec<=masse or sec*(1-M_SEL/(M_HYDRATE))>W-energie(evap)[0]:
        raise ValueError("Incompatible avec les bilans Ni et eau")
    return sec

if __name__=="__main__":
    data=analyser()
    print("Ni théorique (g/kg)",1000*M_NI/(M_HYDRATE))
    print("Cristaux avant lavage (g)",cristallisation(134.13))
    print("Titre requis pour 208,4 g",(133.4-46.5)/(F-energie()[0]-208.4)*1000)
    print("Rétention Ni (%)",100*data[-1]["Ni_figure_g"]/data[0]["Ni_figure_g"])
    print("Baisse Mg (%)",100*(1-data[-1]["Mg"]/data[0]["Mg"]))

def graphique():
    with (ROOT/"Resultats/teneurs.csv").open(encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="365" viewBox="0 0 900 365" font-family="Arial" fill="#16374b"><rect width="900" height="365" fill="#f2f7f7"/><text x="24" y="34" font-size="21">Impuretés dans les cristaux secs • mg/kg</text>']
    for j,k in enumerate(("Mg","Cu","Zn")):
        x=180+j*238
        svg.append(f'<text x="{x}" y="80" font-size="19" font-weight="bold">{k}</text>')
        for i,r in enumerate(rows):
            y=105+i*70
            val=float(r[k])
            if not j:
                svg.append(f'<text x="20" y="{y+19}" font-size="16">{r["Solide"]}</text>')
            w=val*0.135
            color=["#526b7b","#197e77","#104d6e"][i]
            svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="26" fill="{color}"/><text x="{x+w+6}" y="{y+19}" font-size="16">{val:g}</text>')
    svg.append('<text x="20" y="329" font-size="15">Échelle commune • Solides après lavage • Choi et Azimi (2023), tableaux 5 et 7</text></svg>')
    (ROOT/"docs/_static/impuretes.svg").write_text("".join(svg),encoding="utf8")

if __name__=="__main__":
    graphique()
