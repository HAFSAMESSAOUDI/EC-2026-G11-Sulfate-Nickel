Reproduction du travail
==========================================================================================

Versions et périmètre
--------------------------------------------------------------------------------

Cette édition locale du 15 décembre 2026 est destinée à ABAACH Maroua et AMMAR Olaya, groupe 11. Les calculs et l’interface ont été testés avec Python 3.11.9 et Tk 8.6 sous Windows. Le rapport utilise Python 3.12.16 et Sphinx 9.1.0. Une installation Python 3.12 avec Tcl/Tk permet de réunir ces usages.

Le dossier `DWSIM` contient le modèle et les entrées. Les scripts `Python/modele.py` et `GUI/app.py` utilisent la bibliothèque standard. Les résultats numériques se trouvent dans `Resultats`. Conserver ces quatre répertoires au même niveau que `docs` pour les inclusions Sphinx.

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
   .\.venv\Scripts\python.exe GUI/app.py

3. Vérifier le scénario 60 % et 20 % du chapitre 6 puis fermer la fenêtre. Les figures utilisent les CSV et le journal `Resultats/solve.txt`. Ce journal doit être mis à jour si le calcul natif change.
4. Construire le rapport en traitant les avertissements comme des erreurs.

.. code-block:: powershell

   .\.venv\Scripts\python.exe -m sphinx -n -W --keep-going -b html docs docs/_build/html
   Start-Process .\docs\_build\html\index.html

Une version déjà construite est fournie dans l’archive. L’ouvrir après extraction complète pour conserver la navigation, les images et les téléchargements.

Traçabilité et revue
--------------------------------------------------------------------------------

L’archive représente une version locale. Aucun commit ou tag distant ne lui est encore associé. La répartition individuelle des tâches reste à renseigner par les deux étudiantes selon leurs contributions effectives.

Pour la revue, créer une branche de travail, conserver les résultats avec leurs scripts, puis ouvrir une Pull Request vers `main`. Indiquer la répartition des tâches et l’identifiant du commit évalué. La publication dépend du contrôle `docs-build` et de l’approbation de HAFSAMESSAOUDI.
