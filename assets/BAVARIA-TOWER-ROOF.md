# Niveau 12 — sommet crénelé de la tour

Le niveau se termine désormais sur un toit de château ouvert sur les Alpes.
La grande ouverture encadrée a été retirée. Il n'y a ni porte ni animation
d'entrée : tout atterrissage sur le toit déclenche la victoire.

## Ressource et rendu

`assets/bavaria-tower-roof-v1.png` a été créée avec l'outil imagegen intégré,
en prenant la pierre du mur intérieur comme référence. Elle comporte un
parapet à créneaux, deux petits piliers d'angle, un dallage et une façade de
calcaire à reliefs sobres. Le fond est transparent ; le panorama sans château
reste visible au-dessus. Les ressources antérieures sont conservées.

`bavaria_tower_roof.py` prépare et précharge une seule image. L'arase avant
de la source, à y=620, est alignée sur la ligne de marche. Le mur intérieur
et ses montants latéraux s'arrêtent sous le couronnement : leur découpe suit
la hauteur du monde à vitesse 1, tandis que le paysage conserve sa parallaxe.
Le dessin du toit est pris en compte avant que sa ligne de marche entre à
l'écran, pour éviter une apparition brusque des créneaux.

## Accès et victoire

Le toit est la dernière plateforme, de x=64 à x=880, à y=261, de type
`bavarian_roof`. Le côté droit laisse le passage au dernier saut depuis la
passerelle à x=940, y=400. Les plateformes restent solides par dessous : on
entre donc par le bord plutôt qu'en traversant le toit. La condition de fin
demande que le héros soit posé à la hauteur du toit et sur sa largeur ; elle
n'impose plus de rejoindre son centre. Le calcul des points et la transition
12 → 13 restent ceux de la victoire existante.

L'audit de parcours vise un point proche du bord d'accès pour le toit bavarois,
au lieu de viser directement son centre depuis le dessous. Le tracé des
95 plateformes précédentes, les ennemis, les lames et les checkpoints restent
identiques. La vérification du toit new-yorkais conserve son comportement.

## Finition du mur contre le ciel

Le mur de fond ne se termine plus par une découpe horizontale nue à droite
du toit. Un parapet crénelé et une corniche de pierre couvrent son extrémité
sur la largeur de la scène, en arrière du toit jouable. Ils réutilisent les
créneaux et la pierre de la même ressource : module de 176 × 135 pixels à
(364,407), arase à (20,620) et parement à (20,660). Les modules sont assemblés
dans une image transparente de 1920 × 160 pixels au chargement. Le bas du
parement se fond sur 24 pixels dans le mur existant, sous la corniche.

La ligne de raccord reste à y=293 dans le monde et défile à vitesse 1,
comme le toit et l'extrémité des montants latéraux. Les créneaux dessinent
une silhouette de pierre contre le ciel et masquent les fenêtres ou moulures
qui étaient coupées par la limite du mur. Cette finition est décorative et
ne modifie aucune collision : le passage d'accès par la droite reste libre.
L'image est incluse dans `BavariaArt.images` et aucun assemblage n'a lieu en jeu.

Vérification de cette finition : 31 tests ciblés réussis, dont le dernier saut
et les atterrissages gagnants. Les six cadrages GPU totalisent 360 images sans
nouveau transfert de texture. Journaux : `output/bavaria-crown-regression.log`
et `output/bavaria-crown-preview.log`.

## Vérifications

35 tests ciblés réussis : Bavière, bords et fenêtres des deux tours. Les tests
incluent les atterrissages gagnants à x=200, 640 et 800, le dernier saut avec
la physique réelle et l'audit complet des 96 étapes sans planage ni contact
avec les lames. Six cadrages GPU totalisent 360 images sans nouveau transfert
de texture. Journaux : `output/bavaria-roof-regression.log` et
`output/bavaria-roof-preview.log`. Les vues contrôlées ne constituent pas une
traversée de combat.

## Prompt de production

Use case: stylized-concept. Asset type: NEW production game sprite for a CASTLE TOWER ROOFTOP landing. Landscape1536x1024 genuine transparent background. Supporting style reference: supplied JumpingJack Bavarian tower interior, grey-beige limestone, restrained carved oak leaves, warm afternoon highlights. One wide complete castle tower crown, fully visible with margin. Orthographic SIDE-SCROLLING GAME VIEW, shallow view of rooftop paving above a FRONT CUTAWAY STONE FACADE. Across the BACK of roof a LOW CRENELLATED STONE PARAPET with six or seven broad merlons, clear spaces between crenels. Small squat stone corner posts at left/right edges, no tall turrets or roofs. In the middle an open unobstructed rooftop walking area, clear blue-sky-negative-space above it. NO DOOR, gateway, archway, window, doorway, entrance, ladder, characters, sky backdrop or scenery. No flags. FRONT WALKING EDGE: a single crisp pale continuous straight horizontal stone coping extending all the way across width, at approximately y620 of image1024. This top edge is where the hero's FEET will land. Under that edge, solid connected grey limestone tower wall face about250px deep with broad varied ashlar blocks and a few small shallow oak-leaf or Bavarian rosette stone reliefs, integrated load-bearing stone, no pillars or holes below. Top/back parapet about200px above walking edge, leaving open rooftop between. Mild perspective depth only for the shallow rooftop paving, no dramatic top-down perspective. Large calm readable stone shapes, subtle aged joints, no moss or outdoor clutter. Realistic hand-painted 2D game production art. Every masonry structure rests on the connected roof slab and front face. Entire sprite inside canvas, transparent space above and below. Keep front coping absolutely level and perfectly readable across entire span. No text or HUD. Color/texture harmonize with the reference, but only the roof landing asset, no interior.
