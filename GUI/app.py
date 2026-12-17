"""Application Streamlit du Groupe 11."""

from dataclasses import asdict
from io import BytesIO
from pathlib import Path
import sys

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from GUI.graphiques import (
    CONFIG, POSTES, PX, balayage, carte_sensibilite, courbe_solubilite, diagramme, montrer, sankey,
)
from Python.analyse import (
    HYPOTHESES, OBJECTIFS, TOTAL_ENERGIE, VARIABLES, classe_conformite, comparaison_nominale,
    convertir_dwsim, ecarts, essais_lavage, experimental, identifiant, indicateurs, optimiser, tableau_etapes,
    taux_reduction, xlsx,
)
from Python.simulation import ELEMENTS, NOMS_COMPOSANTS, Parametres, nickel, simuler
from Python.solubilite import DATA, M_NI, pression_eau

PAGES = ("Accueil", "Paramètres", "PFD interactif", "Évaporation", "Cristallisation",
         "Purification", "Bilans globaux", "Optimisation", "DWSIM / Python", "Documentation")
MODES = ("A · Reproduction expérimentale", "B · Simulation prédictive", "C · DWSIM V2")
NOMINAL = Parametres()
DWSIM = RACINE / "DWSIM"
NS = "param-"

st.set_page_config(page_title="Sulfate de nickel | Simulateur G11", layout="wide",
                   initial_sidebar_state="expanded")
st.html("""
<style>
:root { --marine: #102D3D; --vert: #087D70; --encre: #173644; --menthe: #E4F4EE; }
[data-testid="stSidebar"] { border-right: 1px solid #D5E5E5; }
[data-testid="stSidebar"] .stRadio label { padding-block: .12rem; }
.block-container { padding-top: 2.2rem; max-width: 1330px; }
h1, h2, h3 { letter-spacing: -.025em !important; }
[data-testid="stMetric"] { border-radius: .65rem; }
.hero { position: relative; overflow: hidden; padding: clamp(1.5rem, 5vw, 3.1rem);
        border-radius: 16px; background: linear-gradient(111deg, #102D3D 15%, #164956 65%, #0D7467);
        color: #F7FFFC; margin-bottom: 1.25rem; }
.hero .groupe { color: #B6F1DF; font-weight: 650; margin-bottom: 1rem; }
.hero h1 { color: #F7FFFC; max-width: 20ch; margin: 0 0 .8rem;
           font-size: clamp(2.15rem, 5.3vw, 3.8rem); line-height: 1.08; }
.hero p { color: #DEF3F0; margin: .55rem 0; max-width: 47ch; font-size: 1.06rem; }
.hero .formule { color: #B6F1DF; font-weight: 550; font-size: 1.4rem; line-height: 1.4; }
</style>
""")
st.session_state.setdefault("projet-parametres", NOMINAL)
st.session_state.setdefault("navigation", PAGES[0])
st.session_state.setdefault("mode", MODES[2])


@st.cache_data(show_spinner=False)
def calculer(p: Parametres):
    return simuler(p)


def choisir_page(nom):
    st.session_state["navigation"] = nom


def reset():
    st.session_state["projet-parametres"] = NOMINAL
    for cle in tuple(st.session_state):
        if cle.startswith(NS):
            del st.session_state[cle]


def format_nombre(valeur, decimales=2):
    if valeur is None or pd.isna(valeur):
        return "Indisponible"
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")


def mesure(colonne, label, valeur, unite="", decimales=2):
    affichage = format_nombre(valeur, decimales)
    suffixe = f" {unite}" if unite and affichage != "Indisponible" else ""
    colonne.metric(label, affichage + suffixe, border=True)


def table(data):
    st.dataframe(data, hide_index=True, width="stretch")


def csv_download(label, cadre, nom):
    st.download_button(label, cadre.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                       nom, "text/csv")


def bloc_statut(p, r):
    st.caption(f"Scénario {identifiant(p)} · {p.unite} · "
               f"{format_nombre(p.t_evap, 1)} °C à l’évaporateur · "
               f"{format_nombre(p.evaporation * 100, 1)} % d’eau évaporée")
    for avis in r.avis:
        st.warning(avis)


def comparer_scenarios(p, r, reference):
    if p.laboratoire != reference.laboratoire:
        return None
    courant = indicateurs(p, r)
    ancien = indicateurs(reference, calculer(reference))
    return pd.DataFrame([
        {"Indicateur": indicateur, "Référence": ancien[indicateur], "Actuel": courant[indicateur],
         "Variation": courant[indicateur] - ancien[indicateur]
         if isinstance(courant[indicateur], (int, float)) and isinstance(ancien[indicateur], (int, float)) else None}
        for indicateur in courant if indicateur not in {"Convergence", "Itérations", "Scénario"}
    ])


def accueil(p, r, publie):
    st.html("""
    <section class="hero">
      <div class="groupe">Groupe 11 · Génie des procédés</div>
      <h1>Production de sulfate de nickel</h1>
      <p class="formule">NiSO₄·6H₂O</p>
      <p>Simulez l’évaporation, la cristallisation et la purification du sel utilisé pour les précurseurs de cathodes.</p>
    </section>
    """)
    a, b = st.columns([1.6, 1])
    a.button("Commencer la simulation", type="primary", on_click=choisir_page, args=("Paramètres",))
    a.caption("ABAACH Maroua et AMMAR Olaya · Encadrement HAFSAMESSAOUDI")
    b.markdown("**Alimentation → Évaporation → Cristallisation → Purification**")
    if publie:
        valeurs = experimental().iloc[-1]
        cols = st.columns(3)
        mesure(cols[0], "Cristaux secs publiés", valeurs["cristaux_g"], "g")
        mesure(cols[1], "Nickel dans les cristaux", valeurs["ni_solide_ou_alimentation_g"], "g")
        mesure(cols[2], "Repulpages réalisés", 2, decimales=0)
        st.caption("Choi et Azimi (2023), figure 4 · Lot nominal")
    else:
        cols = st.columns(3)
        mesure(cols[0], "Solide sec calculé", r.produit.seche.sum() if r.produit and r.converge else None, p.unite, 3)
        mesure(cols[1], "Récupération globale du Ni", r.recuperation, "%")
        mesure(cols[2], "Eau évaporée", r.eau_evaporee, p.unite, 3)
        bloc_statut(p, r)


