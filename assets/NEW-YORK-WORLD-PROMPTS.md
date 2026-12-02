# New York — ressources de production

Ressources générées avec l’outil image_gen intégré depuis les planches validées. Les originaux v1 sont conservés, même lorsque v2 corrige leur transparence. Aucun fichier des trois premiers mondes n’a été remplacé.

## Consommation

Le bas du niveau 13 utilise maintenant `new-york-quay-wall-v1.png` : margelle claire, grandes pierres calmes, fondations décoratives atténuées. [Ressource, prompt et contrôle](NEW-YORK-QUAY.md).

`new_york_art.py` prépare panoramas, variantes, masques, tailles et atlas au chargement. Les plateformes utilisent `new-york-platforms-v2.png`, les accessoires `new-york-props-v2.png`, l’entrée indépendante `new-york-gateway-v1.png`. Les façades supplémentaires sont trois objets de largeurs différentes : découpage par leurs composantes alpha, pas par tiers égaux. Les parois de tour combinent le mur initial et trois registres supplémentaires (technique, fenêtres, charpente).

Le gardien réutilise HopliteSprites et ses 60 poses / miroirs : marche v2, course/rotation/attaque/mort v1. Hitboxes, signaux, durées et comportements inchangés. Les autres robots conservent leurs animations et bruitages existants ; aucun nouvel état d’IA n’a été introduit.

## Références

- `output/concepts/new-york/planche-niveaux-13-16-v1.png`
- `output/concepts/new-york/plateformes-new-york-v1.png`

Les références donnent le style uniquement, les sorties sont des couches de production sans interface.

## Prompts initiaux

Préfixe commun : « Use case: stylized-concept. Production raster asset for JumpingJack New York world. Reference images are approved art direction only; output ONLY the requested production layer, never reproduce the board. »

### new-york-east-river-v1.png

Transparence demandée : false.

```text
Opaque wide 3:1 far parallax panorama, New York East River in morning, Manhattan skyline across river with varied brick and limestone towers, ONE Brooklyn Bridge with massive stone tower fully supported on visible masonry pier in river and suspension cables extending naturally off sides. Bottom 22 percent river with horizontal reflections, skyline rests on continuous far shore, blue morning sky top 45 percent. Front elevation lateral scenery, NOT a road in central perspective. No near foreground, no playable ground or platforms, no heroes, no enemies. Quiet atmospheric background. Complete image to edges, no titles, no UI.
```

### new-york-street-v1.png

Transparence demandée : false.

```text
Opaque wide 3:1 distant New York panorama for afternoon elevated railway street level. Muted layered Manhattan buildings seen as side elevation, varied brick and stone midrise facades and a SINGLE distant distinctive tall ivory Art Deco skyscraper with stepped crown and bronze vertical ribs in right middle. All buildings firmly supported by lower city blocks, bottom 20 percent solid darker city foundation masonry, warm sky top 45 percent. No street receding into perspective, no foreground metro train, no giant near columns, no playable platforms, no heroes, no text. Moderate contrast atmospheric background. Match reference top right style.
```

### new-york-hall-v1.png

Transparence demandée : false.

```text
Opaque wide 3:1 horizontal rear panorama inside grand New York Art Deco skyscraper lobby. Orthographic FRONT ELEVATION, no perspective corridor. Four DIFFERENT architectural bays: ivory travertine columns on visible broad black marble plinths and continuous floor at bottom 12 percent, bronze geometric sunburst wall panel, tall windows with quiet dusk city outside, service gallery supported by bronze corbels and piers. All columns stand on floor. Warm amber wall lamps. Rich realistic painted detailed game art matching reference lower left. No floating platforms or playable ledges, no stairs crossing play space, no hero, enemies, crystals, text or UI. Quieter contrast behind gameplay. Complete opaque artwork to all edges.
```

### new-york-tower-wall-v1.png

Transparence demandée : false.

```text
Opaque 16:9 orthographic FRONT ELEVATION of one vertical interior section of SAME Manhattan Art Deco skyscraper maintenance atrium as reference lower right. Two full-height thick dark steel load-bearing columns at sides, cream limestone wall bays, three tall rectangular windows with dark bronze mullions look out over distant Manhattan at blue dusk. No crown building directly outside center window, only quiet distant city lower down. Load-bearing columns continue through image top and bottom. Top and bottom 12 percent continuous plain stone and steel bands for vertical repeat, no horizontal floor at bottom, no playable platforms, no stairs, no heroes, enemies, collectibles, text or UI. Subdued background, realistic detailed painted game environment.
```

