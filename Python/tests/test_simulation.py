from dataclasses import replace

import numpy as np
import pytest

from Python.simulation import Parametres, alimentation, equilibrer, nickel, simuler
from Python.solubilite import M_EAU, M_SEL, HorsDomaine, pression_eau, solubilite


@pytest.mark.parametrize("recyclage,cycles", [(0, 0), (0, 2), (0.3, 2), (0.55, 1)])
def test_fermeture_bilan_composants(recyclage, cycles):
    p = Parametres(recyclage=recyclage, cycles=cycles)
    r = simuler(p)
    assert r.converge
    assert len(r.etapes) == cycles + 1
    assert np.max(np.abs(r.residus)) <= 1.1e-9 * p.masse
    assert np.all(r.purge >= 0)
    assert r.recuperation == pytest.approx(100 * nickel(r.produit.seche) / r.nickel_externe)
    assert r.equilibre.solide[1] == pytest.approx(r.equilibre.solide[0] * 6 * M_EAU / M_SEL)
    if recyclage == 0:
        assert r.iterations == 1
        assert r.recycle.sum() == 0


def test_sous_saturation_et_dissolution():
    p = Parametres(evaporation=0, cycles=0)
    r = simuler(p)
    assert r.equilibre.saturation < 1
    assert r.produit.seche.sum() == 0
    r_lave = simuler(replace(p, evaporation=0.65, lavage=0.25))
    assert r_lave.produit.dissolution_lavage > 0
    assert r_lave.produit.vapeur >= 0


def test_solubilite_et_hydrates():
    assert solubilite(50) == (0.524, 6)
    assert solubilite(25) == (0.408, 7)
    assert solubilite(42.5)[0] == pytest.approx(0.4905)
    with pytest.raises(HorsDomaine):
        solubilite(100)
    assert pression_eau(50) == pytest.approx(123, rel=0.02)


def test_donnees_manquantes_et_purge_insuffisante():
    r = simuler(Parametres(t_crist=100))
    assert r.eau_evaporee > 0
    assert r.produit is None
    assert r.recuperation is None
    r = simuler(Parametres(recyclage=1))
    assert not r.converge
    assert r.residus is None
    assert any("Purge nulle" in msg for msg in r.avis)
    r = simuler(Parametres(recyclage=0.9999, cycles=4))
    assert not r.converge
    assert r.recuperation is None


def test_recalcul_et_energie():
    base = Parametres()
    r = simuler(base)
    modifie = simuler(replace(base, evaporation=0.66))
    assert modifie.eau_evaporee > r.eau_evaporee
    assert modifie.equilibre.solide.sum() > r.equilibre.solide.sum()
    credit = simuler(replace(base, chaleur_recup=0.2)).energie["Chaleur récupérée"]
    assert credit == pytest.approx(0.2 * r.eau_evaporee * base.chaleur_latente)
    assert r.energie["Cristallisation (signée)"] is None
    assert r.produit.seche.sum() != pytest.approx(0.1483)


@pytest.mark.parametrize("param", [Parametres(masse=float("nan")), Parametres(nickel=700),
                                  Parametres(humidite=1), Parametres(traces=(0,) * 5)])
def test_saisie_invalide(param):
    with pytest.raises(ValueError):
        simuler(param)


def test_equilibre_conserve_sel_et_eau():
    p = Parametres()
    entree = alimentation(p)
    entree[1] *= 0.4
    eq = equilibrer(entree, 50)
    np.testing.assert_allclose(eq.liquide + eq.solide, entree)
    assert eq.liquide[0] / eq.liquide[1] == pytest.approx(eq.csat)


@pytest.mark.parametrize("taux", [0.60, 0.65])
@pytest.mark.parametrize("deplacement", [False, True])
def test_bilan_independant_lavage_et_sechage(taux, deplacement):
    p = Parametres(evaporation=taux, deplacement=deplacement)
    r = simuler(p)
    assert r.frais[-1] == pytest.approx(0.008826145, abs=1e-9)
    assert r.frais[1] == pytest.approx(1.53900269)
    a = 6 * M_EAU / M_SEL
    sel = r.frais[0]
    eau = r.frais[1] * (1 - taux)
    # Règle du levier sur la base massique du système binaire.
    fraction_liquide = 0.524 / 1.524
    hydrate = (sel - fraction_liquide * (sel + eau)) / (1 / (1 + a) - fraction_liquide)
    assert r.equilibre.solide.sum() == pytest.approx(hydrate)
    entree = r.concentre
    for etape in r.etapes:
        assert etape.seche[1] == pytest.approx(etape.seche[0] * a)
        sortie = etape.seche + etape.liquide + etape.lessive
        sortie[1] += etape.vapeur - etape.eau_lavage
        np.testing.assert_allclose(sortie, entree + etape.solution_saturee, atol=1e-12)
        entree = etape.seche
    assert np.max(np.abs(r.residus)) < 1e-12
    assert r.energie["Total des apports modélisés"] == pytest.approx(
        1.90272 * 3.8 * 25 + 2382 * (r.frais[1] * taux + sum(e.vapeur for e in r.etapes)))
    if deplacement:
        assert r.produit.seche.sum() == pytest.approx(hydrate)


def test_transition_sans_extrapolation():
    for temperature in (30.5, 31.5, 34):
        with pytest.raises(HorsDomaine):
            solubilite(temperature)
