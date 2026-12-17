Interface graphique et utilisation
==========================================================================================

Simulateur Streamlit et mode C
--------------------------------------------------------------------------------

Depuis la racine sous Windows, lancer **LANCER_APPLICATION.bat** avec Python 3.12. Le premier démarrage peut demander une connexion pour installer les dépendances. Streamlit permet de modifier les paramètres et de consulter les bilans et courbes dans le navigateur local.

Le **mode C** ouvre R25. Choisir R00 pour désactiver le retour ou **Essai personnalisé** pour ajuster les réglages. Le PFD permet de sélectionner une opération et ses courants. La page Purification distingue les concentrations en ppm et la part de chaque élément dirigée vers PR01 et RJ01. Exporter le classeur pour conserver les résultats.

La page DWSIM / Python lit les exports sauvegardés des deux références et les compare au bilan recalculé. Elle ne lance pas DWSIM. Les modes A et B conservent les études expérimentale et prédictive antérieures.

Bilan thermique historique
--------------------------------------------------------------------------------

L’interface Tkinter partage la fonction `energie()` avec le calcul par lots. Nous avons retenu Tkinter pour exécuter l’outil hors ligne, sans serveur ni dépendance scientifique supplémentaire. Depuis la racine du projet, lancer sous Windows avec Python équipé de Tcl/Tk.

.. code-block:: powershell

   python GUI/app_thermique.py

Exemple de calcul
--------------------------------------------------------------------------------

Saisir **60** pour la fraction d’eau évaporée et **20** pour la fraction de chaleur latente récupérée, puis cliquer sur **Calculer**. Le point et la virgule sont acceptés comme séparateurs décimaux. La masse évaporée reste à 930,6 g. L’apport thermique externe passe de 2 397,5 à 1 954,1 kJ par lot, soit une économie théorique de 443,3 kJ.

.. figure:: _static/gui.png
   :alt: Fenêtre de calcul avec 60 pour cent d’évaporation et 20 pour cent de récupération
   :width: 340px

   Cas de récupération partielle. Les puissances auxiliaires restent exclues.

Contrôle des entrées
--------------------------------------------------------------------------------

Une évaporation de 90 % sort de l’intervalle étudié. Le message remplace les anciennes valeurs afin d’éviter leur réutilisation. Revenir à une évaporation comprise entre 50 et 65 % et à une récupération comprise entre 0 et 30 %.

.. figure:: _static/erreur.png
   :alt: Message signalant une évaporation hors plage
   :width: 340px

   Essai de rejet d’une entrée invalide.

La documentation HTML peut être hébergée sur GitHub Pages. La fenêtre de calcul fonctionne localement. Elle ne délivre aucun certificat de pureté.
