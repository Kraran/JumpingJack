# Niveau 12 — montants latéraux en calcaire

Ressource `assets/bavaria-tower-piers-v1.png`, créée avec l’outil imagegen intégré à partir du mur existant comme référence de style. Trois variantes de montants en calcaire gris-beige, avec de larges blocs, un chanfrein et de rares feuilles de chêne sculptées. La planche précédente et les autres ressources restent conservées.

`bavaria_tower_edges.py` extrait la composante opaque principale de chaque variante, prépare les faces de 96 × 960 pixels natifs et les confie au même rendu d’atlas que les montants new-yorkais. Les 96 pixels correspondent exactement aux murs de collision de 64 unités. Une ombre dégressive de 18 pixels se projette vers l’intérieur, sans élargir les collisions ni masquer les plateformes.

L’atlas contient les trois variantes et leurs miroirs ; les raccords verticaux sont fondus sur 64 pixels, avec une période de 896 pixels. La texture suit la hauteur du monde à vitesse 1, y compris en revenant à une ancienne position de caméra. Le mur de fond conserve sa parallaxe à 0,08. Les anciens morceaux latéraux de corniches et d’arcades, issus de décors de hall coupés, sont retirés ; les montants encadrent directement le mur de la tour.

Toutes les préparations se font au chargement et l’atlas figure dans `BavariaArt.images`. Aucun chargement, redimensionnement ou création d’image n’a lieu pendant le rendu. Plateformes, lames, murs de collision, checkpoints, sommet et parcours restent identiques. Le rendu du niveau 16 conserve ses faces et paramètres existants.

## Vérification

- `python -m unittest tests.test_tower_edges tests.test_bavaria` : couverture des deux tours, translation verticale à travers les raccords, retour caméra, occupation limitée aux bords et préchargement sans création d’images pendant le dessin.
- `python tools/preview_bavaria_tower_edges.py` : six cadrages en jeu et 360 images contrôlées sous GPU ; ce contrôle porte sur le rendu et ne constitue pas une traversée de combat.
- Captures avant/après et rapports dans `output/bavaria-tower-edges/`.

Résultat final : 25 tests réussis ; les 360 images contrôlées des six cadrages
sous Direct3D 11 n'ont produit aucun nouveau transfert de texture GPU.

## Prompt de production

Use case: stylized-concept. Asset type: production sprite sheet for LEFT EDGE engaged limestone piers of a vertical-scrolling castle tower. Supporting style reference: supplied JumpingJack Bavarian tower wall, grey warm limestone, subdued mortar, carved oak beams, warm evening light. NEW image on genuine transparent background, portrait1024x1536. THREE SEPARATE very narrow long VERTICAL RECTANGULAR PIER FACES arranged left to right with large transparent gaps, each about150px wide by1400px tall, same width and aligned tops/bottoms. Front orthographic elevation, attached wall pilasters, not freestanding round columns. Long straight solid stone shafts with large subtly varied ashlar blocks and irregular staggered mortar, shallow chamfered inner RIGHT edge, gentle directional highlight on that right edge, soft shadow nearer left; color matches reference grey-beige limestone. A few restrained shallow vertical carved grooves and occasional small oak-leaf carving on one stone, very sparse. Variant1 quiet grey limestone with broad blocks; variant2 slightly warmer pale weathered stone with shallow groove; variant3 grey stone with occasional discreet carved oak-leaf inset on stone, not a wooden beam. All faces fully opaque to their straight outer edges, no detached chips or holes. TOP AND BOTTOM are arbitrary cut sections of a CONTINUOUS SHAFT, equal color/material density for vertical looping; no capitals, bases, crowns, horizontal shelves, arch heads or wider decorative overhangs. Avoid too many thin repeated horizontal bands. No plinth, floor, building, arches, windows, banners, lanterns, hero, labels or text. No large cast shadow outside the three objects, no glow. Fully visible with margin all around. Realistic hand-painted 2D platform-game production art matching reference, calm detail, high quality.