def parametres(p, r, publie):
    st.title("Paramètres de simulation")
    st.button("Restaurer le cas nominal", on_click=reset)
    if publie:
        st.info("Le mode A affiche les résultats publiés du lot nominal. Passez en mode B pour modifier les paramètres.")
        table(pd.read_csv(DWSIM / "entrees.csv", sep=";", decimal=","))
        return
    with st.form("parametres"):
        st.subheader("Alimentation")
        a, b, c = st.columns(3)
        labo = a.selectbox("Base de calcul", ("Laboratoire · kg/lot", "Industriel · kg/h"),
                           index=0 if p.laboratoire else 1, key=NS + "base").startswith("Laboratoire")
        masse = b.number_input("Masse du lot ou débit frais (kg/lot ou kg/h)", min_value=0.00001,
                               value=p.masse, format="%.5f", key=NS + "masse")
        duree = c.number_input("Durée du lot (h)", min_value=0.001, value=p.duree_h, key=NS + "duree")
        densite = a.number_input("Masse volumique initiale (kg/L)", min_value=0.001, value=p.densite,
                                 format="%.5f", key=NS + "densite")
        ni = b.number_input("Nickel élémentaire (g/kg de solution)", min_value=0.0, value=p.nickel, key=NS + "ni")
        st.caption("Les concentrations d’entrée sont exprimées en élément. Le moteur convertit le Ni en NiSO₄ anhydre.")
        cols = st.columns(3)
        traces = tuple(cols[i % 3].number_input(f"{element} (g/kg)", min_value=0.0, value=valeur,
                      format="%.3f", key=NS + element) for i, (element, valeur) in enumerate(zip(ELEMENTS, p.traces)))
        st.subheader("Évaporation et cristallisation")
        a, b, c = st.columns(3)
        t0 = a.number_input("Température initiale (°C)", value=p.t_initiale, key=NS + "t0")
        te = b.number_input("Température d’évaporation (°C)", value=p.t_evap, key=NS + "te")
        tc = c.number_input("Température de cristallisation (°C)", value=p.t_crist, key=NS + "tc")
        pression = a.number_input("Pression absolue (mbar)", min_value=0.01, value=p.pression, key=NS + "pression")
        evap = b.slider("Eau évaporée (% de l’eau libre)", 0.0, 99.0, p.evaporation * 100, key=NS + "evap")
        chaleur = c.slider("Chaleur de condensation récupérée (%)", 0.0, 100.0, p.chaleur_recup * 100, key=NS + "chaleur")
        st.subheader("Purification et boucle liquide")
        deplacement = st.checkbox("Lavage par déplacement idéal sans dissolution", value=p.deplacement, key=NS + "deplacement")
        st.caption("Par défaut, le lavage suppose un mélange à l’équilibre. L’autre scénario remplace la liqueur des pores par de l’eau. Ces hypothèses servent à explorer la sensibilité du résultat.")
        a, b, c = st.columns(3)
        cycles = a.number_input("Nombre de repulpages", 0, 10, p.cycles, key=NS + "cycles")
        solides = b.number_input("Solides dans la pulpe (%)", 1.0, 100.0, p.solides * 100, key=NS + "solides")
        lavage = c.number_input("Eau de lavage (% du gâteau humide)", 0.0, 100.0, p.lavage * 100, key=NS + "lavage")
        humidite = a.number_input("Humidité libre du gâteau (%)", 0.0, 99.0, p.humidite * 100, key=NS + "humidite")
        recyclage = b.slider("Eaux mères recyclées (%)", 0.0, 100.0, p.recyclage * 100, key=NS + "recyclage")
        c.caption("Purge (%) = 100 − recyclage (%).")
        with st.expander("Propriétés thermiques"):
            a, b = st.columns(2)
            cp = a.number_input("Capacité thermique (kJ/kg/K)", min_value=0.01, value=p.cp, key=NS + "cp")
            latente = b.number_input("Chaleur latente (kJ/kg)", min_value=0.01, value=p.chaleur_latente, key=NS + "lambda")
            dh = a.number_input("Enthalpie de cristallisation (kJ/kg d’hydrate)", value=p.enthalpie_crist, key=NS + "dh")
            aux = b.number_input("Auxiliaires (kJ/lot ou kJ/h)", min_value=0.0, value=p.auxiliaires, key=NS + "aux")
        appliquer = st.form_submit_button("Appliquer et recalculer", type="primary")
    if appliquer:
        nouveau = Parametres(masse=masse, laboratoire=labo, duree_h=duree, densite=densite, nickel=ni,
                             traces=traces, t_initiale=t0, t_evap=te, t_crist=tc, pression=pression,
                             evaporation=evap / 100, cycles=cycles, solides=solides / 100,
                             lavage=lavage / 100, humidite=humidite / 100, recyclage=recyclage / 100,
                             chaleur_recup=chaleur / 100, cp=cp, chaleur_latente=latente,
                             enthalpie_crist=dh, auxiliaires=aux, deplacement=deplacement)
        try:
            nouveau.valider()
        except ValueError as erreur:
            st.error(str(erreur))
        else:
            st.session_state["projet-parametres"] = nouveau
            st.rerun()
    bloc_statut(p, r)
    cols = st.columns(2)
    mesure(cols[0], "Volume d’alimentation", p.masse / p.densite, "L/lot" if p.laboratoire else "L/h", 3)
    mesure(cols[1], "Purge des liquides", (1 - p.recyclage) * 100, "%", 1)


