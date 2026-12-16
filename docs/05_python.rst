Développement et simulation avec Python
==========================================================================================

Contrôle Python des simulations actuelles
--------------------------------------------------------------------------------

Le :download:`script de contrôle <../Resultats/V2/controle.py>` lit les exports des deux scénarios. Pour chaque composant, il additionne les entrées externes, décompose le produit en sel et eau liée et retranche les sorties. Il vérifie séparément les cinq arrivées de MX201. Il lève une erreur si un résidu dépasse 10⁻⁶ g/h. Ce calcul teste les bilans sur les sorties DWSIM. Il ne prédit pas indépendamment la cristallisation.

Calcul Python du lot historique
--------------------------------------------------------------------------------

Organisation du calcul
--------------------------------------------------------------------------------

Le script :download:`modele.py <../Python/modele.py>` utilise uniquement la bibliothèque standard. La fonction `bilan()` suit les courants de gauche à droite. Elle part de la masse de nickel et du titre de la solution, puis applique les trois séparations successives. Seuls les deux derniers cycles reçoivent un ajout de solution saturée.

Le calcul Python reconstruit les masses sans lire les résultats de DWSIM. La fonction `export()` ouvre le fichier de référence après reconstruction pour comparer les courants par nom. Les deux modèles partagent les mêmes cibles expérimentales. Leur accord contrôle l’implémentation des équations.

Calcul thermique
--------------------------------------------------------------------------------

.. literalinclude:: ../Python/modele.py
   :language: python
   :pyobject: energie
   :linenos:

Les bornes de 50 à 65 % et de 0 à 30 % délimitent l’exploration proposée. La fonction renvoie la masse de vapeur en g, la chaleur brute et l’apport externe en kJ. Elle ne recalcule aucune masse de cristaux lorsque le taux d’évaporation change.

Vérifications numériques
--------------------------------------------------------------------------------

Le script vérifie la positivité et la finitude des masses, la fermeture globale à 10⁻⁶ g et la correspondance des 30 noms de flux. Les équations sont explicites, sans itération ni tolérance de convergence d’un solveur non linéaire. Le calcul s’arrête si les données de référence ne correspondent plus au réseau.

.. literalinclude:: ../Python/modele.py
   :language: python
   :pyobject: bilan
   :linenos:

Depuis la racine du dossier extrait, exécuter la commande suivante.

.. code-block:: powershell

   python Python/modele.py

Le script renouvelle les tableaux de comparaison et de scénarios. Les températures et puissances du journal DWSIM restent des observations séparées.
