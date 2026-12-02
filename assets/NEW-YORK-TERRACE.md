# Toit-terrasse — arrivée du niveau 16

Ressource : `D:/JumpingJack/assets/new-york-terrace-v1.png`, PNG RGBA 1536 × 1024,
créée avec l'outil imagegen intégré. Original conservé dans le répertoire des
images générées de Codex. Le décor est préparé au chargement par
`tower_terrace.py` et enregistré dans les ressources GPU préchargées.

La dernière plateforme devient une terrasse de x=64 à x=880, à la hauteur
inchangée y=261. Son bord droit laisse le puits ouvert pour le dernier saut
depuis la passerelle à y=400. L'arrivée reste validée au centre historique
x=640. Les 95 autres paliers, checkpoints, ennemis et règles de victoire ne
changent pas.

Le rebord avant du dallage est aligné avec la surface de collision. Le local,
le parapet, les jardinières et la ventilation sont en retrait, derrière le
personnage. La corniche et la charpente visible portent toute la dalle. Ce
décor suit la caméra à la vitesse du jeu ; Manhattan conserve sa parallaxe.
La marge de dessin tient compte de la hauteur du décor pour éviter son
apparition tardive lors de l'approche. Aucun recadrage, redimensionnement ou
chargement de texture n'est effectué pendant le jeu.

## Finition contre le ciel

Le haut du mur du puits est désormais terminé par un parapet bas Art déco,
un garde-corps métallique et une corniche, derrière la terrasse jouable. Les
deux extrémités possèdent de petits retours de maçonnerie au-dessus des
montants métalliques. Ceux-ci s'arrêtent à y=293 dans le monde au lieu de
continuer dans le ciel. Le mur et ses fenêtres ne présentent plus de découpe
nue à côté de la terrasse.

La finition réutilise les matières de `new-york-terrace-v1.png` : module de
garde-corps à (610,450), parement à (160,650) et arase à (120,630). Une image
transparente de 1920 × 176 pixels est assemblée et préchargée à l'initialisation.
Le parement rejoint le mur par une frange adoucie de 24 pixels sous la
corniche. L'ensemble suit la hauteur du monde à vitesse 1, comme l'extrémité
du puits. L'accès par la droite, les collisions, le dernier saut et la
condition de victoire restent identiques.

Contrôles : `tools/preview_tower_terrace.py` (les trois derniers sauts avec
protection contre les ennemis, rendu GPU et contrôle des transferts de texture)
et tests New York, bords et fenêtres des tours. Journaux dédiés :
`output/city-crown-preview.log` et `output/city-crown-regression.log`.

Résultat de cette finition : 23 tests réussis. Le pilote termine les trois
derniers sauts et déclenche la victoire sans mort, avec protection contre les
ennemis. Les 360 images sous Direct3D 11 ne produisent aucun nouveau transfert
de texture ; l'arrivée mesurée est x=739,62, y=261.

## Prompt de génération

Use case: stylized-concept. Production transparent PNG sprite for JumpingJack,
a polished hand-painted 2D side view platform game, New York Art Deco skyscraper
at dusk. Create ONE rooftop terrace platform isolated on genuine transparent
background, wide landscape 1536x1024 composition. No sky, no skyline, no
background, no people, no text. Orthographic FRONT ELEVATION with a small shallow
view of the top surface, absolutely not isometric, not tilted. A broad horizontal
limestone rooftop deck and thick Art Deco cornice, with dark riveted steel
structure supporting the entire slab below, ornate but restrained. The straight
FRONT UPPER EDGE of the slab (the hero's walk line) runs horizontally from x80
to1456 at y660. The slab fascia occupies y660..760 and its visible steel support
and architectural apron descend to y900, terminating cleanly. The terrace top
surface behind that front edge is a shallow floor plane from y500 at the rear
to y660 front, grey stone pavers with discreet seams. At rear is a low stone
parapet and slim black metal railing, height y420..510. On far left in the BACK
of the terrace a modest Art Deco rooftop service hut, weathered warm limestone
and dark metal access door, hut x110..380 y180..500. On far right rear a compact
metal ventilation unit x1130..1380 y380..510, vent slots, no giant machinery.
Two small restrained rectangular stone planters behind the walking line, with
dark green shrubs, one near left hut and one near right railing. The central
60% of the terrace stays open and uncluttered for the hero, no obstructions on
the walking line. Front fascia golden grey limestone carved geometric motifs,
bevelled coping, copper accent strips, shadowed riveted steel supported
underneath. Warm muted evening highlights from upper left, indigo cool shadows.
Rich painterly game illustration, realistic texture but clearly readable
silhouettes, crisp functional platform edge. Whole object fully visible with
transparent margin on all sides, no cast shadow floating outside object,
no ground below it.

## Contrôle

`tools/preview_tower_terrace.py` utilise des réglages, sauvegardes et scores
temporaires, capture l'approche et le toit et joue les trois derniers sauts avec
la physique réelle et protection contre les ennemis. Le panneau de victoire
est masqué dans la vidéo pour permettre l'inspection de la terrasse.
Résultat : `output/tower-terrace-validation.json`.