def pfd(p, r, publie):
    st.title("Schéma interactif du procédé")
    if publie:
        st.image(str(RACINE / "docs" / "_static" / "pfd.svg"), width="stretch")
        st.caption("Schéma et flux du cas de référence DWSIM. Les masses de cristaux proviennent de la calibration expérimentale.")
        table(pd.read_csv(DWSIM / "flux.csv", sep=";", decimal=","))
        return
    bloc_statut(p, r)
    st.caption("Cliquez sur un équipement pour ouvrir son bilan.")
    selection = st.plotly_chart(diagramme(p, r), width="stretch", on_select="rerun",
                                selection_mode="points", config=CONFIG, key="pfd-points")
    noms = [poste[0] for poste in POSTES]
    points = selection.selection.points
    poste = st.selectbox("Équipement", noms, index=noms.index(points[-1]["customdata"]) if points else 0)
    courant, temp, pres = {
        "Réservoir": (r.frais, p.t_initiale, None),
        "Préchauffeur": (r.entree, p.t_evap, p.pression),
        "Évaporateur": (r.concentre, p.t_evap, p.pression),
        "Séparateur": (r.equilibre_evap.liquide if r.equilibre_evap else None, p.t_evap, p.pression),
        "Cristalliseur": (r.equilibre.solide if r.equilibre else None, p.t_crist, None),
        "Filtre": (r.etapes[0].liquide if r.etapes else None, p.t_crist, None),
        "Sécheur": (r.etapes[0].seche if r.etapes else None, None, None),
        "Cuves de repulpage": (r.produit.seche if r.produit else None, p.t_crist, None),
        "Condenseur": (np.array([0.0, r.eau_evaporee, *np.zeros(len(ELEMENTS) + 1)]), None, p.pression),
        "Collecteur": (r.purge + r.recycle if r.purge is not None and r.converge else None, None, None),
        "Recyclage": (r.recycle if r.converge else None, None, None),
        "Purge": (r.purge if r.converge else None, None, None),
        "Effluents de purification": (r.effluents if r.converge else None, None, None),
    }[poste]
    if poste == "Cuves de repulpage":
        table(tableau_etapes(p, r))
    st.subheader(poste)
    cols = st.columns(3)
    mesure(cols[0], "Masse du courant affiché", courant.sum() if courant is not None else None, p.unite, 4)
    mesure(cols[1], "Température", temp, "°C")
    mesure(cols[2], "Pression absolue", pres, "mbar")
    if courant is not None:
        table(pd.DataFrame({"Constituant": NOMS_COMPOSANTS, p.unite: courant,
                            "g/kg de courant": 1000 * courant / courant.sum() if courant.sum() else np.nan}))


def evaporation(p, r, publie):
    st.title("Évaporation sous vide")
    if publie:
        st.caption("Lot nominal · DWSIM pour les trois masses · Choi et Azimi pour les compositions")
        cols = st.columns(3)
        for col, (nom, v) in zip(cols, [("Alimentation", 1902.72), ("Eau évaporée", 930.60), ("Concentré", 972.12)]):
            mesure(col, nom, v, "g")
        table(pd.read_csv(DATA / "choi_phases.csv").query("phase == 'Liquide'").drop(columns="phase"))
        st.caption("Choi et Azimi, tableau 2 · Concentrations en g/kg de solution")
        return
    bloc_statut(p, r)
    cols = st.columns(4)
    c0 = 1000 * nickel(r.entree) / r.entree.sum()
    c1 = 1000 * nickel(r.concentre) / r.concentre.sum()
    mesure(cols[0], "Eau évaporée", r.eau_evaporee, p.unite, 4)
    mesure(cols[1], "Condensat potentiel", r.eau_evaporee, p.unite, 4)
    mesure(cols[2], "Concentré total", r.concentre.sum(), p.unite, 4)
    mesure(cols[3], "Facteur de concentration", c1 / c0 if c0 else None)
    eq = r.equilibre_evap
    table(pd.DataFrame([{
        "Ni initial (g/kg)": c0, "Ni apparent concentré (g/kg)": c1,
        "Ni liquide (g/kg)": 1000 * nickel(eq.liquide) / eq.liquide.sum() if eq and eq.liquide.sum() else None,
        f"Phase liquide ({p.unite})": eq.liquide.sum() if eq else None,
        f"Phase solide ({p.unite})": eq.solide.sum() if eq else None,
        "Énergie d’évaporation (kJ sur la base active)": r.energie["Évaporation"],
        "Saturation eau pure (mbar)": pression_eau(p.t_evap), "Pression saisie (mbar)": p.pression,
    }]))
    st.latex(r"V=\tau W_0\,,\quad M=F-V\,,\quad Q_{\mathrm{évap}}=V\lambda")
    cadre = balayage(p, "evaporation", tuple(np.linspace(0.25, 0.78, 30))).assign(
        **{"Eau évaporée (%)": lambda frame: frame["Paramètre"] * 100})
    fig = px.line(cadre, x="Eau évaporée (%)", y=["Ni apparent avant équilibre (g/kg)", "Ni liquide à l’évaporation (g/kg)"],
                  title="Concentration du nickel selon l’évaporation", labels={"value": "Ni (g/kg)"}, **PX)
    montrer(fig, p, "nickel-evaporation", "La précipitation limite la concentration dans le liquide.")
    col = "Apports modélisés (kWh/lot)" if p.laboratoire else "Apports modélisés (kW)"
    cadre = cadre.rename(columns={"Apports modélisés (kWh)": col})
    fig = px.line(cadre, x="Eau évaporée (%)", y=col, title="Énergie selon le taux d’évaporation", **PX)
    montrer(fig, p, "energie-evaporation", "Le taux d’évaporation est imposé. La pression sert à vérifier la cohérence T–P.")


