from dataclasses import replace
import pytest
from Python.diagnostic import diagnostic, fraction
from Python.simulation import Parametres, simuler


def test_controles():
    t = diagnostic()["Essais physiques"]
    assert len(t) == 8
    assert t["Résidu max (kg)"].max() < 1e-10
    assert t.loc[t["Taux (%)"] == 65, "Écart final (%)"].isna().all()
    for _, g in t.groupby("Modèle"):
        assert g["Déplacement initial (%)"].nunique() == 1
        if g["Déplacement initial (%)"].iloc[0]:
            assert g["Ni lavage (g/kg)"].iloc[0] == pytest.approx(104.55)


def test_limites():
    p = Parametres(traces=(0.,)*6)
    assert simuler(p).produit.seche == pytest.approx(simuler(replace(p, ion_commun=True)).produit.seche)
    with pytest.raises(ValueError):
        fraction(Parametres(), 999)


def test_partage_et_maturation():
    from Python.diagnostic import etude
    t = etude()["Sensibilité"]
    assert len(t) == 22
    assert t["Résidu max (kg)"].max() < 1e-10
    assert t.loc[t["Taux (%)"] == 65, "Écart (%)"].isna().all()
    p = Parametres(ion_commun=True, partage_mg_zn=(.5,.55))
    a = simuler(p)
    b = simuler(replace(p, perte_maturation=.01))
    assert b.eau_evaporee-a.eau_evaporee == pytest.approx(.004*a.frais[1])
    assert b.equilibre_evap.solide == pytest.approx(a.equilibre_evap.solide)
    assert b.equilibre.solide.sum() > a.equilibre.solide.sum()
    assert a.equilibre.solide[2] / a.equilibre.solide[0] == pytest.approx(
        .5*a.equilibre.liquide[2]/a.equilibre.liquide[0])
