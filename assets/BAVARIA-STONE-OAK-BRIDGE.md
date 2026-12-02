# Pont en pierre et chêne sculpté — niveau 09

La proposition **C** est intégrée. Ressources créées avec l’outil imagegen intégré, sans écraser les planches précédentes :

- `D:/JumpingJack/assets/bavaria-stone-oak-bridge-v1.png` : trois variantes du module d’arches, sur fond transparent, pierre grise et bandeau de chêne à feuilles et losanges bavarois.
- `D:/JumpingJack/assets/bavaria-alpine-stream-v1.png` : surface turquoise avec reflets clairs et dorés.
- `D:/JumpingJack/assets/bavaria-bridge-abutments-v1.png` : transitions entre roche alpine et pierres de fondation pour les deux culées.

## Intégration

`bavaria_art.py` prépare le pont de 2565 × 150 pixels natifs avec trois variantes. Les modules se recouvrent sur leurs piles d’extrémité pour éviter une fente transparente et deux silhouettes simplement juxtaposées. Les culées de 96 pixels utilisent les strates du sol alpin adjacent. La ligne de marche reste à y=620 et le pont à x=3940..5650. Les fosses, collisions, ennemis, plateformes et checkpoints ne changent pas.

Le cadrage reste celui du jeu : le tablier est au même endroit et le dessous occupe les 150 derniers pixels de l’écran. La maquette exposait davantage de rivière pour comparer les matières ; sa profondeur n’est pas transposée en une nouvelle hauteur de saut ou un mouvement de caméra.

`bridge_water.py` prépare un courant continu sur toute la largeur du pont, avec un raccord horizontal adouci dans la texture source. Le masque provient de la transparence des arches et des piles fixes, au lieu de détecter la couleur de l’ancien dessin. Les pixels opaques des piles sont exclus de l’animation. Les reflets ondulent, de petites crêtes se déplacent et de fins remous restent attachés aux limites pierre/eau. La bande supérieure est plus sombre sous le pont.

Les 64 images de 3,2 secondes sont regroupées dans un atlas de 2565 × 4096, préchargé avec les décors. Le temps du niveau commande l’interpolation, y compris la pause. Aucun chargement, calcul de masque, découpe ou redimensionnement de texture n’a lieu en partie.

Le haut de l'eau possède désormais un contour animé irrégulier : plusieurs
longueurs d'onde se superposent, avec une variation d'environ douze pixels,
un bord adouci et quelques reflets discontinus sur les crêtes. Le contour est
calculé sur toute la largeur pour ne pas recommencer à chaque arche. Aucune
bande d'eau opaque n'est conservée dans le pont statique : lorsque le bord
descend, elle ne peut donc pas laisser une ligne droite derrière l'animation.
Les masques des piles et des culées restent fixes. Cette révision passe 26
tests ciblés et 480 images GPU sans nouveau transfert de texture. Vidéo :
`output/bavaria-stone-oak-bridge/water-contour-demo.mp4`.

## Raccords naturels des culées

`bridge_abutments.py` prépare deux épaulements rocheux distincts de 224 × 150 pixels. La roche stratifiée du sol est conservée au bord extérieur, puis mêlée progressivement à la nouvelle matière de roche et de maçonnerie. Le pied s'élargit vers la rivière et sa limite intérieure suit un contour irrégulier, avec un fondu court vers les pierres des arches. La culée droite est orientée en miroir. Les premiers 96 pixels restent entièrement opaques et les deux bords des fosses gardent leurs coordonnées et leurs détails de relief.

Les habillages sont intégrés au pont avant l'extraction du masque d'eau : aucune vague ni écume ne recouvre les nouveaux appuis. Le bandeau de chêne rejoint la pierre par un contour adouci. Les habillages ne sont pas dessinés séparément en partie, donc il n'y a ni texture GPU ni appel de dessin supplémentaire. La prévisualisation complète vérifie les deux raccords et le centre sur 180 images GPU, sans nouveau transfert de texture.

### Prompt des culées — outil imagegen intégré

