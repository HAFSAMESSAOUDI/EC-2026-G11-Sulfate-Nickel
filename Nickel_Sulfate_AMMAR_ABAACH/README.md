# Production de NiSO₄·6H₂O — AMMAR Olaya et ABAACH Maroua
Prototype scientifique du procédé aval de concentration, cristallisation évaporative, séparation, repulping et recyclage.

## Exécution
Python 3.10+ : `python run.py` (sans dépendances externes), `python -m unittest discover -s tests`.
GUI : `pip install -r requirements.txt`, puis `streamlit run app.py`.
Documentation : `sphinx-build -b html docs docs/_build/html`.

## État
Modèle Python exécuté et tests de bilan réalisés. GUI et Sphinx fournis en source, non déployés ni testés ici. DWSIM : benchmark eau uniquement sous forme de script non exécuté, pas de flowsheet salin natif. Pas de comparaison DWSIM/Python réelle ni de certification batterie. Ce ZIP est une base de travail, pas le livrable final.

## Hypothèses et traçabilité
Choi & Azimi (2023), DOI 10.1039/D3RA04280D : table 1 alimentation réelle synthétique (70,11 g Ni/kg), table 2 liquide après agitation nocturne (134,13 g Ni/kg) pris comme concentration apparente de sortie, tables 2/3 ratios de partage apparents à 60% évaporation. À 60% évaporation, la concentration mesurée avant agitation est 137,84 g/kg et le bilan binaire simplifié prédit au maximum 137,22 g/kg sans cristaux : incompatibilité qui interdit une validation quantitative directe. Le choix de 134,13 permet une estimation après maturation, pas une solubilité thermodynamique. Les réductions Mg 77% puis 26% sont appliquées successivement à titre empirique, sans modéliser la solution de lavage ni les pertes de nickel. Les traces sont traitées séparément et ignorées dans le bilan binaire. Le zéro Na mesuré ne démontre pas une absence réelle. Le débit 10 000 kg/h est une hypothèse de mise à l'échelle, pas une mesure. Cp 3,5 kJ/kg/K et chaleur latente 2383 kJ/kg sont des approximations; chaleur de cristallisation, pertes, condensation, séchage, chaleur de recyclage et lavage non modélisés.
Article industriel 2024 DOI 10.1007/s40831-024-00864-9 : référence de contexte (46 g Ni/L, 2,2 t/h), pas utilisée pour calibrer la solution de Choi; conversion g/L → g/kg nécessite densité. Article Kalakech et al. 2026 DOI 10.1039/D6RA06711E : référence lavage et qualité; 99,99% rapporté pour une alimentation différente. Les limites de qualité sont indicatives, pas une norme universelle. Aucun résultat de pureté globale n'est calculé à partir des seules traces.

## Déploiement
Déposer les fichiers dans le dépôt attribué par l'enseignante. Utiliser son workflow GitHub Pages existant pour Sphinx; sur Streamlit Community Cloud sélectionner app.py et configurer l'accès au dépôt. Aucun déploiement effectué.
