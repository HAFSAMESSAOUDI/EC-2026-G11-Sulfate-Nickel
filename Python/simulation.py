"""Bilans couplés de matière et d'énergie. Toutes les masses sont en kg."""

from dataclasses import dataclass, replace
from math import isfinite

import numpy as np

from .solubilite import M_EAU, M_NI, M_SEL, NI_DANS_SEL, HorsDomaine, pression_eau, solubilite

ELEMENTS = ("Mg", "Zn", "Cu", "Ca", "K", "Na")
NOMS_COMPOSANTS = ("NiSO₄ anhydre", "H₂O", *ELEMENTS, "SO₄ associé aux traces")
# Choi et Azimi §2.1. K₂SO₄ est une hypothèse de fermeture pour le K mesuré.
MASSES_METALLIQUES = (24.305, 65.38, 63.546, 40.078, 39.0983, 22.98977)
SO4_PAR_METAL = (M_SEL - M_NI) / (
    np.array(MASSES_METALLIQUES) * np.array([1, 1, 1, 1, 2, 2]))
TOLERANCE = 1e-9
ITERATIONS_MAX = 500


@dataclass(frozen=True)
class Parametres:
    masse: float = 1.90272
    laboratoire: bool = True
    duree_h: float = 1.0
    densite: float = 1.26848
    nickel: float = 70.11
    traces: tuple[float, ...] = (0.87, 0.55, 0.21, 0.02, 0.01, 0.007)
    t_initiale: float = 25.0
    t_evap: float = 50.0
    t_crist: float = 50.0
    pression: float = 123.0
    evaporation: float = 0.60
    cycles: int = 2
    solides: float = 0.15
    lavage: float = 0.10
    humidite: float = 0.05
    recyclage: float = 0.0
    chaleur_recup: float = 0.0
    cp: float = 3.8
    chaleur_latente: float = 2382.0
    enthalpie_crist: float | None = None
    auxiliaires: float | None = None
    deplacement: bool = False
    ion_commun: bool = False
    part_deplacement: float = 0.0
    partage_mg_zn: tuple[float, float] = (0., 0.)
    perte_maturation: float = 0.
    facteur_solubilite: float = 1.

    @property
    def unite(self) -> str:
        return "kg/lot" if self.laboratoire else "kg/h"

    def valider(self) -> None:
        if (len(self.partage_mg_zn) != 2 or min(self.partage_mg_zn) < 0
                or not 0 <= self.perte_maturation < 1 or not 0.9 <= self.facteur_solubilite <= 1.1):
            raise ValueError("Paramètres de maturation ou de partage hors domaine.")
        nombres = (*self.partage_mg_zn, self.masse, self.duree_h, self.densite, self.nickel, *self.traces,
                   self.t_initiale, self.t_evap, self.t_crist, self.pression,
                   self.cp, self.chaleur_latente)
        if any(not isfinite(n) for n in nombres):
            raise ValueError("Tous les paramètres doivent être finis.")
        if min(self.masse, self.duree_h, self.densite, self.pression, self.cp, self.chaleur_latente) <= 0:
            raise ValueError("Masse, durée, densité, pression et propriétés thermiques doivent être positives.")
        if len(self.traces) != len(ELEMENTS) or min((self.nickel, *self.traces)) < 0:
            raise ValueError("Renseigner une concentration positive ou nulle pour chaque élément.")
        if self.nickel / NI_DANS_SEL + sum(self.traces) + np.dot(self.traces, SO4_PAR_METAL) >= 1000:
            raise ValueError("La composition doit laisser une masse d’eau initiale positive.")
        if not isinstance(self.cycles, int) or not 0 <= self.cycles <= 10:
            raise ValueError("Le nombre entier de repulpages doit être compris entre 0 et 10.")
        fractions = (self.part_deplacement, self.evaporation, self.lavage, self.humidite, self.recyclage, self.chaleur_recup)
        if any(not 0 <= f <= 1 for f in fractions) or not 0 < self.solides <= 1 or self.humidite >= 1:
            raise ValueError("Vérifier les fractions, les solides et l’humidité libre.")
        if self.enthalpie_crist is not None and not isfinite(self.enthalpie_crist):
            raise ValueError("L’enthalpie de cristallisation doit être finie.")
        if self.auxiliaires is not None and (not isfinite(self.auxiliaires) or self.auxiliaires < 0):
            raise ValueError("Les auxiliaires doivent être positifs ou nuls.")


