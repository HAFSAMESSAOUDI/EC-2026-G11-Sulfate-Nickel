# Calculs du groupe 11

Depuis la racine, exécuter avec Python 3.11 ou 3.12. Les calculs utilisent la bibliothèque standard.

1. `python Python/modele.py` compare les 30 masses du lot à DWSIM/flux.csv et calcule les scénarios thermiques.
2. `python Python/purete.py` exploite choi_solides.csv et vérifie le bilan binaire indépendant.
3. `python Python/figures.py` régénère le PFD et les résultats à partir du journal DWSIM et des exports.
4. `python -m unittest discover -s Python -p "test_*.py"` vérifie les deux scénarios.

## Étude complémentaire

`python Python/scenario_continu.py` utilise recyclage.py et produit Resultats/continu/base.json et sensitivity.csv. La base de 10 000 kg/h est hypothétique. Les titres liquides du tableau 2 de Choi et Azimi sont dans data/choi_2023.csv. La valeur de 134,13 g Ni/kg est une mesure après maturation, pas une solubilité validée. Les traces sont exclues du bilan binaire. Le facteur Mg de 0,23 puis 0,74 illustre les réductions du résumé à masse de solide constante. Il ne reproduit pas les analyses après lavage des tableaux 5 et 7. Les coefficients apparents de partage proviennent des tableaux 2 et 3 à 60 % d’évaporation.

Les masses molaires et les hypothèses thermiques communes sont dans parametres.py. Le scénario continu ne reproduit ni la durée ni les lavages du lot nominal. Ne pas additionner ses résultats aux masses du lot.
