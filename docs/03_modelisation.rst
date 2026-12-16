Modélisation mathématique et thermodynamique
==========================================================================================

Bilan multicomposant de la V2
--------------------------------------------------------------------------------

La solution F01 contient 1 902,724 g/h. Les teneurs élémentaires en g/kg sont celles du tableau 1 de [CA23]_ pour la solution réelle. On utilise 70,11 de Ni, 0,87 de Mg, 0,55 de Zn, 0,21 de Cu, 0,02 de Ca, 0,01 de K et 0,007 de Na. Chaque élément est converti en sulfate équivalent par le rapport des masses molaires en tenant compte de deux atomes de K ou Na par formule. L’eau complète le bilan.

IX100 retient dans A01 99,9 % du nickel et de l’eau, et 0,5 % de chaque sel impur. Il s’agit d’une hypothèse de séparation. Pour une fraction de retour :math:`r`, le modèle impose

.. math::

   R_{02}=r L_{01},\qquad P_{01}=(1-r)L_{01},\qquad
   V=0{,}60\,(m_{eau,F02}+m_{eau,R02}).

À 50 °C, CR101 fixe la fraction massique de Ni dans la liqueur à :math:`x=0{,}13413`. Soient :math:`m` la masse horaire du concentré, :math:`N` celle de Ni, :math:`y=58{,}6934/262{,}84168` le titre du cristal idéal et :math:`q_i` les grammes de sulfate impur entraîné par gramme d’hydrate. Le bilan de Ni détermine le débit :math:`C` d’hydrate hors impuretés.

.. math::

   N=yC+x\left[m-C(1+\sum_i q_i)\right],\qquad
   C=\frac{N-xm}{y-x(1+\sum_i q_i)}.

Le script utilise :math:`q_i=K_i m_i/N` avec :math:`m_i` le débit du sulfate impur dans M01. Dans l’ordre Mg, Zn, Cu, Ca, K, Na, les coefficients valent environ 0,11282, 0,15013, 0,04080, 0,27265, 0,70110 et 0,01113. Ils extrapolent les teneurs après lavage avec une rétention supposée de 90 % au premier filtre. Les deux repulpages reprennent les rapports de masses 179,9/208,4 et 148,3/179,9. Les partages sont fixés par scénario. Les valeurs de sodium sous la résolution des tableaux sont modélisées par des traces hypothétiques.

**Eau liée.** HY101 associe une mole de NiSO₄ à six moles d’eau déjà présentes dans C13. La masse molaire de l’hydrate vaut 262,84168 g/mol. Cette opération change la représentation des composants sans ajouter de matière ni calculer une chaleur de réaction.

Modèle historique du lot
--------------------------------------------------------------------------------

Base du bilan matière
--------------------------------------------------------------------------------

Le modèle représente un lot sans accumulation finale dans les appareils. La masse d’alimentation F est obtenue avec la masse de nickel de la figure 4 et le titre mesuré du tableau 1 [CA23]_. Les grandeurs F, W, V et L sont en grammes.

.. math::

   F = m_{Ni}/w_{Ni} = 133{,}4 / 0{,}07011 = 1902{,}72

La masse de sel anhydre équivalent est estimée par stœchiométrie. Les impuretés et leurs contre-ions sont négligés dans cette estimation de l’eau initiale W. Les masses molaires employées sont 154,75 g/mol pour NiSO₄ et 58,6934 g/mol pour Ni.

.. math::

   W = F - m_{Ni} M_{NiSO_4}/M_{Ni}, \qquad V = 0{,}60 W, \qquad L = F - V

Ainsi, 60 % de l’eau représentent **48,91 % de la masse alimentée**. Appliquer 60 % à F surestimerait l’évaporation d’environ 211 g.

Thermodynamique et cristallisation
--------------------------------------------------------------------------------

Pour une phase solide donnée, la solubilité est la concentration à l’équilibre avec ce solide à température et composition fixées. Sur une même base de concentration, un indicateur apparent de sursaturation est le rapport suivant.

.. math::

   S_c = C/C_{eq}(T), \qquad \sigma = S_c - 1

Une valeur positive de σ indique une force motrice pour la cristallisation. Elle ne suffit pas à prédire le temps d’induction. Dans le diagramme binaire cité par [CA23]_, la transition entre heptahydrate et hexahydrate se situe vers 31,5 °C. À 50 °C, le produit visé est l’hexahydrate. La composition réelle et l’histoire thermique peuvent modifier la phase obtenue.

