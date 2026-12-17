# Groupe 11 — Évaporation et cristallisation 2026

## Application Streamlit du groupe 11

Sous Windows avec Python 3.12, lancer [LANCER_APPLICATION.bat](LANCER_APPLICATION.bat) après extraction du dépôt complet. Le mode C ouvre R25 et permet de choisir R00 ou un essai personnalisé. Voir le [guide des interfaces](GUI/README.md).


**Production de sulfate de nickel hexahydraté de qualité batterie**

ABAACH Maroua et AMMAR Olaya · Encadrement HAFSAMESSAOUDI

[Documentation scientifique](https://hafsamessaoudi.github.io/EC-2026-G11-Sulfate-Nickel/) · [Contribution](CONTRIBUTING.md)

## Quel calcul utiliser ?

| Cas | Entrée | Résultats | Guide |
| --- | --- | --- | --- |
| Référence de laboratoire | 1 902,72 g par lot | Masses, énergie et teneurs après lavage | [Python](Python/README.md) |
| Recyclage exploratoire | 10 000 kg/h par hypothèse | Débits stationnaires et sensibilité | [Scénario continu](Python/README.md#étude-complémentaire) |

Le lot de référence utilise les données de Choi et Azimi (2023). Les 148,3 g de cristaux finaux sont une cible de calibration. DWSIM véhicule la masse totale avec Water. La conformité à une spécification batterie reste à établir.

## Reproduire le travail

- [DWSIM 9.0.4](DWSIM/README.md) — ouvrir le fichier natif G11_Procede_complet.dwxml.
- [Calculs et tests](Python/README.md) — exécuter le cas de référence avant de régénérer les graphiques.
- [Interfaces](GUI/README.md) — utiliser Tkinter pour le bilan thermique par lot ou Streamlit pour le recyclage.
- [Résultats](Resultats/) — les CSV à la racine décrivent le lot. Le sous-dossier continu reçoit uniquement les sorties en kg/h.
- [Présentation](Presentation/) — consignes pour la soutenance.

## Construire la documentation

Avec Python 3.12 depuis la racine du dépôt, exécuter les commandes suivantes.

```powershell
python -m pip install -r docs/requirements.txt
python -m sphinx -n -W --keep-going -b html docs docs/_build/html
```

Ouvrir `docs/_build/html/index.html`. Les modifications passent par une branche et une Pull Request soumise à la revue de HAFSAMESSAOUDI.
