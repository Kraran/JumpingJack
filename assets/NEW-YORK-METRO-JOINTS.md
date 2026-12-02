# Raccords du métro aérien — niveau 14

Chaque travée mesure 980 pixels et avance de 960 pixels : ses 20 derniers
pixels doivent recouvrir la suivante pour compenser les extrémités transparentes
de l'illustration. Ce recouvrement existait entre les travées d'un même panneau,
mais était coupé à la limite des panneaux de 2880 pixels.

La préparation dessine désormais aussi une travée à x=-960 dans chaque panneau.
Sa fin apparaît dans les 20 premiers pixels et raccorde exactement les poutres
et les petits renforts au panneau précédent. Les trois panneaux, y compris
le retour du cycle, ont ainsi le même raccord qu'à l'intérieur d'un panneau.
Le train, les piliers, les fondations et les rapports de défilement conservent
leurs positions. La ressource originale reste inchangée.

La correction est préparée au chargement, sans texture ni opération de dessin
supplémentaire pendant la partie. `tests/test_metro_joints.py` vérifie les
pixels du raccord, son opacité et le défilement aux trois transitions du cycle.
`tools/preview_metro_joints.py` capture les deux raccords visibles du niveau
sur le GPU, sans toucher aux réglages, scores ou sauvegardes du joueur.