### new-york-props-v1.png

Transparence demandée : true.

```text
TRUE transparent production scenery sprite atlas EXACT 3 columns x 2 rows, six equal square cells, each whole object isolated with 8 percent transparent margins, no shadows outside baseline. Orthographic FRONT ELEVATION realistic illustrated game art. Cell top left: red brick quay warehouse with three different arched windows, iron loading crane and fully visible stone foundation. Top middle: two distinct brick New York townhouses with fire escapes on continuous concrete plinth. Top right: steel elevated subway viaduct segment with ONE train on top, TWO tall thick iron columns reaching visible concrete bases, no sky behind. Bottom left: single grand ivory limestone Art Deco skyscraper ENTRANCE facade with bronze sunburst trim, huge central open dark doorway at ground baseline, whole architectural fragment on continuous black marble foundation. Bottom middle: industrial service equipment with riveted cabinets and piping on concrete foundation. Bottom right: brick rooftop equipment group with wooden water tank ON full visible steel trestle supported by concrete rooftop plinth. Full objects fit each cell, genuine transparency through column gaps and sky, no background, no platforms, no characters, no text, no labels or grid.
```

### new-york-platforms-v1.png

Transparence demandée : true.

```text
PRODUCTION transparent platform sprite atlas from approved platform reference. EXACTLY THREE COLUMNS and FIVE ROWS of 15 independent side elevation platforms. Genuine transparent background, no captions, no labels, no grids. Every cell equal square with transparent margins, but platform widths within cell increase by row: row1 width 33 percent, row2 50 percent,row3 66 percent,row4 83 percent,row5 95 percent. ALL platforms same HEIGHT within cells (about 12 percent of cell), centered both directions. Left column A: blue-grey steel riveted I-beam, pale worn silver walkable TOP EDGE, dark recessed web, bronze bolt end plates. Middle column B: ivory travertine slab with bronze Art Deco geometric fascia and narrow black marble stripe, tiny corbels fully within silhouette height. Right column C: dark perforated steel maintenance beam, pale top edge, short angular braces inside total slab height, tiny ochre end markings. EXACT flat horizontal top and front elevation, no isometric slant, no depth perspective. Five lengths uniquely composed per family, varying rivets motifs and web stiffeners, DO NOT repeat same small platform at all rows. No long hanging supports. Realistic fine illustrated material sprite style like approved image. No scenery, people, crystals, shadows outside silhouette, no text.
```

### new-york-materials-v1.png

```text
Production opaque MATERIAL ATLAS for realistic illustrated 2D JumpingJack New York world. EXACT THREE COLUMNS x ONE ROW, three equal square cells, no margins, no grid or labels. Left: dark grey quay cut granite masonry with coarse side face, horizontal courses and subtly irregular rectangular blocks, no moss, no top perspective. Middle: grey urban concrete basement wall with varied large slabs, subtle aggregate, horizontal seams, restrained steel service panel details. Right: ivory travertine Art Deco lobby foundation, black marble dado strip at top 12 percent and bronze thin geometric trim, lower 88 percent massive rectangular stone courses. Front elevation, physical real textures, soft neutral diffuse lighting, seamless compatible left and right edges within each tile, no scenery, props, text or characters.
```

### new-york-gateway-v1.png

```text
PRODUCTION ISOLATED GAME SCENERY SPRITE on genuine ALPHA TRANSPARENT background: one grand New York Art Deco skyscraper entrance facade in front elevation, ivory travertine, bronze geometric sunburst above central doorway, black marble lower plinth and two bronze wall lamps. Building fragment about twice as tall as wide, entire silhouette fits canvas with clear transparent margins. CENTER DOOR MUST BE WIDE OPEN: a tall black-dark warm passage, doors folded fully out of view, NO CLOSED GOLD PANEL blocking doorway. Door threshold at bottom baseline of the foundation, flat ground-level entry, no stairs. Visible substantial continuous stone foundation under both pilasters, no landscape or ground outside. Realistic richly detailed illustrated 2D game sprite matching reference, not cartoon/pixel art. NO background wash or checkerboard, opaque architectural object, alpha zero around it. No heroes/enemies/UI/labels.
```

### new-york-rooftop-v1.png

