# Fenêtres de la tour bavaroise — niveau 12

Les vues extérieures des trois fenêtres ogivales sont séparées de la pierre.
Le mur conserve son défilement vertical à 0,08 ; les Alpes défilent à 0,025.
Les montants latéraux gardent leur vitesse 1. Les trois ouvertures partagent
le même panorama continu, sans recommencer l'image à chaque fenêtre.
Le sommet est maintenant un toit crénelé à ciel ouvert utilisant ce même
panorama extérieur ; son ancienne grande ouverture encadrée a été retirée.
Voir `assets/BAVARIA-TOWER-ROOF.md`.

`bavaria_tower_windows.py` utilise `bavaria-tower-exterior-v1.png`, un panorama
dédié de montagnes et de forêts sans château ni bâtiment, créé avec l'outil
imagegen intégré. Le panorama extérieur des niveaux précédents reste intact.
Cette vue est ajustée en gardant ses proportions puis cadrée à 1920 × 2048
pixels. Un voile discret harmonise
le contraste avec le mur. Cette hauteur couvre toute l'ascension et les
retours en arrière sans raccord ni répétition du panorama.

Les masques suivent les ouvertures à l'intérieur des encadrements. Ils sont
préparés au chargement ; les sommets des arches, les appuis et les moulures
restent dans le plan du mur. Aucune fenêtre ne touche les raccords verticaux
du mur. La transparence des petites ouvertures laisse voir le panorama
dessiné derrière le mur. Au sommet, ce paysage apparaît directement au-dessus
du couronnement de pierre.

Le panorama, le mur découpé et le toit du sommet sont préchargés via
`BavariaArt.images`. Le rendu utilise uniquement les textures existantes,
sans création d'image, redimensionnement ni chargement pendant le jeu.
La géométrie, les plateformes, les ennemis et les conditions de victoire
restent inchangés.

## Contrôles

`tests/test_bavaria_tower_windows.py` contrôle la limitation des changements
aux ouvertures, les vitesses différentes entre le mur et les Alpes, la
couverture du panorama sur toute la hauteur, le retour caméra et l'absence
de création d'images au rendu. Les boîtes de contrôle englobent les franges
d'anticrénelage des masques, en plus des pixels intérieurs.

`python tools/preview_bavaria_tower_edges.py` couvre six hauteurs du niveau,
dont le sommet, avec 360 images GPU et déplacement vertical de la caméra.
Captures et rapport : `output/bavaria-tower-edges/after/`. Il s'agit d'un
contrôle du rendu, sans validation de traversée de combat.

La suite ciblée passe 33 tests : fenêtres et bords des deux tours, plus les
tests d'intégration bavarois. Journal :
`output/bavaria-tower-windows-regression.log`.

## Correction du panorama extérieur

La ressource dédiée remplace l'ancien panorama de l'approche du château,
qui montrait le château lui-même. La nouvelle image a été inspectée : elle
ne montre que le ciel, les montagnes, les vallées et les forêts. Les fenêtres
étroites et le ciel ouvert du sommet utilisent cette même ressource, en gardant
les masques, la parallaxe et le préchargement existants.

Après remplacement : les quatre tests des fenêtres bavaroises passent ;
les six cadrages GPU totalisent 360 images sans nouveau transfert de texture.
Journaux : `output/bavaria-window-exterior-tests.log` et
`output/bavaria-window-exterior-preview.log`.

Prompt de production (outil imagegen intégré) :

Use case: stylized-concept. Asset type: production exterior panorama for the windows of JumpingJack's Bavarian castle tower. Supporting style reference: supplied stone tower interior image ONLY for the colors and painted style of the mountains visible through its windows. Create a NEW continuous exterior landscape ONLY, square2048x2048. Absolutely NO castle, tower, palace, building, architecture, village, ruins, wall, road, bridge, window, frame or interior anywhere. We are INSIDE Neuschwanstein looking OUT toward untouched Bavarian Alps. Hand-painted realistic 2D game background: distant blue-violet and slate-grey alpine ridges, restrained snowy peaks, overlapping hazy forested foothills, dark green conifers and mixed forest below. Soft late-afternoon peach-lavender sky in upper30%; long layered mountain silhouettes across middle; quiet natural wooded slopes in lower45%. Landscape must occupy most of image so a tall vertically cropped view shows mountains and forests, not just sky. Entire landscape distant, fine calm detail, not close-up individual trees or rocks. No isolated mountain cutouts, no repetitive bands. Natural perspective seen from a high tower, atmospheric depth, muted cool colors harmonizing with warm grey stone interior. No fog cloud in foreground, no text, HUD, people, creatures or objects. Fully opaque edge-to-edge scene. The three windows will reveal different portions of this ONE coherent scene. No duplicate panels, no contact sheet, no borders. High quality detailed painted landscape, no blur.