def cristallisation(p, r, publie):
    st.title("Cristallisation et équilibre solide-liquide")
    if publie:
        table(experimental().iloc[1:2, :3].rename(columns={"etape": "Étape", "cristaux_g": "Cristaux secs (g)",
                                                            "ni_solide_ou_alimentation_g": "Ni solide (g)"}))
        table(pd.read_csv(DATA / "choi_phases.csv").query("phase == 'Solide'").drop(columns="phase"))
        st.caption("Choi et Azimi, tableau 3 et figure 4 · Concentrations en g/kg de solide")
        return
    bloc_statut(p, r)
    fig = courbe_solubilite(r, p)
    montrer(fig, p, "solubilite", "Les points sourcés sont reliés par interpolation linéaire. Au-dessus de la courbe, S > 1.")
    eq = r.equilibre
    if not eq:
        return
    cols = st.columns(4)
    mesure(cols[0], f"NiSO₄·{eq.hydrate}H₂O à l’équilibre", eq.solide.sum(), p.unite, 4)
    mesure(cols[1], "Eaux mères avant filtration", eq.liquide.sum(), p.unite, 4)
    mesure(cols[2], "Rapport de saturation S", eq.saturation, decimales=3)
    rendement = 100 * nickel(eq.solide) / nickel(r.entree) if nickel(r.entree) else None
    mesure(cols[3], "Rendement Ni cristallisé", rendement, "%")
    if eq.saturation is not None:
        etat = ("saturation" if abs(eq.saturation - 1) <= 1e-6 else
                "sursaturation" if eq.saturation > 1 else "sous-saturation")
        st.caption(f"État avant mise à l’équilibre · {etat} · S − 1 = {eq.saturation - 1:.4f}")
    table(pd.DataFrame([{"Eau liée": eq.solide[1], "Ni solide": nickel(eq.solide),
                         "Ni liquide": nickel(eq.liquide), "Eau libre liquide": eq.liquide[1]}]))
    st.caption(f"Masses sur la base {p.unite}. Rendement rapporté au Ni qui entre dans le cristalliseur.")
    st.latex(r"S=\frac{C}{C_{\rm sat}(T)}\,,\quad \sigma=S-1\,,\quad R_{\rm Ni}=100\frac{m_{\rm Ni,solide}}{m_{\rm Ni,entrant}}")
    t = balayage(p, "t_crist", tuple(np.linspace(20, 70, 26))).rename(columns={"Paramètre": "Température (°C)"})
    e = balayage(p, "evaporation", tuple(np.linspace(0.25, 0.78, 30))).assign(
        **{"Eau évaporée (%)": lambda frame: frame["Paramètre"] * 100})
    for cadre, abscisse, ordonnee, titre, cle, interpretation in [
        (t, "Température (°C)", "Sursaturation S", "Sursaturation selon la température", "sursaturation", "S est évalué avant l’équilibre."),
        (e, "Eau évaporée (%)", f"Cristaux ({p.unite})", "Masse cristallisée selon l’évaporation", "masse-cristaux", "Masse d’hydrate avant lavage."),
        (t, "Température (°C)", "Rendement cristallisation (%)", "Rendement selon la température", "rendement", "La branche change avec l’hydrate d’équilibre."),
    ]:
        montrer(px.line(cadre, x=abscisse, y=ordonnee, title=titre, **PX), p, cle, interpretation)
    montrer(carte_sensibilite(p), p, "sensibilite", "La couleur représente la masse d’hydrate avant lavage.")


