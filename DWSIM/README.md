# Groupe 11 — Évaporation et cristallisation 2026
ABAACH Maroua et AMMAR Olaya · Encadrement HAFSAMESSAOUDI

## Ouverture
DWSIM 9.0.4 Windows, File > Open > G11_Procede_complet.dwxml.
Utiliser Zoom All puis agrandir la partie étudiée. Lecture de gauche à droite.
Le fichier est autonome. Lancer Solve pour recalculer les flux.

## Périmètre
On part de la solution de sulfate de nickel déjà préparée. Les filières amont
des autres publications concernent des matières premières différentes.
E-101 porte la solution de 25 à 50 °C. E-102 représente l’évaporation sous vide.
V-101 partage la masse entre vapeur vers E-103 et concentré vers P-101.
Le condenseur vise 25 °C. La pompe représente le retour à pression atmosphérique.
CR-101 est une cuve de maturation de 2 L. Dans l’expérience, la nucléation débute
pendant l’évaporation puis la suspension est agitée une nuit à 50 °C après levée
du vide. Le découpage distingue ces fonctions du même réacteur expérimental.
Le premier ensemble lavage, filtration et séchage fournit les cristaux bruts.
Deux repulpages en solution saturée suivent, chacun avec lavage, filtration et
séchage. Les trois ajouts d’eau déminéralisée sont comptabilisés à l’entrée
des filtres pour représenter le rinçage du gâteau. Les filtrats incluent ces eaux.
Les eaux mères restent disponibles pour une autre cristallisation hors modèle.

## Calcul et hypothèses
DWSIM utilise Water seul comme substitut de masse totale, avec NRTL hérité
du fichier de base. Aucun paramètre binaire ne joue avec un composé unique.
Un lot est normalisé à une heure. Débit en kg/s × 3 600 000 = g par lot.
La base est différente de l’ancien fichier qui suivait uniquement le nickel.
Masse initiale = 133,4 / 0,07011 = 1 902,724 g (tableau 1 et figure 4).
Eau estimée = masse initiale − 133,4 × 154,75 / 58,6934, hors impuretés.
60 % de cette eau donnent 930,602 g, soit 48,909 % de la masse alimentée.
Cette fraction est imposée à E-102 et au séparateur empirique V-101. Ne pas
appliquer 60 % à la masse totale. Le partage est imposé indépendamment du flash.
La fraction solide de chaque pulpe est fixée à 15 % (équation 6).
La solution saturée ajoutée vaut donc 85/15 fois la masse sèche entrante.
Hypothèse de calcul : 5 % d’humidité libre dans chaque gâteau. Eau de lavage
= 10 % du gâteau humide. Chaque filtre récupère une masse humide égale à la
masse sèche publiée divisée par 0,95. Chaque sécheur retire l’humidité libre.
Les six eaux de cristallisation restent incluses dans la masse sèche.

## Vérification et limites
Ouverture par Automation3 et CalculateFlowsheet4 sous DWSIM 9.0.4.
Les 58 objets sont calculés sans erreur du solveur. Le module facultatif
ThermoC n’a pas été chargé au démarrage. Il n’est pas utilisé ici.
Voir controle.txt et flux.csv. La fermeture massique est vérifiée par opération.
Les 208,4, 179,9 et 148,3 g sont des cibles de calibration de la figure 4.
La cuve ne prédit ni nucléation, ni croissance, ni solubilité du sel.
Les blocs CS représentent des partages massiques. Leurs phases et puissances
ne valident pas le bilan thermique du procédé réel. Ni et Mg ne sont pas des
composants DWSIM de ce modèle. La qualité batterie exige une analyse des
impuretés et une spécification de référence. Elle reste à démontrer.


## Essai auxiliaire sur eau pure

Le script facultatif generate_water_benchmark.py vérifie uniquement le chauffage de 1 kg/s d’eau de 25 à 50 °C. Il nécessite pythonnet, pywin32 et le chemin d’installation de DWSIM en argument. Compatibilité non vérifiée. Ne pas utiliser ses sorties pour le bilan salin.