@dataclass
class Equilibre:
    solide: np.ndarray
    liquide: np.ndarray
    saturation: float | None
    csat: float
    hydrate: int


@dataclass
class Etape:
    nom: str
    solide: np.ndarray
    liquide: np.ndarray
    seche: np.ndarray
    vapeur: float
    lessive: np.ndarray
    eau_lavage: float
    solution_saturee: np.ndarray
    masse_gateau: float
    dissolution_lavage: float


@dataclass
class Resultat:
    frais: np.ndarray
    entree: np.ndarray
    concentre: np.ndarray
    eau_evaporee: float
    etapes: list[Etape]
    equilibre: Equilibre | None
    equilibre_evap: Equilibre | None
    purge: np.ndarray | None
    effluents: np.ndarray | None
    recycle: np.ndarray
    residus: np.ndarray | None
    energie: dict[str, float | None]
    avis: list[str]
    iterations: int
    converge: bool

    @property
    def produit(self) -> Etape | None:
        return self.etapes[-1] if self.etapes else None

    @property
    def nickel_externe(self) -> float:
        return nickel(self.frais) + sum(nickel(e.solution_saturee) for e in self.etapes)

    @property
    def recuperation(self) -> float | None:
        if self.produit is None or not self.converge or self.nickel_externe <= 0:
            return None
        return 100 * nickel(self.produit.seche) / self.nickel_externe


def nickel(courant: np.ndarray) -> float:
    return float(courant[0]) * NI_DANS_SEL


def alimentation(p: Parametres) -> np.ndarray:
    sulfate = np.dot(p.traces, SO4_PAR_METAL)
    courant = np.array([p.nickel / NI_DANS_SEL, 0, *p.traces, sulfate]) * p.masse / 1000
    courant[1] = p.masse - courant.sum()
    return courant


def equilibrer(courant: np.ndarray, temperature: float, ion_commun: bool = False, facteur: float = 1.) -> Equilibre:
    rapport, hydrate = solubilite(temperature)
    rapport *= facteur
    eau_liee_par_sel = hydrate * M_EAU / M_SEL
    sel, eau = courant[:2]
    saturation = float(sel / eau / rapport) if eau > 0 else None
    sec = max(0.0, float((sel - rapport * eau) / (1 - rapport * eau_liee_par_sel)))
    if ion_commun and courant[-1] > 0:
        # Sulfate des traces en équivalent NiSO4. Activités idéales uniquement.
        extra = courant[-1] * M_SEL / (M_SEL - M_NI)
        saturation = float(np.sqrt(sel * (sel + extra)) / (eau * rapport)) if eau else None
        if eau <= sel * eau_liee_par_sel:
            raise HorsDomaine("Eau insuffisante pour garder les traces en solution.")
        bas, haut = 0.0, sel
        if saturation > 1:
            for _ in range(60):
                milieu = (bas + haut) / 2
                x = sel - milieu
                if x * (x + extra) > (rapport * (eau - milieu * eau_liee_par_sel)) ** 2:
                    bas = milieu
                else:
                    haut = milieu
        sec = bas
    if sec > min(sel, eau / eau_liee_par_sel) + TOLERANCE:
        raise HorsDomaine("Eau insuffisante pour le modèle à hydrate unique.")
    sec = min(sec, sel, eau / eau_liee_par_sel)
    solide = np.zeros_like(courant)
    solide[:2] = (sec, sec * eau_liee_par_sel)
    return Equilibre(solide, np.maximum(courant - solide, 0), saturation, rapport, hydrate)