def purification(p, r, publie):
    st.title("Purification et conformité")
    if publie:
        brut = experimental().dropna(subset=["cristaux_g"])
        etapes = brut["etape"].tolist()
        nickel_solide = brut["ni_solide_ou_alimentation_g"].tolist()
        masses = brut["cristaux_g"].to_numpy() / 1000
        titres = brut[list(ELEMENTS)].to_numpy()
        base = "g/lot"
        ni = "Ni solide (g)"
        table(brut.iloc[:, :4].rename(columns={"etape": "Étape", "cristaux_g": "Cristaux secs (g)",
             "ni_solide_ou_alimentation_g": ni, "ni_solution_ajoutee_g": "Ni ajouté en solution saturée (g)"}))
        st.caption("Mesures de Choi et Azimi · Figure 4 et tableaux 5 et 7. Un zéro publié peut refléter la précision de la mesure.")
        st.markdown("Entre les repulpages 1 et 2, le **Mg passe de 220 à 190 mg/kg** et le **Ca de 60 à 80 mg/kg**. Le Ni mesuré dans les solides passe de 40,2 à 33,1 g.")
    else:
        bloc_statut(p, r)
        if not r.etapes or not r.converge:
            st.info("Un scénario convergé est nécessaire pour calculer les indicateurs de purification.")
            return
        st.info("Le modèle calcule les traces entraînées par le liquide résiduel. L’incorporation du Mg au réseau cristallin et la cinétique de repulpage nécessitent des données supplémentaires.")
        table(tableau_etapes(p, r))
        etapes = [e.nom for e in r.etapes]
        nickel_solide = [nickel(e.seche) for e in r.etapes]
        masses = np.array([e.seche.sum() for e in r.etapes])
        titres = np.array([1e6 * e.seche[2:-1] / e.seche.sum() if e.seche.sum() else [np.nan] * 6 for e in r.etapes])
        base = p.unite
        ni = f"Ni solide ({p.unite})"
    teneurs = pd.DataFrame(titres, columns=ELEMENTS).assign(Étape=etapes)
    fig = px.line(teneurs, x="Étape", y=["Mg", "Cu", "Zn", "Ca"], markers=True,
                  labels={"value": "Teneur (mg/kg sec)"}, title="Évolution des impuretés", **PX)
    montrer(fig, p, "impuretes", "Teneurs publiées du lot nominal." if publie else "Entraînement seul selon le modèle.")
    conservation = pd.DataFrame({"Étape": etapes, ni: nickel_solide,
                                 "Rétention apparente du Ni (%)": [100 * x / nickel_solide[0] if nickel_solide[0] else None for x in nickel_solide]})
    conservation["Perte de Ni depuis l’étape précédente"] = -conservation[ni].diff()
    table(conservation)
    fig = px.bar(conservation, x="Étape", y="Rétention apparente du Ni (%)", title="Rétention du nickel dans les solides", **PX)
    montrer(fig, p, "retention-nickel", "Base de comparaison · nickel des cristaux bruts. Les apports de Ni par les solutions saturées apparaissent dans le bilan.")
    lignes = []
    for i in range(len(etapes)):
        for j, element in enumerate(ELEMENTS):
            titre = titres[i, j]
            reduction = taux_reduction(titres[i - 1, j], titre) if i else None
            masse_trace = titre * masses[i]
            variation = masse_trace - titres[i - 1, j] * masses[i - 1] if i else None
            lignes.append({"Étape": etapes[i], "Élément": element, "Teneur (mg/kg sec)": titre,
                           "Réduction du titre (%)": format_nombre(reduction) if reduction is not None else "Non calculable",
                           f"Inventaire (mg/{'lot' if base.endswith('lot') else 'h'})": masse_trace,
                           "Variation d’inventaire (même unité)": variation})
    with st.expander("Inventaire des impuretés par cycle"):
        table(pd.DataFrame(lignes))
    st.subheader("Limites client")
    st.text_input("Référence de la spécification client", placeholder="Document, version ou référence client",
                  key="specification")
    cadre = pd.DataFrame({"Élément": ELEMENTS, "Limite client (mg/kg)": [None] * 6,
                          "Limite de détection (mg/kg)": [None] * 6}, dtype=object)
    cadre[["Limite client (mg/kg)", "Limite de détection (mg/kg)"]] = cadre[
        ["Limite client (mg/kg)", "Limite de détection (mg/kg)"]].astype(float)
    limites = st.data_editor(cadre, disabled=["Élément"], hide_index=True, width="stretch", key="limites",
                             column_config={n: st.column_config.NumberColumn(n, min_value=0.0) for n in cadre.columns[1:]})
    finale = []
    for j, ligne in limites.iterrows():
        limite, detection = [None if pd.isna(x) else float(x) for x in ligne.iloc[1:]]
        valeur = float(titres[-1, j])
        finale.append({"Élément": ligne["Élément"], "Teneur (mg/kg)": valeur, "Limite (mg/kg)": limite,
                       "Verdict": classe_conformite(valeur, limite, publie=publie, limite_detection=detection)})
    table(pd.DataFrame(finale))
    st.caption("La conformité s’évalue élément par élément. Une qualification batterie requiert une spécification identifiée et un ensemble d’analyses suffisant.")


from Python.diagnostic import diagnostic, etude as etude_physique


