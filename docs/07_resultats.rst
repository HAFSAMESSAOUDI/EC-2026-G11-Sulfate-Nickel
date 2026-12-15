Résultats et comparaison DWSIM/Python
==========================================================================================

Fermeture du lot
--------------------------------------------------------------------------------

La masse initiale de solution atteint 1 902,724 g. Les solutions de repulpage ajoutent 2 200,367 g et les trois lavages 56,484 g. La masse totale introduite atteint **4 159,575 g**. La sortie comprend 930,602 g de condensat, 3 052,431 g de solutions séparées, 28,242 g d’humidité libre et 148,300 g de cristaux. Les arrondis peuvent modifier le dernier chiffre.

.. figure:: _static/choi.png
   :alt: Bilan du nickel de la figure 4 de Choi et Azimi
   :width: 100%

   Figure 4 de [CA23]_, page 28508, recadrée sous licence CC BY 3.0. Les masses de nickel sont distinctes des masses de cristaux.

Bilan élémentaire du nickel
--------------------------------------------------------------------------------

.. list-table:: Nickel en grammes par lot, d’après la figure 4
   :header-rows: 1

   * - Étape
     - Ni entrant
     - Ni dans les solides
     - Ni en solution
     - Résidu
   * - Cristallisation
     - 133,4
     - 46,5
     - 86,9
     - 0,0
   * - Repulpage 1
     - 46,5 + 150,1
     - 40,2
     - 156,4
     - 0,0
   * - Repulpage 2
     - 40,2 + 118,5
     - 33,1
     - 125,5
     - 0,1

La première séparation récupère 46,5/133,4 = **34,9 %** du Ni initial dans les cristaux. Entre les solides bruts et finaux, le rapport vaut 33,1/46,5 = **71,2 %**. Le rapport entre nickel final et apports totaux vaut 33,1/402,0 = **8,23 %** sur le circuit ouvert. Ces indicateurs répondent à trois questions différentes. Les repulpages apportent eux-mêmes du nickel. Le rapport de 71,2 % ne permet pas de tracer l’origine des ions du produit final.

Le résidu publié de 0,1 g est compatible avec la précision d’affichage. Il est conservé dans le tableau. Les masses de cristaux diminuent de 60,1 g pendant la purification. Ce recul ne mesure pas la seule élimination des impuretés.

Énergie de concentration
--------------------------------------------------------------------------------

.. list-table:: Comparaison sur une heure conventionnelle, en kJ par lot
   :header-rows: 1

   * - Poste
     - Python
     - DWSIM
   * - Préchauffage
     - 180,76
     - 252,86
   * - Évaporation
     - 2 216,70
     - 2 366,06
   * - Somme des deux postes
     - 2 397,45
     - 2 618,92

Les puissances Q-PH et Q-EV du journal ont été multipliées par 3 600 s. La somme amont DWSIM dépasse l’estimation Python de **9,24 %** en prenant Python comme référence. Les propriétés du substitut, le traitement de la détente et les hypothèses de capacité thermique diffèrent. L’écart n’est pas une mesure d’erreur vis-à-vis d’un essai calorimétrique. Les deux évaluations excluent le bilan réel des opérations aval.

Comparaison des 30 courants
--------------------------------------------------------------------------------

.. csv-table:: Masses du lot nominal
   :file: ../Resultats/comparaison.csv
   :header-rows: 1

L’écart maximal, voisin de 5 × 10⁻¹² g, relève de l’arrondi numérique. Les masses sèches sont imposées aux deux modèles. La concordance ne teste donc ni la solubilité, ni les coefficients de partage du magnésium.

Contrôle des impuretés sur solide sec
---------------------------------------

Les analyses ICP-OES proviennent des tableaux 5 et 7 de [CA23]_. Les trois colonnes expérimentales retenues correspondent au solide initial puis aux solides lavés après chaque repulpage. Les valeurs publiées en g/kg sont multipliées par 1 000 pour obtenir des mg/kg de solide sec.

.. figure:: _static/impuretes.svg
   :width: 100%
   :alt: Évolution du magnésium, du cuivre et du zinc après chaque repulpage

   Le premier cycle concentre l’essentiel de la baisse du magnésium et du zinc.

.. csv-table:: Teneurs élémentaires en mg/kg de solide sec
   :file: ../Resultats/teneurs.csv
   :header-rows: 1

La somme des six éléments suivis passe de 2 590 à 470 mg/kg. Le sodium affiché à zéro correspond à la précision publiée. La somme ne représente ni tous les contaminants ni la masse de leurs sels. **Il serait incorrect d’en déduire une pureté de 99,953 %.** Il faut aussi noter la remontée du calcium de 60 à 80 mg/kg au second cycle.

.. csv-table:: Nickel de la figure 4 et inventaires estimés sur les solides
   :file: ../Resultats/inventaires.csv
   :header-rows: 1

La masse d’une impureté en mg s’obtient en multipliant sa teneur en g/kg par la masse sèche en g. Les deux dernières colonnes comparent chaque étape à la précédente. Ces inventaires combinent les teneurs des tableaux avec les masses de la figure 4. Ce sont des estimations sur les solides, sans fermeture indépendante des flux liquides.

Le Mg passe de 1 260 à 190 mg/kg, soit **84,92 % de baisse du titre**. Son inventaire estimé passe de 262,58 à 28,18 mg, soit environ 89,27 % de baisse. La différence provient de la diminution de la masse de cristaux. Les chiffres du résumé de [CA23]_ ne sont pas utilisés comme facteurs multiplicatifs.

**Contrôle de cohérence du nickel.** Le tableau 7 donne 236,60 g Ni/kg après le dernier lavage. La figure 4 donne 33,1 g pour 148,3 g, soit 223,20 g/kg, proche des 223,30 g/kg calculés pour l’hexahydrate pur. L’écart avec l’analyse ICP-OES mérite une vérification de la base de séchage et du degré d’hydratation. Le bilan du Ni conserve les valeurs de la figure 4.

Pour juger la conformité, comparer séparément les 190 mg/kg de Mg, 40 mg/kg de Cu et 150 mg/kg de Zn aux limites du client, avec les incertitudes et les limites de quantification. En l’absence de spécification et d’analyses propres au lot, le verdict reste indéterminé.
