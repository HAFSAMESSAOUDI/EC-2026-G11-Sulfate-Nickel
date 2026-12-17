"""Écrans du modèle multicomposant. Les modes A et B restent indépendants."""
from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from Python.procede_v2 import (simuler, nickel, ppm, NOMS, TRACES, LIMITES, ENTREES, SORTIES)
from Python.analyse import xlsx
from Python.suivi_v2 import OPERATIONS, repartition, residus, synthese, energie

ROOT = Path(__file__).resolve().parents[1]
CAS = ["R25 · Retour 25 %", "R00 · Sans retour", "Essai personnalisé"]
CODES = {"PR01":"Produit NiSO₄·6H₂O","RJ01":"Liqueurs et impuretés","F01":"Solution brute",
         "A01":"Solution épurée","J01":"Rejet du polissage","M01":"Concentré",
         "C01":"Cristaux bruts","P01":"Purge","R02":"Retour","D01":"Condensat",
         "C13":"Cristaux secs","H03":"Eau libre"}

def tableau(df):
    st.dataframe(df,hide_index=True,width="stretch")

def fmt(v,n=2):
    return f"{v:,.{n}f}".replace(","," ").replace(".",",")

def parametres():
    st.session_state.setdefault("v2_params",(25,99.5,60.,133.4/.07011))
    choix = st.sidebar.selectbox("Scénario V2",CAS,key="cas_v2")
    if choix == CAS[2]:
        r,p,e,f = st.session_state.v2_params
        with st.sidebar.form("v2_reglages"):
            r = st.slider("Retour (%)",0,50,int(r))
            p = st.slider("Retrait des impuretés (%)",0.,100.,float(p),.1)
            e = st.slider("Eau évaporée (%)",55.,70.,float(e),.5)
            f = st.number_input("Charge F01 (g/h)",100.,100000.,float(f),format="%.4f")
            if st.form_submit_button("Recalculer",type="primary"):
                st.session_state.v2_params = (r,p,e,f)
        return "Essai",st.session_state.v2_params
    return choix[:3],(25 if choix==CAS[0] else 0,99.5,60.,133.4/.07011)