Pour la dissolution de NiSO₄·6H₂O en Ni²⁺, SO₄²⁻ et six molécules d’eau, le quotient d’activité et le critère d’équilibre s’écrivent, pour un solide pur d’activité unité,

.. math::

   Q = a_{Ni^{2+}} a_{SO_4^{2-}} a_w^6, \qquad Q = K(T).

Les activités ioniques dépendent de la molalité et du coefficient d’activité. Un modèle de Pitzer ou électrolyte-NRTL demanderait des paramètres validés pour le couple NiSO₄–eau et les impuretés. La pression d’équilibre de l’eau est approximativement son activité multipliée par sa pression de saturation pure. La consigne de vide du montage ne fournit donc pas une courbe de solubilité.

Le tableau 2 de [CA23]_ donne 137,84 g Ni/kg de solution à l’étape de 60 % d’évaporation. Une mesure de procédé isolée ne détermine pas la fonction C_eq(T). La cinétique de nucléation et de croissance exigerait aussi des données de taille, de temps et de sursaturation. Le calcul utilise les masses observées à chaque étape et ne prédit pas la granulométrie.

Repulpage et filtration
--------------------------------------------------------------------------------

Pour une masse sèche entrante D, la solution saturée ajoutée A est fixée par la fraction solide x. Pour une masse sèche sortante B, une humidité libre h du gâteau et un taux de rinçage r, on obtient

.. math::

   A = D(1-x)/x, \qquad G = B/(1-h), \qquad R = rG.

Le filtrat vaut la suspension entrante augmentée de R et diminuée de G. L’humidité évacuée vaut G − B. On utilise x = 0,15 et r = 0,10 [CA23]_. **h = 0,05 est une hypothèse pédagogique.** L’eau de constitution reste dans B.

Bilan énergétique simplifié
--------------------------------------------------------------------------------

En convertissant F et V en kg, on estime les besoins de préchauffage et de vaporisation en kJ par lot.

.. math::

   Q_{ext} = F c_p (T_f-T_i) + (1-\eta) V \lambda

Les valeurs retenues pour le calcul exploratoire sont 3,8 kJ/(kg·K) pour la capacité thermique de la solution et 2 382 kJ/kg pour la chaleur latente approchée de l’eau à 50 °C. Ces deux valeurs sont des hypothèses de calcul. Le paramètre η représente la fraction de chaleur latente effectivement valorisée. Les pertes, la chaleur de cristallisation, le séchage, l’agitation, le vide et le travail de compression sont exclus. Le résultat porte sur la concentration seule.

Contrôle indépendant du bilan de cristallisation
------------------------------------------------

Peut-on retrouver les 208,4 g de cristaux de la figure 4 sans imposer cette masse au calcul ? Considérons le mélange avant lavage comme la somme d’un liquide de titre massique en nickel x et de cristaux purs de titre y. En l’absence de perte de Ni et de prélèvement, la masse totale restante M vaut 972,122 g. La conservation du nickel donne la masse cristallisée B.

.. math::

   133{,}4 = x(M-B)+yB, \qquad B = (133{,}4-xM)/(y-x)

La fraction y vaut 58,6934 / (154,75 + 6 × 18,01528) = 0,22330. Avec le titre du liquide après maturation de 134,13 g Ni/kg (tableau 2 de [CA23]_), le calcul donne **33,75 g avant lavage**. Le titre à 60 % d’évaporation, 137,84 g/kg, dépasse même le titre maximal du mélange sans cristaux de 137,23 g/kg environ. Le programme rejette ce cas au lieu d’afficher une masse négative.

Pour obtenir directement 208,4 g de solide contenant 46,5 g de Ni sur la même base et sans rinçage, il faudrait un liquide à 113,78 g Ni/kg. Cette valeur est une condition de fermeture et non une solubilité mesurée. La figure 4 porte sur le solide sec après lavage. Les prélèvements, les masses exactes d’eau et de liquide retenu ainsi que les bases analytiques doivent être réconciliés avant de comparer les deux étapes. La masse de 208,4 g reste une cible de calibration.

Le modèle ne dispose pas d’une série de solubilités mesurées à plusieurs températures. Les titres à différents taux d’évaporation et à température constante ne peuvent pas servir à tracer une courbe de solubilité en fonction de la température.
