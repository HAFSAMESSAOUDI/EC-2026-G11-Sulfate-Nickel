Production de sulfate de nickel hexahydraté
============================================

AMMAR Olaya et ABAACH Maroua — FST Settat

Méthodologie
------------

Le modèle conserve le sulfate de nickel anhydre et l'eau. La fraction massique
anhydre dans le cristal vaut A = 154,75/262,84. Pour un débit de sel N, d'eau W,
une évaporation V et une fraction massique apparente de sel s dans les eaux mères,
la masse cristallisée est estimée par :

.. math:: C=\max(0,(N-s(N+W-V))/(A-s))

Le calcul est limité à la quantité de sel et d'eau disponible. Le recyclage est
résolu par itération des bilans. Les impuretés sont traitées par coefficients
apparents. Le modèle est limité à 50 °C et ne constitue pas un calcul d'équilibre
électrolytique. Les hypothèses et références sont détaillées dans README.md.

Validation
----------

Les tests vérifient la fermeture du bilan, la récupération et l'effet du repulping.
Ils ne prouvent pas l'exactitude expérimentale. La comparaison DWSIM reste à faire.

Références
----------

* https://doi.org/10.1039/D3RA04280D
* https://doi.org/10.1007/s40831-024-00864-9
* https://doi.org/10.1039/D6RA06711E
