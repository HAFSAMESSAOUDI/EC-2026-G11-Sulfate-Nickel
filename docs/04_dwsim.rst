Simulation du procédé avec DWSIM
==========================================================================================

Ouvrir les deux simulations actuelles
--------------------------------------------------------------------------------

* :download:`R00 — sans retour <../DWSIM/G11_V2_R00.dwxml>`
* :download:`R25 — retour de 25 % <../DWSIM/G11_V2_R25.dwxml>`

Dans DWSIM Classic 9.0.4 sous Windows, choisir **File → Open**, puis **Zoom All** et **Solve**. Les scripts intégrés EV101, CR101 et HY101 exécutent les bilans. Les deux fichiers ont donné **68 objets calculés sur 68**. Les débits de lavage, les ajouts saturés et les séparations sont propres à chaque fichier. Changer uniquement SP101 ne reproduit pas l’autre scénario.

**Lire les sorties.** Dans **Compound Amounts → Mass Fractions**, vérifier F01, puis A01. À droite de HY101, PR01 contient la ligne **NiSO4.6H2O**. Dans R25, sa fraction massique vaut 0,99999137. RJ01 rassemble les sels rejetés avec de l’eau et du sulfate de nickel dissous. H03 est une sortie d’eau.

**Limite physique.** Le système comprend Water, sept sulfates équivalents et l’hydrate. Les huit pseudo-composés permettent de suivre les masses. Le paquet NRTL utilise une enthalpie idéale et des paramètres de substitution sans validation des interactions ioniques. La vapeur est traitée sur une branche d’eau séparée. La température de CR101 est imposée à 50 °C. La convergence ne démontre ni la solubilité, ni l’identité cristalline, ni les besoins réels de dimensionnement.

Archive V1 — modèle sur eau seule
--------------------------------------------------------------------------------

Configuration et résolution
--------------------------------------------------------------------------------

Le fichier :download:`G11_Procede_complet.dwxml <../DWSIM/G11_Procede_complet.dwxml>` s’ouvre directement dans DWSIM 9.0.4 sous Windows. Sélectionner **File → Open**, puis **Zoom All** et **Solve**. Les données d’entrée figurent dans :download:`entrees.csv <../DWSIM/entrees.csv>`.

Le flowsheet contient 17 opérations, 30 courants de matière et 11 courants d’énergie. Le lot est ramené conventionnellement à une heure. Un débit en kg/s multiplié par 3 600 000 donne la masse équivalente en g par lot. Cette convention ne représente pas la durée expérimentale de maturation ou de séchage.

.. list-table:: Spécifications du fichier natif
   :header-rows: 1

   * - Repère
     - Opération DWSIM
     - Spécification principale
   * - E-101 / E-102
     - Heater
     - 50 °C puis fraction vapeur équivalente de 0,48909
   * - V-101
     - Component Separator
     - 48,909 % de la masse vers le condenseur
   * - E-103 / P-101
     - Cooler / Pump
     - Condensat à 25 °C et reprise du concentré à 101 325 Pa
   * - CR-101
     - Tank
     - Volume de 2 L, passage de la masse
   * - Repulpages et lavages
     - Mixer
     - Ajouts de solution saturée et d’eau déminéralisée
   * - F-101 à F-103
     - Component Separator
     - Partage ajusté au gâteau humide de chaque étage
   * - D-101 à D-103
     - Component Separator
     - 95 % du gâteau vers le solide sec

Ce que vérifie le solveur
--------------------------------------------------------------------------------

L’appel Automation3.LoadFlowsheet suivi de CalculateFlowsheet4 sous DWSIM 9.0.4 a donné 58 objets calculés sur 58. Le réseau est ouvert, sans boucle de recyclage. La fermeture locale maximale des masses est inférieure à 10⁻⁶ g. Le journal :download:`solve.txt <../Resultats/solve.txt>` donne les pressions en Pa et les températures en K. L’extension facultative ThermoC, inutilisée ici, ne s’est pas chargée au démarrage.

.. warning::

   À la sortie de P-101, le calcul donne 373,13 K, soit 99,98 °C. Cette température se propage dans CR-101 et dépasse de près de 50 °C la cible expérimentale. Il faut donc exclure ces états simulés du dimensionnement thermique de la cristallisation.

Le paquet NRTL emploie uniquement Water. Il sert à transporter la masse totale dans le réseau. Il ne représente ni dissociation ionique, ni phase cristalline. V-101 répartit la masse par spécification, sans imposer un état de vapeur pure sur la branche haute. Q-CD ressort nul malgré le rôle de condensation visé. Ces limites expliquent pourquoi les puissances du réseau aval ne constituent pas un bilan énergétique réel.