Use case: stylized-concept. Create a production hand-painted game texture sheet for JumpingJack's Bavarian stone-and-carved-oak bridge abutments. One transparent PNG landscape1536x1024, TWO separate wide rectangular cliff-face texture swatches side by side, each about700 wide and470 high, with transparent padding around each and between. No scene or bridge mockup. Each swatch is a fully filled opaque stone cross-section, orthographic frontal view, flat level thin upper walking surface. Upper edge has a very thin layer of pale gravel/soil and tiny discreet moss tufts, below is natural pale grey-brown alpine limestone with broad irregular weathered strata. From LEFT toward RIGHT, the natural rock gradually interlocks with roughly squared grey limestone blocks from an old bridge foundation. No straight vertical division between natural rock and masonry: interlocking angular stones, worn mortar and small loose rock fragments seated in crevices. The RIGHT side has a few larger dressed blocks, blending naturally with irregular rock at lower edge. Low restrained moss in joints, no thick grass, no huge plants. Two similar but distinct variants: left swatch slightly warmer stratified stone with scattered ivy at inner end, right swatch cooler rough limestone with smaller gravel and a different stone arrangement. Both swatches keep LEFT natural rock and RIGHT masonry so the engine can mirror one for the right bank. Rich realistic painterly platform-game art, matching the existing grey-brown alpine footing, warm daylight, subtle contact shadows, no deep black holes. No arches, no water, no oak beam, no fence, no sky, no background, no lettering, no isolated rocks floating outside the swatches, no cast shadow or glow outside. Texture must have enough clean rock at left side to blend with the existing ground. These swatches will be cropped and alpha-masked into tapered, irregular abutments by the engine. Avoid a rigid brick wall pattern or a clean concrete rectangle.



## Vérifications

- `tests/test_bridge_water.py`, `tests/test_bavaria.py`, `tests/test_pit_rims.py` : 27 tests après la retouche des culées, avec courant mobile, structures fixes, raccords, caméra, boucle, pause et routes.
- `tools/preview_bridge_water.py --video` : aperçu GPU rapproché, caméra fixe puis défilement ; `output/bavaria-bridge-water-validation.json`.
- `tools/preview_bavaria_bridge.py` : vues complètes du jeu aux deux culées et au centre, avec réglages, scores et sauvegardes temporaires ; `output/bavaria-stone-oak-bridge-validation.json`.

## Prompt de la structure

Use case: stylized-concept. Supporting style reference: the supplied approved JumpingJack Bavarian bridge concept C. Generate a NEW PRODUCTION SPRITE SHEET, not a scenic mockup. Genuine transparent background. Landscape sheet 1536x1024, THREE HORIZONTAL ROWS stacked vertically. Each row is a complete low side-view bridge module with THREE shallow stone arches, about 1480px wide and 260px high, with clear transparent padding between rows. Keep identical module width, flat upper walking edge, arch positions and total height across all three rows. Orthographic FRONT SIDE ELEVATION, no vanishing point, no isometric tilt. The bridge has grey weathered limestone masonry, wedge-shaped arch stones, sturdy square piers reaching a single lower baseline, and a slim warm golden oak fascia across the entire straight flat top, carved with small oak leaves and Bavarian diamond motifs, dark iron straps, short carved oak corbels above pier heads. Strong resemblance to the reference's bridge structure and materials, rich hand-painted realistic platform-game style with readable silhouettes. Each row: top fascia about one fifth of bridge height, masonry and open low arches below. Piers must be visually supported down to the baseline. Subtle moss only on stone joints and pier feet. Three restrained variants: first more oak-leaf carvings and clean grey stone; second alternates diamond carving spacing and slightly irregular stone joints; third more patinated stone and a few tiny ivy strands. ARCH OPENINGS MUST BE COMPLETELY TRANSPARENT. No water at all, no riverbed, no background scenery visible inside arches, no sky, no castle, no trees, no bank, no people, no text, no labels, no ground slab closing arches, no decorative railing ABOVE the walking line. The whole deck is dead straight and horizontal, no hump, low and elongated like a side-scrolling bridge. Do not draw atmospheric glow, cast shadows outside the object or a colored backdrop. All objects fit within their own row, with transparent space around.

## Prompt de l’eau

Use case: stylized-concept. Create a production TEXTURE of ONLY the water surface of the alpine stream in the supplied approved JumpingJack bridge concept. Opaque landscape image, wide about 1536x512, water covers EVERY pixel, seamless horizontally. No bridge, no banks, no shore, no rocks above water, no trees, no buildings, no sky, no text. Natural turquoise and blue-green alpine water, rich hand-painted realistic game style. Shallow perspective looking gently down at the surface, tightly packed mostly horizontal ripples, fine broken white highlights and a few muted warm gold reflections, darker cool turquoise near the upper edge, slightly clearer water at the lower edge with very faint submerged grey stones. The texture will be displayed in a very shallow horizontal strip under a low stone and carved-oak bridge. Keep the ripple scale small, horizontal and readable; no large circular waves, no whirlpools, no large foam patches, no glowing neon, no realistic photograph. Modest clean stream, enough contrast to show animated reflections without becoming noisy. Left and right edges must join into continuous water.
