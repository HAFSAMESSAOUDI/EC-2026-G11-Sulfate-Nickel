Étapes de production et PFD
==========================================================================================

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