def bilans(p, r, publie):
    st.title("Bilans globaux")
    if publie:
        cols = st.columns(4)
        for col, nom, valeur, unite in zip(cols, ("Cristaux finaux", "Ni initial", "Ni ajouté", "Ni solide final"),
                                         (148.3, 133.4, 268.6, 33.1), ("g", "g", "g", "g")):
            mesure(col, nom, valeur, unite, 1)
        st.markdown("La récupération rapportée à toutes les entrées externes vaut **8,2 %**. La rétention apparente entre cristaux bruts et finaux vaut **71,2 %**.")
        st.caption("Choi et Azimi, figure 4 · 33,1 / (133,4 + 150,1 + 118,5) et 33,1 / 46,5.")
        return
    bloc_statut(p, r)
    tableau = indicateurs(p, r)
    table(pd.DataFrame([tableau]))
    with st.expander("Mode B · Partage Mg/Zn et maturation à 50 °C", expanded=True):
        st.caption("Lot nominal fixe · Ion commun idéal et premier lavage partiel. Les réglages latéraux concernent le bilan principal.")
        analyse_b = etude_physique()
        sensibilite = analyse_b["Sensibilité"]
        table(sensibilite[sensibilite["Hypothèse"] == "Nominal"].round(4))
        st.info("Les coefficients apparents de Mg et Zn viennent des phases à 60 % avant maturation. Ils sont transférés à 65 % sans nouvelle mesure. Aucune masse de cristaux ne sert au réglage.")
        st.markdown("**Sensibilité par rapport au nominal**")
        taux_b = st.radio("Évaporation du lot étudié", [60, 65], format_func=lambda n: f"{n} %", horizontal=True)
        detail_b = sensibilite[sensibilite["Taux (%)"] == taux_b]
        table(detail_b.round(4))
        st.caption("Une hypothèse varie à la fois. Les pertes de maturation sont des fractions de l’eau restante. Ni perte mesurée ni constante cinétique disponible. Les variations ne constituent pas un intervalle de confiance.")
        st.markdown("**Réconciliation des bilans élémentaires**")
        table(analyse_b["Réconciliation"].round(3))
        st.caption("Moindres carrés sur les résidus relatifs. Une masse négative invalide la solution. La perte équivalente suppose uniquement un départ d’eau et ne modifie jamais le taux saisi.")
    with st.expander("Mode B · Diagnostic à 60 et 65 % sur le lot nominal", expanded=True):
        st.markdown("**Étude fixe à 50 °C** · Les réglages de la barre latérale restent séparés de ces essais.")
        st.caption("Seul le Ni du premier lavage à 60 % sert à estimer la fraction de déplacement. Elle reste identique à 65 %. Aucun ajustement sur les masses de cristaux.")
        etude = diagnostic()
        table(etude["Essais physiques"].round(4))
        st.warning("Ion commun idéal + lavage partiel. Hypothèse exploratoire, sans coefficients d’activité validés. Aucune référence à 65 %.")
        st.markdown("**Cohérence de la concentration en Ni**")
        table(etude["Bornes Ni"].round(3))
        st.caption("Si seule l’eau libre s’évapore et si le solide est plus riche en Ni que le liquide, trois mesures dépassent le plafond calculé. Les taux minimaux ne remplacent pas les taux saisis.")
        st.markdown("**Mesures exclues du réglage · même expérience à 60 %**")
        table(etude["Contrôles à 60"].round(4))
    st.caption("Lavage actif · " + ("déplacement idéal" if p.deplacement else "mélange à l’équilibre"))
    with st.expander("Essais à 60 et 65 % · lot nominal à 50 °C", expanded=True):
        essais = essais_lavage()
        table(essais.round(4))
        mesure_finale = experimental().iloc[-1]["cristaux_g"]
        ecart = 100 * (essais.iloc[0]["Produit sec final (g)"] / mesure_finale - 1)
        st.warning(f"À 60 %, le modèle de mélange donne un écart de {ecart:.1f} % par rapport aux "
                   f"{mesure_finale:.1f} g publiés. À 65 %, aucune mesure de référence n’est disponible ici.")
        st.caption("Ces quatre essais fixes isolent l’effet du lavage. Les apports incluent préchauffage, évaporation et séchage latent. La cinétique de dissolution et les interactions entre sels restent inconnues.")
        csv_download("Exporter les quatre essais", essais, "G11-essais-60-65.csv")
    with st.expander("Comparer deux scénarios"):
        if st.button("Prendre le scénario actif comme référence"):
            st.session_state["reference-scenario"] = p
        if st.button("Reprendre le cas nominal comme référence"):
            st.session_state["reference-scenario"] = NOMINAL
        reference = st.session_state.get("reference-scenario", NOMINAL)
        comparaison = comparer_scenarios(p, r, reference)
        if comparaison is None:
            st.info("Les deux scénarios doivent utiliser la même base de masse.")
        else:
            st.caption(f"Référence {identifiant(reference)} · Scénario actif {identifiant(p)}")
            table(comparaison)
            csv_download("Télécharger la comparaison des scénarios", comparaison,
                         f"G11-scenarios-{identifiant(reference)}-{identifiant(p)}.csv")
    energie = pd.DataFrame(r.energie.items(), columns=["Poste", "kJ/lot" if p.laboratoire else "kJ/h"])
    energie["MJ/lot" if p.laboratoire else "MJ/h"] = energie.iloc[:, 1] / 1000
    energie["kWh/lot" if p.laboratoire else "kW"] = energie.iloc[:, 1] / 3600
    table(energie)
    st.caption("Les lignes vides correspondent aux postes indisponibles. La condensation disponible et le crédit récupéré décrivent la même source. Le refroidissement est une charge froide.")
    if r.converge and r.residus is not None:
        montrer(sankey(p, r), p, "sankey", "Le recyclage est un flux interne. Le diagramme conserve la base de masse du scénario.")
        postes = ["Préchauffage", "Évaporation", "Chauffage vers la cristallisation", "Séchage (chaleur latente seule)", "Auxiliaires"]
        energie_barres = energie[energie["Poste"].isin(postes) & energie.iloc[:, 1].notna()]
        fig = px.bar(energie_barres, x=energie.columns[-1], y="Poste", orientation="h",
                     title="Répartition des besoins énergétiques bruts", **PX)
        montrer(fig, p, "postes-energie", "Les contributions positives sont affichées avant crédit de récupération.")
        table(pd.DataFrame({"Constituant": NOMS_COMPOSANTS, f"Résidu ({p.unite})": r.residus}))
        st.caption(f"Convergence sur le recyclat · norme maximale ≤ 10⁻⁹ × masse d’alimentation · {r.iterations} itération(s).")
    base = balayage(p, "recyclage", tuple(np.linspace(0, 0.85, 26)))
    base["Recyclage (%)"] = 100 * base["Paramètre"]
    base["Purge (%)"] = 100 - base["Recyclage (%)"]
    montrer(px.line(base, x="Recyclage (%)", y="Récupération globale du Ni (%)",
                    title="Récupération du nickel selon le recyclage", **PX), p, "recyclage", "Récupération calculée sur les entrées externes.")
    mg = "Mg dans le recyclat (g/lot)" if p.laboratoire else "Mg dans le recyclat (g/h)"
    base = base.rename(columns={"Mg dans le recyclat (g)": mg})
    montrer(px.line(base.sort_values("Purge (%)"), x="Purge (%)", y=mg,
                    title="Magnésium recyclé selon la fraction purgée", **PX), p, "magnesium-purge",
            "Modèle conservatif du Mg dissous. La fraction purgée est le complément de la fraction recyclée.")


