Modélisation mathématique et thermodynamique
==========================================================================================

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
