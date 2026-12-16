Présentation et contexte industriel
==========================================================================================

L’étude distingue trois questions. Quelle masse de cristaux obtient-on en PR01 ? Quelle fraction du nickel entrant récupère-t-on ? Quelles impuretés subsistent dans le produit ? Les scénarios R00 et R25 répondent à ces questions sous des hypothèses explicites. Le lot publié permet d’en discuter les limites.

Contexte général
--------------------------------------------------------------------------------

La production de sulfate de nickel hexahydraté de qualité batterie associe concentration, cristallisation et contrôle de la pureté. Le sel NiSO₄·6H₂O fournit du nickel pour la préparation de précurseurs de cathodes riches en nickel. Le procédé doit écarter les impuretés apportées par la matière première tout en limitant les pertes de nickel dans les eaux mères.

Les voies industrielles dépendent du minerai et de sa préparation. La figure 1 de [DIRECT]_ compare deux filières métallurgiques. [AGRO]_ décrit une autre alimentation, issue de plantes hyperaccumulatrices. Nous limitons le bilan à la partie commune qui commence avec une solution de sulfate de nickel déjà préparée. Le traitement du minerai, l’extraction par solvant et la fabrication des cathodes restent hors périmètre.

Matières premières et produits
--------------------------------------

* **Solution de sulfate de nickel**. Elle fournit les ions nickel et sulfate. Le magnésium, le zinc et le cuivre présents dans la solution doivent être suivis pendant la purification.
* **Eau déminéralisée**. Elle sert au lavage des gâteaux de filtration afin de déplacer le liquide retenu entre les cristaux.
* **Solution saturée de NiSO₄**. Elle remet les cristaux en suspension lors des deux repulpages et apporte une quantité supplémentaire de nickel.
* **Sulfate de nickel hexahydraté**. Le solide recherché contient six molécules d’eau de cristallisation par unité de formule.
* **Eaux mères et filtrats**. Ils contiennent du nickel dissous et une partie des impuretés. Leur valorisation conditionne le rendement global.

La formation du cristal à partir des ions en solution peut se représenter par l’équilibre suivant.

.. raw:: html

   <div class="math" lang="fr">Ni²⁺(aq) + SO₄²⁻(aq) + 6 H₂O(l) ⇌ NiSO₄·6H₂O(s)</div>

Enjeux industriels
-------------------

L’évaporation concentre à la fois le nickel et les impuretés dissoutes. Après filtration, une fraction du liquide reste piégée entre les cristaux. Le lavage déplace ce liquide, tandis que le repulpage prolonge le contact avec une solution pauvre en magnésium. Le choix du nombre d’étapes dépend du gain de pureté et de la quantité de nickel qui repart dans les filtrats.

Objectifs de l’étude
----------------------

Le groupe étudie trois questions. Quelle masse d’eau faut-il évaporer pour atteindre la concentration visée ? Quelle fraction du nickel reste dans les cristaux après les deux repulpages ? Quelle part du besoin thermique peut-on couvrir en valorisant la chaleur de condensation ?

Base de calcul et périmètre
--------------------------------------------------------------------------------

Le cas de référence est une **solution synthétique de laboratoire** de 1,5 L, représentative d’une solution industrielle [CA23]_. Le terme « lot » désigne cette base de calcul. Les masses reconstituées ne proviennent pas d’une campagne de mesures du groupe.

.. list-table:: Composition mesurée dans la solution initiale, tableau 1 de [CA23]_
   :header-rows: 1

   * - Élément
     - Ni
     - Mg
     - Zn
     - Cu
     - Ca
     - K
     - Na
   * - g/kg de solution
     - 70,11
     - 0,87
     - 0,55
     - 0,21
     - 0,02
     - 0,01
     - 0,007

Le bilan débute avec 133,4 g de nickel dans 1 902,72 g de solution. Il inclut le condensat, les trois lavages, les deux repulpages et les sorties solides et liquides. Le contrôle numérique des 30 courants exige un résidu de bilan inférieur à 10⁻⁶ g par lot.

Origine et statut des données
-------------------------------

Les masses de cristaux et les teneurs initiales proviennent de [CA23]_. L’humidité libre du gâteau est fixée à 5 % pour les calculs. Les valeurs thermiques retenues sont détaillées au :doc:`03_modelisation`. Les résultats de DWSIM et de Python sont des calculs sur cette base commune.

Qu’entend-on par qualité batterie ?
--------------------------------------------------------------------------------

La formule chimique renseigne sur le degré d’hydratation. Elle ne fixe pas les teneurs admissibles en Mg, Cu ou Zn. Pour chaque élément, il faut comparer une analyse du produit sec à la limite du cahier des charges de l’acheteur, avec la même base massique. Aucune limite contractuelle ni analyse du produit du groupe n’est disponible. Le verdict de conformité reste donc indéterminé.