def optimisation(p, r, publie):
    st.title("Optimisation sous contraintes")
    if publie:
        st.info("Sélectionnez le mode prédictif pour comparer les variantes du procédé.")
        return
    st.caption("La pression suit la saturation de l’eau pure quand la température d’évaporation varie. Le Mg optimisé correspond au dépôt par entraînement seul.")
    options = st.multiselect("Variables à modifier", list(VARIABLES), default=["evaporation", "t_crist", "recyclage"],
                             format_func=lambda n: VARIABLES[n][0])
    with st.form("optimisation"):
        objectifs = st.multiselect("Objectifs", list(OBJECTIFS), default=list(OBJECTIFS))
        bornes = {}
        for n in options:
            nom, (mini, maxi) = VARIABLES[n]
            a, b = st.columns(2)
            bornes[n] = (a.number_input(f"{nom} · minimum", value=mini, key=f"min-{n}"),
                         b.number_input(f"{nom} · maximum", value=maxi, key=f"max-{n}"))
        a, b = st.columns(2)
        ni_min = a.number_input("Récupération minimale du Ni (%)", 0.0, 100.0, 5.0)
        purge_min = b.number_input("Purge minimale (%)", 0.0, 100.0, 10.0)
        energie_max = a.number_input("Apports maximaux (kWh/kg sec)", min_value=0.001, value=30.0)
        mg_max = b.number_input("Mg entraîné maximal (mg/kg sec)", min_value=0.0, value=None)
        soumettre = st.form_submit_button("Rechercher les scénarios", type="primary")
    if soumettre:
        if not options or not objectifs or any(lim[0] >= lim[1] for lim in bornes.values()):
            st.error("Choisissez au moins une variable et un objectif, avec des bornes strictement croissantes.")
        else:
            with st.spinner("Calcul des scénarios…"):
                res, variantes = optimiser(p, bornes, objectifs, ni_min, purge_min / 100, energie_max, mg_max)
                st.session_state["optimisation-resultats"] = (identifiant(p), res, variantes)
    precedent = st.session_state.get("optimisation-resultats")
    if not precedent or precedent[0] != identifiant(p):
        return
    _, res, variantes = precedent
    table(res)
    csv_download("Télécharger les scénarios", res, f"G11-optimisation-{identifiant(p)}.csv")
    if not variantes.empty:
        x, y = "Apports modélisés (kWh/kg sec)", "Récupération globale du Ni (%)"
        tri = variantes.sort_values([x, y], ascending=[True, False])
        front = tri[y] > tri[y].cummax().shift(fill_value=-np.inf)
        tri = tri.assign(Position=np.where(front, "Non dominé", "Dominé"))
        fig = px.scatter(tri, x=x, y=y, color="Position", hover_data=["Scénario", "Mg entraîné (mg/kg sec)"],
                         title="Compromis entre récupération et énergie", **PX)
        montrer(fig, p, "pareto", "Front de Pareto parmi les points admissibles évalués pendant la recherche.")


def comparaison(p, r, publie):
    st.title("Comparaison DWSIM / Python")
    st.caption("DWSIM 9.0.4 · Cas calibré avec Water et séparateurs empiriques. La cuve de maturation du modèle source atteint environ 99,98 °C pour une cible de 50 °C. Les états aval et les charges associées ne valident pas la thermodynamique saline.")
    st.markdown("Au nominal, le modèle amont historique donne **2 397,45 kJ** et DWSIM **2 618,92 kJ**, soit **8,46 %** d’écart relatif avec DWSIM comme dénominateur.")
    if publie:
        p, r = NOMINAL, calculer(NOMINAL)
    existant = pd.read_csv(DWSIM / "flux.csv", sep=";", decimal=",")
    with st.expander("Courants DWSIM du dépôt source"):
        table(existant)
    if p.laboratoire:
        cadre = comparaison_nominale(p, r)
        table(cadre)
        indic = cadre.dropna(subset=["Écart relatif (%)"])
        fig = px.bar(indic, x="Grandeur", y="Écart relatif (%)", title="Écarts par rapport au cas DWSIM de référence", **PX)
        montrer(fig, p, "dwsim", "Comparer des conditions et une base temporelle identiques pour interpréter les écarts.")
    else:
        st.info("Le cas fourni est exprimé en masse par lot. Vous pouvez importer un scénario DWSIM en débit.")
    importes = st.file_uploader("Importer un CSV DWSIM", type=["csv"])
    if importes is None:
        return
    try:
        data = pd.read_csv(BytesIO(importes.getvalue()), sep=None, decimal=",", engine="python")
    except UnicodeDecodeError:
        data = pd.read_csv(BytesIO(importes.getvalue()), sep=";", encoding="cp1252", decimal=",")
    except (ValueError, pd.errors.ParserError) as erreur:
        st.error(f"CSV illisible — {erreur}")
        return
    if data.empty or len(data.columns) < 2:
        st.error("Le CSV doit contenir au moins un courant et sa valeur numérique.")
        return
    a, b, c = st.columns(3)
    flux = a.selectbox("Colonne de courant", data.columns)
    colonne = b.selectbox("Colonne de valeur", data.columns, index=1)
    unites = ["kg/s", "kg/h", "g/s", "kW", "W", "kJ/h"]
    if p.laboratoire:
        unites += ["g/lot", "kg/lot", "kJ/lot"]
    unite = c.selectbox("Unité DWSIM", unites, index=unites.index("g/lot") if p.laboratoire else 0)
    puissances = unite in {"kW", "W", "kJ/h", "kJ/lot"}
    if puissances:
        python = {nom: val for nom, val in r.energie.items() if val is not None}
    else:
        python = {"Alimentation": p.masse, "Vapeur H₂O": r.eau_evaporee, "Condensat": r.eau_evaporee,
                  "Concentré total": r.concentre.sum(), **{e.nom: e.seche.sum() for e in r.etapes}}
        if r.purge is not None and r.converge:
            python.update({"Purge": r.purge.sum(), "Recyclage": r.recycle.sum(),
                           "Effluents de purification": r.effluents.sum()})
    lignes = []
    for nom, valeur in python.items():
        choix = [None, *data[flux].dropna().astype(str).unique().tolist()]
        courant = st.selectbox(f"Associer « {nom} »", choix, format_func=lambda x: x or "Choisir un courant", key=f"assoc-{nom}")
        if courant is None:
            continue
        correspondances = data.loc[data[flux].astype(str) == courant, colonne]
        if len(correspondances) != 1:
            st.warning(f"Le courant « {courant} » apparaît plusieurs fois.")
            continue
        try:
            nombre = float(str(correspondances.iloc[0]).replace(" ", "").replace(",", "."))
            if not np.isfinite(nombre):
                raise ValueError
        except ValueError:
            st.warning(f"Valeur numérique indisponible pour « {courant} ».")
            continue
        facteur = {"g/lot": 0.001, "kg/lot": 1.0, "kJ/lot": 1.0}
        normalise = nombre * facteur[unite] if unite in facteur else convertir_dwsim(nombre, unite, p)
        lignes.append({"Python · flux": nom, "DWSIM · flux": courant, "Python": valeur,
                       "DWSIM / référence": normalise, "Unité": ("kJ/lot" if p.laboratoire else "kJ/h") if puissances else p.unite})
    if lignes:
        resultats_import = ecarts(pd.DataFrame(lignes))
        table(resultats_import)
        csv_download("Télécharger la comparaison importée", resultats_import, "G11-comparaison-DWSIM.csv")