def laver(nom: str, eq: Equilibre, p: Parametres, ajout: np.ndarray, inclus=None) -> Etape:
    """Deux scénarios de contact. L'humidité est la fraction de liqueur retenue."""
    solide = eq.solide
    retention = min(float(eq.liquide.sum()), float(solide.sum()) * p.humidite / (1 - p.humidite))
    liquide_gateau = (eq.liquide * (retention / eq.liquide.sum())
                      if retention > 0 else np.zeros_like(solide))
    masse_gateau = float(solide.sum()) + retention
    eau_lavage = p.lavage * masse_gateau
    eau = np.zeros_like(solide)
    eau[1] = eau_lavage
    if p.deplacement:
        # Déplacement idéal à masse de pores fixe, sans dissolution du solide.
        remplace = min(retention, eau_lavage)
        reste = liquide_gateau * (1 - remplace / retention) if retention else np.zeros_like(solide)
        reste[1] += remplace
        lessive = liquide_gateau + eau - reste
        apres_lavage = solide
    else:
        fixe = np.zeros_like(solide) if inclus is None else inclus
        lave = equilibrer(solide - fixe + liquide_gateau + eau, p.t_crist, p.ion_commun, p.facteur_solubilite)
        apres_lavage = lave.solide + fixe
        retention = min(float(lave.liquide.sum()), float(apres_lavage.sum()) * p.humidite / (1 - p.humidite))
        reste = (lave.liquide * (retention / lave.liquide.sum())
                 if retention > 0 else np.zeros_like(solide))
        lessive = lave.liquide - reste
    # Le NiSO₄ dissous dans les pores se dépose en hydrate au séchage.
    liee = float(reste[0]) * eq.hydrate * M_EAU / M_SEL
    if liee > reste[1] + TOLERANCE:
        raise HorsDomaine("Eau insuffisante pour hydrater le sel résiduel au séchage.")
    vapeur = max(0.0, float(reste[1]) - liee)
    seche = apres_lavage + reste
    seche[1] -= vapeur
    return Etape(nom, apres_lavage, eq.liquide - liquide_gateau, seche, vapeur,
                 lessive, eau_lavage, ajout, masse_gateau,
                 max(0.0, float(solide.sum() - apres_lavage.sum())))


def _passage(p: Parametres, entree: np.ndarray) -> tuple:
    concentre = entree.copy()
    eau_evaporee = float(entree[1]) * p.evaporation
    concentre[1] -= eau_evaporee
    # Perte additionnelle exprimée en fraction de l’eau après évaporation.
    perte = concentre[1] * p.perte_maturation
    concentre[1] -= perte
    eau_evaporee += perte
    equilibre = equilibrer(concentre, p.t_crist, p.ion_commun, p.facteur_solubilite)
    # Partage apparent D = (i/Ni)solide / (i/Ni)liquide.
    # Approximation de traces au premier ordre, sels anhydres immobilisés
    # pendant le premier lavage, remis en solution au repulpage.
    inclus = np.zeros_like(entree)
    for i, d in enumerate(p.partage_mg_zn, 2):
        poids = d * equilibre.solide[0]
        if poids > 0:
            inclus[i] = equilibre.liquide[i] * poids / (equilibre.liquide[0] + poids)
            inclus[-1] += inclus[i] * SO4_PAR_METAL[i-2]
    equilibre.liquide -= inclus
    equilibre.solide += inclus
    etapes = [laver("Cristaux bruts", equilibre, p, np.zeros_like(entree), inclus)]
    if p.part_deplacement and not p.deplacement:
        # Deux fractions du gâteau initial traitées en parallèle.
        melange = etapes[0]
        piston = laver(melange.nom, equilibre, replace(p, deplacement=True), melange.solution_saturee, inclus)
        f = p.part_deplacement
        etapes[0] = Etape(melange.nom, **{
            k: (1 - f) * v + f * getattr(piston, k)
            for k, v in vars(melange).items() if k != "nom"
        })
    for numero in range(1, p.cycles + 1):
        precedent = etapes[-1].seche
        ajout = np.zeros_like(entree)
        masse_ajout = float(precedent.sum()) * (1 / p.solides - 1)
        ajout[1] = masse_ajout / (1 + equilibre.csat)
        ajout[0] = masse_ajout - ajout[1]
        suivant = equilibrer(precedent + ajout, p.t_crist, p.ion_commun, p.facteur_solubilite)
        etapes.append(laver(f"Repulpage {numero}", suivant, p, ajout))
    eaux_meres = etapes[0].liquide
    effluents = sum((e.lessive for e in etapes), np.zeros_like(entree))
    effluents += sum((e.liquide for e in etapes[1:]), np.zeros_like(entree))
    return concentre, eau_evaporee, equilibre, etapes, eaux_meres, effluents


