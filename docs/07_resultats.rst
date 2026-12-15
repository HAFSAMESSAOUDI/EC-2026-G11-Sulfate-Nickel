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