def documentation(p, r, publie):
    st.title("Documentation et exports")
    st.markdown("**Évaporation** — bilan d’eau libre. **Cristallisation** — équilibre binaire et bilan du Ni. **Purification** — filtration, dissolution au lavage et conservation de l’eau liée.")
    st.latex(r"m_{\rm Ni}=m_{\rm NiSO_4}\frac{M_{\rm Ni}}{M_{\rm NiSO_4}}"
             r"\,,\quad R=rL\,,\quad P=(1-r)L")
    st.subheader("Hypothèses et périmètre des calculs")
    for hypothese in HYPOTHESES:
        st.markdown(f"- {hypothese}")
    st.caption("Masse molaire du Ni · " + str(M_NI) + " g/mol. Le dimensionnement industriel exige des données d’auxiliaires, de cinétique et de thermique spécifiques.")
    st.subheader("Références")
    st.markdown(
        "- [Choi et Azimi (2023), données expérimentales](https://doi.org/10.1039/D3RA04280D)\n"
        "- [Manomenova, Rudneva et Voloshin (2016), diagramme NiSO₄–eau](https://www.russchemrev.org/RCR4530pdf)\n"
        "- [Danish EPA, tableau 1.3.B d’après Gmelin](https://doczz.net/doc/2159525/nickel-sulfate---the-danish-environmental-protection-agency)\n"
        "- [Kalakech et al. (2026), lavage par déplacement après extraction par solvant](https://doi.org/10.1039/D6RA06711E)\n"
        "- [Kinnunen et al. (2024), filière de production directe](https://doi.org/10.1007/S40831-024-00864-9)\n"
        "- [NIST, coefficients d’Antoine de l’eau](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=4)\n"
        "- [Dépôt du Groupe 11, base DWSIM et documentation](https://github.com/HAFSAMESSAOUDI/EC-2026-G11-Sulfate-Nickel)"
    )
    st.caption("Choi et Azimi étudient deux repulpages d’une solution synthétique. Kalakech et al. évaluent le lavage par déplacement pour une alimentation représentative de l’agromine après extraction par solvant. Kinnunen et al. intègrent des opérations de séparation en amont. Les rendements et limites de ces études restent associés à leurs alimentations.")
    with st.expander("Propriétés disponibles"):
        table(pd.read_csv(DATA / "proprietes.csv"))
    st.subheader("Télécharger les résultats")
    if publie:
        feuilles = {"Expérience Choi 2023": experimental(), "Phases": pd.read_csv(DATA / "choi_phases.csv"),
                    "Paramètres du lot nominal": pd.read_csv(DWSIM / "entrees.csv", sep=";", decimal=",")}
        scenario = "experience-Choi-2023"
    else:
        scenario = identifiant(p)
        param = asdict(p)
        param.pop("traces")
        param.update({f"{i} (g/kg)": v for i, v in zip(ELEMENTS, p.traces)})
        feuilles = {**diagnostic(), **etude_physique(), "Bilan": pd.DataFrame([indicateurs(p, r)]), "Opérations": tableau_etapes(p, r),
                    "Essais nominaux 60 et 65": essais_lavage(),
                    "Énergie": pd.DataFrame(r.energie.items(), columns=["Poste", "Apport (kJ/lot ou kJ/h)"]),
                    "Paramètres": pd.DataFrame([param]), "Hypothèses": pd.DataFrame({"Hypothèse": HYPOTHESES}),
                    "État du calcul": pd.DataFrame({"Message": r.avis or ["Calcul exécuté"]})}
        if r.residus is not None:
            feuilles["Résidus"] = pd.DataFrame({"Composant": NOMS_COMPOSANTS, p.unite: r.residus})
        reference = st.session_state.get("reference-scenario", NOMINAL)
        comparaison = comparer_scenarios(p, r, reference)
        if comparaison is not None:
            feuilles["Comparaison scénarios"] = comparaison
        if p.laboratoire:
            feuilles["DWSIM"] = comparaison_nominale(p, r)
    feuilles["Solubilité"] = pd.read_csv(DATA / "solubilite.csv")
    st.download_button("Télécharger le classeur Excel", xlsx(feuilles), f"G11-{scenario}.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary")
    selection = st.selectbox("Tableau CSV", list(feuilles))
    csv_download("Télécharger le tableau CSV", feuilles[selection], f"G11-{scenario}.csv")
    st.caption("Pour exporter une figure au format PNG, utilisez le bouton appareil photo dans sa barre d’outils.")


with st.sidebar:
    st.markdown("### Sulfate de nickel")
    st.caption("Groupe 11 · Simulateur de procédé")
    mode = st.radio("Mode de simulation", MODES, key="mode")
    st.divider()
    page = st.radio("Navigation", PAGES, key="navigation", label_visibility="collapsed")

if mode == MODES[2]:
    from GUI.vue_v2 import afficher
    afficher(page, PAGES)
    st.stop()

p = st.session_state["projet-parametres"]
publications = mode == MODES[0]
r = calculer(NOMINAL if publications else p)
for nom, ecran in zip(PAGES, (accueil, parametres, pfd, evaporation, cristallisation,
                              purification, bilans, optimisation, comparaison, documentation)):
    if page == nom:
        ecran(p, r, publications)