def simuler(p: Parametres) -> Resultat:
    p.valider()
    frais = alimentation(p)
    recycle = np.zeros_like(frais)
    avis = []
    converge = False
    equilibre = equilibre_evap = purge = effluents = residus = None
    etapes = []
    iterations = 0

    for passage in range(1, ITERATIONS_MAX + 1):
        entree = frais + recycle
        concentre = entree.copy()
        eau_evaporee = float(entree[1]) * p.evaporation
        concentre[1] -= eau_evaporee
        try:
            concentre, eau_evaporee, equilibre, etapes, eaux_meres, effluents = _passage(p, entree)
        except HorsDomaine as erreur:
            avis.append(str(erreur))
            equilibre, etapes, purge, effluents = None, [], None, None
            break
        iterations = passage
        purge = (1 - p.recyclage) * eaux_meres
        prochain = p.recyclage * eaux_meres
        if p.recyclage == 1 and np.any(eaux_meres > 0):
            avis.append("Purge nulle. Le régime stationnaire n'est pas démontré.")
            break
        if not np.isfinite(prochain).all() or prochain.sum() > 1e6 * p.masse:
            avis.append("Le recyclat dépasse la limite numérique de la boucle. Augmenter la purge.")
            break
        norme = float(np.max(np.abs(prochain - recycle)))
        if norme <= TOLERANCE * p.masse:
            converge = True
            break
        if passage < ITERATIONS_MAX:
            recycle = prochain
    if etapes and not converge and iterations == ITERATIONS_MAX:
        avis.append(f"Recyclage sans convergence après {ITERATIONS_MAX} itérations.")
    try:
        avant = entree.copy()
        avant[1] *= 1 - p.evaporation
        equilibre_evap = equilibrer(avant, p.t_evap, p.ion_commun, p.facteur_solubilite)
    except HorsDomaine as erreur:
        avis.append(f"Partage des phases à l’évaporation indisponible. {erreur}")

    p_eau = pression_eau(p.t_evap)
    if p_eau is None:
        avis.append("La corrélation de pression de l’eau pure est hors de son domaine.")
    elif abs(p_eau - p.pression) / p_eau > 0.05:
        avis.append(f"Pression saisie éloignée de la saturation de l’eau pure ({p_eau:.1f} mbar).")
    if equilibre and not 31.5 <= p.t_crist <= 53.3:
        avis.append("La température sort du domaine documenté de l’α-hexahydrate (31,5–53,3 °C).")
    if converge:
        externes = frais + sum((e.solution_saturee for e in etapes), np.zeros_like(frais))
        externes[1] += sum(e.eau_lavage for e in etapes)
        sorties = etapes[-1].seche + purge + effluents
        sorties[1] += eau_evaporee + sum(e.vapeur for e in etapes)
        residus = externes - sorties

    prechauffage = (p.masse + float(recycle.sum())) * p.cp * max(0.0, p.t_evap - p.t_initiale)
    evaporation = eau_evaporee * p.chaleur_latente
    condensation = evaporation
    credit = min(condensation * p.chaleur_recup, prechauffage + evaporation)
    sechage = p.chaleur_latente * sum(e.vapeur for e in etapes) if etapes else None
    cristallisation = (float(equilibre.solide.sum()) * p.enthalpie_crist
                       if equilibre is not None and p.enthalpie_crist is not None else None)
    refroidissement = (float(concentre.sum()) * p.cp * abs(p.t_crist - p.t_evap)
                       if equilibre is not None else None)
    besoin = prechauffage + evaporation - credit
    if refroidissement is not None and p.t_crist > p.t_evap:
        besoin += refroidissement
    froid = (refroidissement if p.t_crist < p.t_evap else 0.0) if equilibre is not None else None
    energie = {
        "Préchauffage": prechauffage, "Évaporation": evaporation,
        "Condensation disponible": condensation, "Chaleur récupérée": credit,
        "Chauffage vers la cristallisation": (refroidissement if p.t_crist > p.t_evap else 0.0) if equilibre else None,
        "Refroidissement sensible (charge froide)": froid, "Cristallisation (signée)": cristallisation,
        "Séchage (chaleur latente seule)": sechage, "Auxiliaires": p.auxiliaires,
        "Total des apports modélisés": besoin + (sechage or 0) + max(0.0, cristallisation or 0) + (p.auxiliaires or 0),
    }
    return Resultat(frais, entree, concentre, eau_evaporee, etapes, equilibre, equilibre_evap,
                    purge, effluents, recycle, residus, energie, avis, iterations, converge)
