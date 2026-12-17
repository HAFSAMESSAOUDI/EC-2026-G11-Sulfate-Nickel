# Interface Streamlit

Depuis la racine, exécuter `python -m streamlit run GUI/app.py`. Les dix écrans partagent un scénario prédictif actif et le moteur de calcul du dossier `Python`.

## Mode C · DWSIM V2

Depuis la racine, lancer LANCER_APPLICATION.bat. Le mode C démarre sur R25.
R00 coupe le retour des eaux mères. Le choix Essai personnalisé permet
de changer le retour, le retrait des six impuretés, l’évaporation et le débit.
Valider avec Recalculer. Les modes A et B restent disponibles dans la barre latérale.

Le calcul de Python/procede_v2.py utilise les paramètres de séparation du
modèle 9.0.4. La page DWSIM / Python lit les résultats de Resultats/V2 et
compare les 37 courants matière, composant par composant. Il ne s’agit pas
d’une connexion en direct. Les essais personnalisés ne modifient pas les fichiers.
La page Documentation donne accès aux deux simulations natives.

PR01 contient l’hydrate équivalent et les traces. RJ01 réunit les liqueurs.
Le calcul de récupération inclut Sa2 et Sa3. Le polissage à 99,5 % reste
hypothétique et les sept critères examinés ne certifient pas la qualité batterie.
Les énergies Python sont des estimations distinctes des puissances DWSIM.

Pour vérifier l’application avec les dépendances installées, exécuter
python -m pytest -q depuis la racine du projet.


### Installation dans un environnement Python 3.12

Depuis la racine, exécuter `python -m pip install -r requirements.txt`, puis `python -m streamlit run GUI/app.py`. Les fichiers CSV sous Resultats/V2 servent de références. Le mode C ne nécessite pas que DWSIM soit ouvert.

# Interface thermique locale

Avec Python 3.11.9 et Tk 8.6, exécuter `python GUI/app_thermique.py` depuis la racine. Tester `python -m tkinter` si Tk est absent. L’interface utilise le modèle du dossier Python. Aucun serveur ni compte en ligne n’est nécessaire.


## Étude complémentaire du recyclage

Depuis la racine, installer les dépendances avec `python -m pip install -r GUI/requirements.txt` puis lancer `python -m streamlit run GUI/scenario_continu.py`. Les débits en kg/h appartiennent à une simulation exploratoire. Le modèle de référence reste celui du lot de laboratoire.
