Analyse critique et optimisation
==========================================================================================

Choix entre R00 et R25
--------------------------------------------------------------------------------

Le retour de 25 % augmente la récupération globale du nickel, mais le débit de RJ01 passe de 1,39 à 2,65 kg/h. Dans R25, environ 375,32 g/h de Ni quittent le procédé dans les liqueurs. Avant tout rejet, étudier la récupération des solutions de repulpage et leur éventuelle réutilisation séparée.

Pour isoler l’effet du recyclage, comparer plusieurs taux à apports de nickel et de lavage constants. Mesurer ensuite les sélectivités de IX100 pour chaque ion. Suivre simultanément le débit de PR01, la récupération de Ni, les teneurs en Mg et Zn et la consommation thermique par kilogramme produit. Deux scénarios ne suffisent pas à fixer un optimum.

Sensibilités du lot historique
--------------------------------------------------------------------------------

Quel paramètre peut-on optimiser ?
--------------------------------------------------------------------------------

Le critère retenu est la chaleur externe nécessaire à la concentration d’un lot. Le taux d’évaporation e et la fraction de chaleur latente valorisée η sont les variables de décision. La masse initiale et les températures restent constantes. Le calcul parcourt sept scénarios discrets. Seuls les cas à **60 % d’évaporation** respectent la cible expérimentale de concentration.

.. csv-table:: Sensibilité du bilan thermique
   :file: ../Resultats/scenarios.csv
   :header-rows: 1

.. figure:: _static/energie.svg
   :alt: Diminution de la chaleur externe quand la part de chaleur réutilisée augmente
   :width: 100%

   À évaporation constante, le gain concerne uniquement la part latente.

Le minimum de la grille admissible est **1 732,45 kJ par lot** à 30 % de récupération. Ce résultat découle de la relation linéaire retenue. Il représente une borne de scénario, sans preuve de faisabilité industrielle. Avec 20 %, l’économie estimée est de 443,34 kJ, soit 18,5 % de la demande brute.

Faisabilité de la récupération
--------------------------------------------------------------------------------

La vapeur se condense près de 50 °C. Un échangeur passif ne peut pas fournir toute la chaleur à un liquide qui bout à la même température. Le préchauffage du lot suivant offre un premier usage, limité à environ 181 kJ par lot avant prise en compte du pincement thermique. Le scénario à 20 % dépasse déjà cette demande. Il faudrait identifier un autre besoin à plus basse température ou évaluer une recompression de vapeur avec sa consommation électrique.

Rendement et pureté
--------------------------------------------------------------------------------

Le premier repulpage conserve 86,5 % du nickel des solides et le second 82,3 %. Le résumé de [CA23]_ annonce 77 % et 26 % d’élimination du Mg. Les titres des solides lavés des tableaux 5 et 7 donnent des diminutions de 82,54 % et 13,64 %. Les deux séries ne sont pas interchangeables. Pour le second cycle, la baisse du titre de Mg de 30 mg/kg accompagne une diminution de 7,1 g de nickel dans les solides. La seconde étape doit donc être justifiée par la teneur résiduelle après la première. Une mesure de Mg sur solide sec après chaque filtration permettrait de décider si le second traitement est indispensable.

Une réduction de l’évaporation de 60 à 55 % économise environ 185 kJ. Elle réduit aussi la concentration. Sans loi de solubilité validée, le rendement associé reste inconnu. Les scénarios à évaporation variable ne reprennent donc pas les 148,3 g du cas nominal.

Incertitudes à lever
--------------------------------------------------------------------------------

Une variation de ±0,4 kJ/(kg·K) de la capacité thermique modifie le préchauffage de ±19 kJ par lot. Une variation d’un point du taux d’évaporation modifie la charge latente d’environ 36,9 kJ. Ces sensibilités isolées ne constituent pas un intervalle de confiance.

La mise à l’échelle doit aussi tenir compte du temps de séjour, du transfert thermique, de l’encrassement, de la granulométrie et de l’accumulation de Mg en cas de recyclage. Un essai pilote devrait mesurer simultanément le condensat, l’humidité des gâteaux, les teneurs de chaque filtrat et l’énergie consommée.