def afficher(page,pages):
    cas,args = parametres()
    st.sidebar.caption("A et B conservent les études antérieures. C utilise le procédé multicomposant.")
    try:
        u,m = simuler(*args)
    except ValueError as exc:
        st.warning(str(exc))
        st.info("Modifiez les paramètres dans la barre latérale ou choisissez R25.")
        return
    i = pages.index(page)
    if i==0:
        st.html('<div class="hero"><div class="groupe">GROUPE 11 · PROCÉDÉ V2</div><h1>Du nickel dissous aux cristaux</h1><div class="formule">NiSO₄·6H₂O</div><p>Suivre le nickel du mélange initial au produit PR01 et aux liqueurs RJ01.</p></div>')
    else:
        st.title(page)
    r,p,e,f = args
    st.caption(f"{cas}  ·  F01 {fmt(f)} g/h  ·  Retour {r} %  ·  Polissage {fmt(p,1)} %  ·  Évaporation {fmt(e,1)} %  ·  50 °C")
    for col,(k,v),n in zip(st.columns(4),list(m.items())[:4],[2,6,2,2]):
        col.metric(k,fmt(v,n),border=True)
    if cas=="Essai":
        st.info("Essai Python uniquement. Les deux exports DWSIM restent aux conditions nominales.")
    flux = pd.DataFrame([{"Flux":k,"Débit (g/h)":v.sum(),"Ni (g/h)":nickel(v),**dict(zip(NOMS,v))} for k,v in u.items()])
    prod = u["PR01"]
    teneurs = np.r_[100*nickel(prod)/prod.sum(),ppm(prod)]
    ok = np.r_[teneurs[0]>22.3,teneurs[1:]<=LIMITES]
    qual = pd.DataFrame({"Élément":["Ni (%)"]+[k+" (ppm)" for k in TRACES],"PR01":teneurs,
                         "Critère":["> 22,3"]+["≤ "+str(k) for k in LIMITES],
                         "Contrôle":np.where(ok,"Respecté","Dépassé")})
    params = pd.DataFrame([{"Retour (%)":r,"Retrait (%)":p,"Évaporation (%)":e,"F01 (g/h)":f}])
    feuilles = {"Paramètres":params,"Bilan":pd.DataFrame([m]),"Flux g par h":flux,"Pureté":qual}
    suivi, controles = repartition(u), residus(u)
    feuilles["Suivi des éléments"] = suivi
    feuilles["Contrôle des opérations"] = controles
    if cas!="Essai":
        feuilles["R00 et R25"] = synthese(ROOT)
        ref = pd.read_csv(ROOT/"Resultats"/"V2"/(cas+".csv")).set_index("flux")
        rows=[]
        for k,v in u.items():
            masse = ref.loc[k,"g_h"]
            delta = np.abs(v-ref.loc[k,NOMS].to_numpy(dtype=float)*masse)
            rows.append([k,v.sum(),masse,abs(v.sum()-masse),max(delta)])
        comparaison=pd.DataFrame(rows,columns=["Flux","Python (g/h)","DWSIM (g/h)","Écart (g/h)","Écart max par composé (g/h)"])
        feuilles["Comparaison"]=comparaison
        feuilles["Export DWSIM"]=ref.reset_index()
    if i in (0,2):
        st.image(str(ROOT/"GUI"/"v2.svg"),width="stretch")
        if i==2:
            poste = st.selectbox("Opération", list(OPERATIONS), key="v2_atelier")
            entree, sortie = OPERATIONS[poste]
            tableau(pd.DataFrame([{"Sens":"Entrée" if k in entree else "Sortie","Flux":k,"Masse (g/h)":u[k].sum(),"Ni (g/h)":nickel(u[k])} for k in entree+sortie]))
            ecart = controles.set_index("Opération").at[poste, "Résidu maximal (g/h)"]
            st.caption(f"Écart maximal par composé à cette étape : {ecart:.2e} g/h, eau liée comprise.")
        else:
            st.subheader("Où va le nickel ?")
            st.write(f"Sur {fmt(m['Ni entrant (g/h)'])} g/h de nickel, **{fmt(nickel(prod))} g/h** partent dans les cristaux PR01 et **{fmt(nickel(u['RJ01']))} g/h** dans les liqueurs RJ01.")
            st.caption("Le titre en hydrate mesure la composition de PR01. La récupération inclut aussi le nickel des solutions de repulpage Sa2 et Sa3.")
        st.subheader("Explorer un courant")
        options = entree + sortie if i==2 else list(CODES)+[k for k in u if k not in CODES]
        k=st.selectbox("Courant",options,
                       format_func=lambda k:k+" · "+CODES.get(k,""),key="v2_flux_"+(poste if i==2 else "accueil"))
        v=u[k]
        if v.sum()>0:
            tableau(pd.DataFrame({"Composé":NOMS[:-1]+["NiSO₄·6H₂O"],"Débit (g/h)":v,
                                  "Fraction massique (%)":100*v/v.sum()}).style.format({"Débit (g/h)":"{:.8g}","Fraction massique (%)":"{:.8g}"}))
        else:
            st.info("Débit nul. Aucune composition définie.")
        st.caption("HY101 regroupe l’eau liée au sel. H03 correspond à l’eau libre. RJ01 inclut aussi du nickel dissous.")
        st.info("Le titre en hydrate dépend du polissage imposé. La qualité batterie doit être confirmée par analyse.")
    elif i==1:
        tableau(params)
        st.write("Choisissez « Essai personnalisé » à gauche pour modifier la charge, le polissage, le retour et l’évaporation.")
        tableau(pd.DataFrame({"Composé":NOMS[:-1],"F01 (g/h)":u["F01"][:-1],"A01 (g/h)":u["A01"][:-1],"J01 (g/h)":u["J01"][:-1]}))
        st.caption("IX100 transmet 99,9 % de l’eau et du sulfate de nickel. Le retrait est commun aux six sels indésirables.")
    elif i==3:
        tableau(flux[flux.Flux.isin(["F02","R02","W01","M01","V01","D01"])].iloc[:,:4])
        st.write("EV101 sépare une fraction de l’eau de F02 et R02. E103 vaporise cette eau à 123 mbar. E102 la condense à 25 °C.")
        st.metric("Eau évaporée",fmt(u["W01"].sum())+" g/h")
    elif i==4:
        st.write("CR101 impose 13,413 % de Ni dans L01 à 50 °C. Le partage des traces est empirique. HY101 regroupe six moles d’eau liée par mole de sulfate.")
        tableau(flux[flux.Flux.isin(["M01","C01","L01","C11","C12","C13","PR01"])])
        st.caption("Les colonnes de composés sont en g/h. La phase cristalline reste à confirmer par diffraction.")
    elif i==5:
        st.subheader("PR01 · Contrôle partiel Coremax")
        tableau(qual.style.format({"PR01":"{:.6f}"}))
        st.warning(f"{sum(ok)} critères sur 7 respectés dans le modèle. Cela ne certifie pas la qualité batterie. Fe, Co, Mn et les autres contaminants non modélisés restent à analyser.")
        st.subheader("Destination des éléments")
        tableau(suivi.style.format({k:"{:.7g}" for k in suivi.columns[1:]}))
        st.caption("Les pourcentages rapportent les masses sortantes aux apports externes. Une concentration en ppm ne mesure pas la quantité éliminée.")
        st.subheader("Concentrations des impuretés")
        tableau(pd.DataFrame({"Élément":TRACES,**{k+" (ppm)":ppm(u[k]) for k in ["F01","A01","C01","C12","PR01","RJ01"]}}))
        st.markdown("[Fiche Coremax, version 8](https://www.coremaxcorp.com/uploads/product/Battery_Materials/Nickel_Sulfate_Battery_V2.pdf)")
    elif i==6:
        st.subheader("Frontière du procédé")
        tableau(flux.set_index("Flux").loc[ENTREES+SORTIES].reset_index().iloc[:,:4])
        st.write(f"Nickel entrant avec F01, Sa2 et Sa3 : {fmt(m['Ni entrant (g/h)'])} g/h. Nickel du produit : {fmt(nickel(prod))} g/h. Nickel des rejets : {fmt(nickel(u['RJ01']))} g/h.")
        st.caption(f"Résidu maximal par composé après décomposition de l’hydrate : {m['Résidu (g/h)']:.2e} g/h. Boucle résolue en {m['Itérations']} itérations.")
        with st.expander("Vérifier les bilans de chaque opération"):
            tableau(controles.style.format({"Résidu maximal (g/h)":"{:.2e}"}))
        st.subheader("Énergie")
        approx=energie(u)
        st.write(f"Estimation Python du chauffage et de la vaporisation : {fmt(approx)} kJ/h. Hypothèses : Cp = 3,8 kJ/kg/K et chaleur latente = 2 382 kJ/kg.")
        if cas!="Essai":
            q=ref.loc[["Q-PH","QV"],"kW"].sum()*3600
            st.write(f"DWSIM Q-PH + QV : {fmt(q)} kJ/h. Écart relatif : {fmt(abs(q-approx)/q*100)} %. Puissance retirée au condenseur : {fmt(ref.loc['QC','kW'],4)} kW.")
        st.caption("Les besoins réels de polissage et de séchage ne sont pas inclus.")
    elif i==7:
        st.subheader("Sensibilité au recyclage")
        lignes=[]
        for taux in sorted(set(range(0,51,5))|{r}):
            try:
                v,b=simuler(taux,p,e,f)
            except ValueError:
                continue
            lignes.append({"Retour (%)":taux,**b,"Sa2 + Sa3 (g/h)":v["Sa2"].sum()+v["Sa3"].sum(),"Zn (ppm)":ppm(v["PR01"])[1]})
        t=pd.DataFrame(lignes)
        obj=st.selectbox("Indicateur",["Ni récupéré (%)","Produit (g/h)","Rejets (g/h)","Zn (ppm)"])
        st.plotly_chart(px.line(t,x="Retour (%)",y=obj,markers=True,color_discrete_sequence=["#087D70"]),width="stretch")
        tableau(t)
        st.caption("Les ajouts saturés varient avec le débit de cristaux. Les points hors domaine sont exclus. Ce balayage ne détermine pas un optimum industriel.")
    elif i==8:
        if cas=="Essai":
            st.write("Sélectionnez R00 ou R25 pour comparer des conditions identiques.")
        else:
            st.write("Python recalcule les masses avec les mêmes hypothèses que les fichiers DWSIM Classic 9.0.4. Les données DWSIM sont des exports sauvegardés.")
            st.subheader("R00 et R25 · Comparaison des deux références")
            vue = feuilles["R00 et R25"]
            tableau(vue.style.format({k:"{:.7g}" for k in vue.columns[2:]},na_rep="—"))
            st.caption("Le chauffage Python repose sur Cp et la chaleur latente. DWSIM additionne Q-PH et QV. Les apports de Sa2 et Sa3 varient entre les deux cas. Le tiret indique une référence nulle.")
            st.subheader(f"{cas} · Détail par courant")
            st.metric("Écart maximal par composé",f"{comparaison.iloc[:,-1].max():.2e} g/h")
            tableau(comparaison.style.format({k:"{:.6g}" for k in comparaison.columns[1:]}))
            st.caption("L’accord numérique vérifie la mise en œuvre du bilan. Il ne valide pas les hypothèses physiques.")
    else:
        st.write("Les modes A et B conservent le lot expérimental et le modèle prédictif antérieur. Le mode C reproduit les bilans de la V2 et permet des essais hors référence.")
        st.markdown("[Choi et Azimi, 2023](https://doi.org/10.1039/D3RA04280D) · Tableaux 1, 5 et 7. Le taux de retrait de 99,5 % de IX100 est une hypothèse de conception.")
        st.write("Les sulfates et l’hydrate sont des pseudo-composés. Les traces de sodium sont hypothétiques. L’essai Python recalcule les lavages et les partages aval sans modifier DWSIM.")
        for n in ("R00","R25"):
            path=ROOT/"DWSIM"/f"G11_V2_{n}.dwxml"
            st.download_button("Simulation native "+n,path.read_bytes(),path.name)
    if i in (0,2,5,6,8,9):
        st.divider()
        st.download_button("Exporter le classeur V2",xlsx(feuilles),f"G11-{cas}.xlsx",type="primary")
        st.download_button("Exporter les flux en CSV",flux.to_csv(index=False,sep=";",decimal=",").encode("utf-8-sig"),f"Flux-{cas}.csv")
