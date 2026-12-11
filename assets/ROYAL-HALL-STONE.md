# Niveau 11 — Pierre sculptée

La version actuelle utilise le calcaire de la Grande Galerie royale pour le sol, le rebord et les bords de fosses. Les ressources ci-dessous sont conservées comme historique ; les modules détachés ne sont plus dessinés devant les salles. Voir [bavaria-halls-11/README.md](bavaria-halls-11/README.md) pour la préparation actuelle et les fenêtres en parallaxe.

## Première direction — historique

La direction A est intégrée avec deux ressources créées par l’outil imagegen intégré, en prenant la maquette approuvée comme référence de style :

- `assets/bavaria-hall-stone-ground-v1.png` : grandes pierres claires, arase fine et deux rosaces espacées.
- `assets/bavaria-hall-stone-plinth-v1.png` : grands panneaux de pierre en léger retrait et moulures sobres.

`royal_hall_stone.py` prépare les matières et les socles au chargement. Le sol fait 720 × 240 pixels et les soubassements 1440 × 240 pixels, avec un fondu de raccord horizontal sur 96 pixels. Le sol est assemblé avec un rebord de 16 pixels et une découpe du parement conservant les proportions des rosaces, plutôt qu'un écrasement de la source entière. Le rebord jouable provient du haut de la même texture que le sol. Le niveau 11 possède sa propre matière de bords de fosses dans l’atlas `PitRims` ; celles des autres niveaux sont conservées.

Les trois types de décors intérieurs existants sont conservés. Leur frise inférieure est remplacée par un socle plein, chevauchant le pied du décor et descendant jusqu’au bas du panneau. Les grandes structures reposent ainsi sur un support continu, y compris aux angles. Le plan éloigné est refroidi et atténué ; le plan proche reste plus clair. Les vitesses sont toujours 0,24 et 0,48, avec trois variantes de panneaux par plan. Les images sont toutes préparées puis préchargées avec `BavariaArt.images`. Aucune texture n’est créée pendant le rendu du jeu.

### Coordination des plans inférieurs

Les bandes de soubassement sur toute la largeur ont été retirées : l'espace
entre les décors reste transparent et laisse voir le panorama jusqu'au sol.
Les socles sont limités à la largeur des arcades et descendent toujours
jusqu'au bas du panneau. L'échelle des décors est désormais limitée à
480 pixels de haut dans le plan éloigné et 700 dans le plan proche, avec une
base à 950 pixels natifs. Les panneaux exposés au-dessus de la marche sont
donc plus bas, tandis que les pieds restent enfouis derrière le sol jouable.
Le plan éloigné est légèrement éclairci pour éviter une masse grise devant
les fresques. Les vitesses et le sol jouable n'ont pas changé. Les captures
antérieures sont conservées dans `output/royal-hall-stone/before-coordination/`.

Après cette coordination : 44 tests ciblés réussis (Bavière, New York, joints
du métro, fumée, fosses et entrée d'immeuble), journal
`output/hall-coordination-regression.log`. Le contrôle GPU du niveau 11
reste à 360 images sans nouveau transfert. Le niveau 14 a été remis dans
son état antérieur après clarification du numéro de niveau par l'utilisateur.

Les plateformes, hauteurs de marche, fosses, ennemis, checkpoints et l’accès à la tour restent identiques.

## Contrôles reproductibles

`python tools/preview_royal_hall_stone.py` capture six vues contrôlées, de l’entrée à la porte de la tour, avec mouvements de caméra, et mesure les transferts de textures après préparation. Les réglages, sauvegardes et scores du joueur sont isolés dans un répertoire temporaire. Ce contrôle porte sur le rendu ; ce n’est pas une traversée de combat.

Tests ciblés : `python -m unittest tests.test_bavaria tests.test_pit_rims tests.test_castle_exit tests.test_bridge_water` (avec `tests` dans `PYTHONPATH`).

Résultat après correction des proportions des reliefs : 32 tests réussis.
Les six vues contrôlées totalisent 360 images sous Direct3D 11, sans nouveau
transfert de texture après préparation. Captures : `output/royal-hall-stone/` ;
rapport : `output/royal-hall-stone-validation.json`.

## Prompts de production

### hall_ground

Use case: stylized-concept. Supporting style reference: approved JumpingJack level11 concept A (pale sculpted limestone royal hall). Generate a NEW opaque production texture, landscape1536x1024, orthographic FRONT ELEVATION, fills all pixels, no scenic panorama or perspective. Realistic hand-painted pale ivory warm limestone, restrained age marks and subtle natural stone grain matching the reference. Seamless horizontally with compatible left/right edges. No text, HUD, characters, furniture, columns, doors, openings, black gaps, sky, foliage, dark border or transparent background. Calm large shapes, no repeating tiny bricks, no busy continuous ornamental frieze. Asset type: playable foreground stone ground cross-section. Across upper7% a thin absolutely level pale stone coping with soft worn/chipped edges and horizontal top line. Beneath: large broad ashlar blocks, restrained recessed joints, some staggered courses. Exactly two widely spaced small shallow oak-leaf rosette reliefs carved inside square limestone inset panels, integrated into the face, each about12% of imagewidth; centers at x30% and75% and y55%. Main ground face is slightly warmer, sharper and richer than distant walls. No deep recesses or archways. Entire face opaque. Avoid repetitive decorative stripes.

### hall_plinth

Use case: stylized-concept. Supporting style reference: approved JumpingJack level11 concept A (pale sculpted limestone royal hall). Generate a NEW opaque production texture, landscape1536x1024, orthographic FRONT ELEVATION, fills all pixels, no scenic panorama or perspective. Realistic hand-painted pale ivory warm limestone, restrained age marks and subtle natural stone grain matching the reference. Seamless horizontally with compatible left/right edges. No text, HUD, characters, furniture, columns, doors, openings, black gaps, sky, foliage, dark border or transparent background. Calm large shapes, no repeating tiny bricks, no busy continuous ornamental frieze. Asset type: supporting lower wall/plinth for background arcades. Upper8% is one narrow clean pale limestone coping, absolutely level edge. Below: very broad quiet rectangular shallow recessed limestone panels, framed by slender simple stone moldings and a few broad vertical dividing pilasters aligned with paneled wall, no freestanding columns. Calm ivory and cool pale grey, soft shadows, lower contrast than foreground. Large three or four rectangular panels across width, no ornaments except one very subtle small leaf relief in one panel. Solid foundation mass to bottom, no cut-out holes, no archways, no extra walking lines or stacked horizontal ribbons. Every pixel is part of connected stone wall.
