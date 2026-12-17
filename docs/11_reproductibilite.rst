Reproduction du travail
==========================================================================================

Rejouer la V2
--------------------------------------------------------------------------------

1. Télécharger les deux fichiers du :doc:`04_dwsim`. Pour chaque fichier, lancer **Solve** dans DWSIM Classic 9.0.4. Contrôler le débit, la température et les fractions massiques de PR01, RJ01 et D01.
2. Dans le dépôt, conserver ensemble les fichiers **R00.csv**, **R25.csv** et **controle.py** sous **Resultats/V2**. Les colonnes Water à Hydrate sont des fractions massiques. Les autres colonnes donnent le débit en g/h, la température en K, la pression en Pa ou la puissance en kW. Les cellules non applicables sont vides.
3. Depuis la racine du dépôt, exécuter le contrôle et reconstruire les pages.

.. code-block:: powershell

   py -3.12 Resultats/V2/controle.py
   py -3.12 -m pip install -r docs/requirements.txt
   py -3.12 -m sphinx -n -W --keep-going -b html docs docs/_build/html

Le contrôle attend des résidus inférieurs à 10⁻⁶ g/h. Il lit des exports sauvegardés, sans relancer DWSIM. En cas de modification, réexporter les courants dans les mêmes unités avant de comparer. Les instructions suivantes concernent les autres cas du dépôt.

Reproduire les études antérieures
--------------------------------------------------------------------------------

Versions et périmètre
--------------------------------------------------------------------------------

Cette édition locale du 15 décembre 2026 est destinée à ABAACH Maroua et AMMAR Olaya, groupe 11. Les calculs et l’interface ont été testés avec Python 3.11.9 et Tk 8.6 sous Windows. Le rapport utilise Python 3.12.16 et Sphinx 9.1.0. Une installation Python 3.12 avec Tcl/Tk permet de réunir ces usages.

Le dossier `DWSIM` contient le modèle et les entrées. Les scripts `Python/modele.py` et `GUI/app_thermique.py` utilisent la bibliothèque standard. Les résultats numériques se trouvent dans `Resultats`. Conserver ces quatre répertoires au même niveau que `docs` pour les inclusions Sphinx.

Ordre des opérations
--------------------------------------------------------------------------------

1. Ouvrir `DWSIM/G11_Procede_complet.dwxml` sous DWSIM 9.0.4 et lancer Solve. Comparer les débits au fichier `DWSIM/flux.csv`. Pour actualiser la comparaison après modification, remplacer cet export en conservant les noms, le séparateur point-virgule et les masses en g par lot.
2. Depuis la racine extraite, exécuter les commandes PowerShell ci-dessous. La première ligne suppose que Python 3.12 est installé et enregistré auprès du lanceur Windows.

.. code-block:: powershell

   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r docs/requirements.txt
   .\.venv\Scripts\python.exe Python/modele.py
   .\.venv\Scripts\python.exe Python/purete.py
   .\.venv\Scripts\python.exe Python/test_purete.py
   .\.venv\Scripts\python.exe Python/figures.py
   .\.venv\Scripts\python.exe GUI/app_thermique.py

3. Vérifier le scénario 60 % et 20 % du chapitre 6 puis fermer la fenêtre. Les figures utilisent les CSV et le journal `Resultats/solve.txt`. Ce journal doit être mis à jour si le calcul natif change.
4. Construire le rapport en traitant les avertissements comme des erreurs.

.. code-block:: powershell

   .\.venv\Scripts\python.exe -m sphinx -n -W --keep-going -b html docs docs/_build/html
   Start-Process .\docs\_build\html\index.html

Ouvrir la page générée après compilation depuis la racine du dépôt.

Scénario continu distinct du lot nominal
-------------------------------------------------------

Le calcul complémentaire étudie un débit hypothétique de 10 000 kg/h à 50 °C. Le liquide après maturation à 134,13 g Ni/kg sert de référence apparente. Les résultats continus ne sont pas comparables directement aux masses du lot. Les deux calculs partagent les masses molaires, Cp et la chaleur latente dans Python/parametres.py.

.. code-block:: powershell

   python Python/scenario_continu.py
   python -m unittest discover -s Python -p "test_*.py"

Le sous-dossier Resultats/continu sépare les débits simulés des mesures du lot. Les facteurs de réduction du Mg de ce scénario illustrent les pourcentages du résumé de [CA23]_ à masse de solide constante. Pour le contrôle de pureté du lot, utiliser les tableaux 5 et 7 étudiés au :doc:`07_resultats`.

Traçabilité et revue
--------------------------------------------------------------------------------

Le cas scientifique initial est conservé dans le commit 13c220c de la première Pull Request. La répartition individuelle des tâches reste à renseigner par les deux étudiantes selon leurs contributions effectives.

Pour la revue, créer une branche de travail, conserver les résultats avec leurs scripts, puis ouvrir une Pull Request vers `main`. Indiquer la répartition des tâches et l’identifiant du commit évalué. La publication dépend du contrôle `docs-build` et de l’approbation de HAFSAMESSAOUDI.
