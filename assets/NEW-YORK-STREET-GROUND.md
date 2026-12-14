# Trottoir et soubassement du niveau 14

Les façades et leurs assises utilisent maintenant la progression illustrée des [quatre séquences du niveau 14](new-york-street-14/README.md). Le trottoir jouable et son soubassement décrits ici sont conservés. Les contrôles et chiffres ci-dessous documentent la première correction du sol ; les contrôles de la nouvelle composition sont décrits dans le dossier des quatre séquences.

Ressource : `new-york-street-ground-v1.png`, générée avec imagegen et conservée à côté de la planche initiale `new-york-materials-v1.png`.

La surface jouable est une bordure de trottoir claire et continue. Le dessous est un soubassement de grands panneaux de béton gris, avec une texture et des joints discrets. Les trappes et conduites répétées ne sont plus utilisées pour ce sol ni ses bandes de fond.

`street_ground.py` prépare une tuile de 1 440 × 240 pixels natifs avec une jonction horizontale fondue, commune au sol et aux bords de fosses. Les matières des bords conservent la phase verticale du trottoir. Les fondations des arrière-plans utilisent le corps de cette même matière, sans bordure supérieure, atténué pour rester en retrait.

Les pieds des colonnes du métro arrivent à la hauteur du sol jouable. Les façades proches gardent leurs socles visibles et légèrement enfouis derrière le trottoir. Le panorama est aligné sur la bande des fondations pour éviter un vide noir entre les plans. Les rapports de scrolling restent 0,08 / 0,24 / 0,48 et 1,00 pour le sol. Le viaduc reste continu, et le train garde le même déplacement que les rails. La porte de l’immeuble termine désormais cette rue ; le 15 démarre directement dans le hall.

Les plateformes, géométries, collisions, checkpoints, ennemis et règles de jeu ne changent pas. Le traitement et le préchargement des textures se font avant le jeu.

## Contrôles

```powershell
python tools/preview_new_york_street.py --native-check
python -m unittest discover -s tests -p test_new_york.py -v
python -m unittest discover -s tests -p test_pit_rims.py -v
```

Les comparaisons sont dans `output/level14-ground/`, le contrôle GPU dans `output/level14-ground-validation.json`. Six cadrages couvrent les commerces, les colonnes, la maintenance et les fosses jusqu’à la fin du niveau. Le contrôle compare aussi l’ancrage du sol après un déplacement de caméra. Réglages, scores et sauvegardes de prévisualisation sont temporaires et isolés.

Les 14 tests ciblés passent. Le contrôle GPU porte sur 540 images, avec zéro décès et zéro nouveau transfert de texture.

## Prompt de la ressource

Production bitmap texture for JumpingJack, a beautifully painted detailed 2D side-scrolling platform adventure in 1930s Manhattan at warm sunset. Create a very wide fully opaque horizontal ground cross-section texture, approximately 2048x512 pixels, side elevation, seamless left to right. No scenery, no sky, no characters, no text, no border. One perfectly flat traversable top edge at y=0. Upper 12 percent: one narrow continuous warm light grey limestone/concrete sidewalk curb, subtle fine gravel and age marks, a thin cream sunlit upper edge and soft shadow beneath; absolutely no repeated raised slabs or jagged stones on top. Lower 88 percent: quiet substantial city foundation wall made of very large blue grey charcoal concrete panels and subtly weathered stone aggregate, muted medium-dark neutral cool grey face, thin restrained horizontal and staggered vertical construction seams. Large calm material masses, low contrast fine texture, believable painted urban masonry. No pipes, no vents, no access doors, no manholes, no rivets, no electrical panels, no dense repeating symbols or decorative trim. The bottom face should support the bright sidewalk clearly without competing with game platforms, brick townhouses and steel elevated subway columns. Soft warm reflected sunset along the upper face, lower face slightly darker, readable and elegant, not noisy photography, not pixel art or cartoon. Make matching colors and horizontal seams across left and right edges for a continuous horizontally tiled foundation. No perspective vanishing point, no diagonal ground plane, no empty background. This is a game terrain material occupying the bottom 150 native pixels of a 1920x1080 screen.
