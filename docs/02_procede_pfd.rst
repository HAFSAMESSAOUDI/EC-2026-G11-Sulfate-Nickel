Étapes de production et PFD
==========================================================================================

Circuit actuel R00 et R25
--------------------------------------------------------------------------------

.. figure:: _static/v2.svg
   :width: 100%
   :alt: Chemin du nickel et collecte des effluents de la V2

   PR01 est le produit. H03 évacue l’eau libre du dernier séchage.

1. **F01 → IX100 → A01.** Le séparateur dirige la majeure partie des sels indésirables vers J01. La solution épurée rejoint le préchauffeur E101.
2. **EV101 et E103.** Le retour R02 rejoint la charge chauffée. EV101 isole 60 % de l’eau disponible. E103 vaporise cette eau à 12 300 Pa, puis E102 la condense à 25 °C en D01. Le concentré M01 rejoint CR101.
3. **CR101 → SP101.** La liqueur L01 est partagée entre P01 et R01. RC101 ferme la boucle vers R02. La fraction renvoyée vaut 0 ou 25 % de L01.
4. **C01 → C13.** Les cristaux sont lavés, filtrés et séchés. Deux repulpages avec Sa2 et Sa3 suivent, chacun avec lavage, filtration et séchage. Les eaux de lavage W11 à W13 sont des entrées externes.
5. **HY101 → PR01.** Le bloc regroupe le sel et son eau liée sous un seul nom de composé. MX201 réunit J01, P01, L11, L12 et L13 dans RJ01. Cette liqueur contient encore du nickel. D01 et les trois eaux libres H01 à H03 restent séparés.

Schéma historique du lot de référence
--------------------------------------------------------------------------------

.. figure:: _static/pfd.svg
   :alt: Schéma des opérations, du préchauffage aux deux repulpages
   :width: 100%

   PFD du cas nominal. Les blocs F/D réunissent le lavage, la filtration et le séchage. :download:`Source SVG modifiable <_static/pfd.svg>`.

De la solution à la suspension
--------------------------------------------------------------------------------

**E-101 et E-102.** La solution entre à 25 °C dans le modèle. Le préchauffage la porte à 50 °C. À 123 mbar absolus, l’expérience vise l’évaporation de 60 % de l’eau initiale [CA23]_. La concentration augmente et les premiers cristaux apparaissent pendant cette étape.

**V-101 et E-103.** La vapeur est dirigée vers le condenseur. Sur la base retenue, 930,60 g de condensat et 972,12 g de concentré quittent cette section. Le débit de vapeur et celui du condensat décrivent la même eau à deux endroits. Ils ne doivent pas être additionnés au bilan global.

**P-101 et CR-101.** L’expérience se poursuit après levée du vide, sous agitation à 50 °C pendant une nuit. Le schéma sépare la remise en pression et la maturation pour suivre leurs effets. Dans le montage de laboratoire, l’évaporation et la maturation se déroulent dans le même réacteur.

Séparation et purification
--------------------------------------------------------------------------------

Le filtre sous vide retient les cristaux et laisse passer les eaux mères. L’eau déminéralisée déplace une partie de la solution retenue dans le gâteau. Dans le modèle, elle est ajoutée avant le séparateur pour comptabiliser sa masse. Le séchage retire l’humidité libre. Le premier solide sec pèse 208,4 g.

Le repulpage remet les cristaux en suspension dans une solution saturée de NiSO₄ pauvre en Mg. Il favorise les échanges avec le liquide et limite la dissolution globale. La fraction de solides initiale vaut 15 %. Les deux cycles avec filtration, lavage et séchage donnent 179,9 puis 148,3 g. Les filtrats et les eaux mères sortent du périmètre. Leur recyclage introduirait aussi des impuretés.

Tableau des courants
--------------------------------------------------------------------------------

Les masses sont exprimées en g par lot. La pression est absolue. La dernière colonne indique la nature physique attendue dans le procédé. Le fichier DWSIM utilise **100 % Water** comme substitut pour tous les courants. Les températures calculées après P-101 sont discutées au :doc:`04_dwsim`.

.. csv-table:: Cas nominal issu du calcul DWSIM
   :file: ../Resultats/courants.csv
   :header-rows: 1

La composition de S01 est donnée au :doc:`01_contexte`. Les courants de lavage sont assimilés à de l’eau pure. S15 et S23 apportent respectivement 150,1 et 118,5 g de Ni selon la figure 4. Les titres reconstitués sont de 127,1 et 116,2 g Ni/kg. Cet écart entre deux solutions décrites comme saturées signale une limite de la reconstruction à 15 % de solides. Les compositions détaillées des filtrats ne sont pas mesurées ici.