```text
Production OPAQUE wide 16:9 distant background for rooftop summit of New York 2D platformer. Rich detailed realistic painted game illustration, HIGH VANTAGE ABOVE MANHATTAN at blue dusk. Quiet deep blue sky top 55 percent, varied distant skyscraper rooftops and city lights below, atmospheric horizon behind, no city directly in foreground. Front-facing scenic vista, not an isometric playable surface. NO foreground parapet, no platforms or floor, no close building, no heroes, enemies, crystals, text or UI. Buildings emerge continuously from city mass below to bottom edge, no floating towers. Restrained amber lit windows contrast with blue violet steel. This is a quiet far parallax backdrop behind crisp steel gameplay ledges. Whole canvas opaque.
```

## Gardiens

Chaque image reprend la feuille bavaroise de même animation comme cible d’édition. Grilles : marche et course 4×4, rotation et attaque 4×2, mort 4×3. Préserver toutes les poses et les ancrages. Prompt commun :

```text
Edit target is the attached sprite sheet. Replace EVERY Bavarian medieval knight with the SAME NEW YORK INDUSTRIAL SECURITY AUTOMATON. Art Deco riveted slate-steel body plates, bronze mechanical joints, enclosed angular helmet with small amber visor, NO plume, NO medieval cloth, no swan. Rectangular chamfered steel SHIELD with bronze geometric sunburst, short straight industrial steel BLADE in same hand. Keep realistic illustrated JumpingJack style. Preserve EXACT pose progression, facing, leg angles, arm angles, blade positions, scale, cell position and floor baseline of EACH original frame. Do not turn walk into repeated standing poses. True alpha TRANSPARENT background (all gaps alpha ZERO), opaque robots, no grey/white/colored wash, no shadows, no glow or colored fringes, no grid or labels. Each robot entirely inside own cell with padding; never merge or rearrange cells.
```

La marche v2 retire le fond pâle et les ombres hors des silhouettes en conservant exactement les seize poses et leur grille.

## Compléments et corrections

Le fond consommé des rues est `new-york-street-v2.png` : uniquement la skyline lointaine, sans façades proches ou voie de métro dans le plan 0,08. La voie continue et ses supports sont assemblés au chargement sur le seul plan 0,24 ; un train apparaît une fois dans le cycle des trois panneaux. Les quatre familles de façades proches occupent le plan 0,48.

### new-york-street-v2.png

```text
Edit target: New York street panorama. Create its DISTANT SKYLINE LAYER ONLY for the slowest 0.08 parallax plane. Preserve the beautiful realistic painted warm late-afternoon palette and the distinctive tall ivory stepped Art Deco destination skyscraper. REMOVE THE ENTIRE foreground elevated railway, its columns, all close brick facades, all shops, large windows, street, trees and rooftop tanks. Replace with a distant subdued Manhattan skyline, buildings smaller and atmospheric, all resting on a continuous darker city mass reaching bottom edge. Sky upper 55 percent; skyline and city lower 45 percent. ONE destination skyscraper at about 70 percent width, its base on same far city mass and top near 28 percent image height; every other tower shorter and varied. No giant near architecture: close streets and railway are separate faster parallax sprites. Wide 3:1 opaque side-elevation scenic panorama, no central perspective road, no foreground platforms, hero/enemies/UI/text. The result must read clearly as far-away city, not a street scene.
```

- Façades : trois immeubles indépendants en élévation frontale sur fond alpha, immeuble de brique avec escaliers de secours, commerce en calcaire avec stores, usine de brique et toit de cuivre ; fondations visibles et éclairage d’après-midi. Pas de ciel, paysage, labels ni grille.
- Registres de tour : atlas opaque 3×1, paroi de service avec portes techniques, grandes fenêtres sur Manhattan au crépuscule, charpente d’acier sombre et lampes ambrées. Bandes hautes/basses compatibles avec raccord par recouvrement, aucun sol ou plateforme dans l’image.
- Accessoires v2 : retirer entièrement fond, grille, lavis et ombres ; conserver les six objets à leur place, leurs dimensions et fondations. Transparence alpha zéro autour et entre leurs éléments.
- Plateformes v2 : retirer le fond brun et ses halos ; conserver les quinze silhouettes, trois colonnes et cinq rangées, leurs dimensions, textures, dessus plats et positions. Aucun lavis hors silhouette.

Les corrections sont réalisées par image_gen, sans détourage Python. Le moteur découpe et redimensionne les ressources pendant le chargement, puis conserve les images finales dans les atlas résidents.
