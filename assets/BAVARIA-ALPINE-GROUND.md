# Sol alpin du niveau 09

`bavaria-alpine-ground-v1.png` est la nouvelle matière opaque, générée avec imagegen et conservée sans écraser la planche initiale `bavaria-materials-v1.png`.

Le sentier de gravier clair forme une seule bande mince au-dessus d’une coupe de calcaire gris-brun aux masses plus larges. La mousse reste discrète. Le sol jouable, les culées du pont et les contours des fosses partagent cette matière ; leurs strates commencent à la même hauteur. Les roches profondes sont moins contrastées que la surface de marche.

`alpine_ground.py` prépare une tuile de 1 440 × 240 pixels natifs et adoucit sa jonction horizontale au chargement. Le rebord supérieur de 32 pixels provient de la même tuile. `bavaria_art.py` conserve la phase du matériau par rapport à chaque support et aux déplacements de caméra ; les bandes de fond sont abaissées, teintées et fondues sur leurs huit premiers pixels pour éviter un deuxième faux sol. Le fondu s’achève au pied des socles des arbres, qui se déplacent avec leur plan aux rapports 0,24 et 0,48. Le sol et les bords de fosses restent à 1,00.

Le pont conserve son emplacement et son eau animée. Sa réalisation actuelle reprend la proposition pierre et chêne sculpté, documentée dans `BAVARIA-STONE-OAK-BRIDGE.md` ; ses culées restent raccordées à ce sol alpin. Les géométries, collisions, ennemis et points de reprise ne changent pas. Toutes les découpes, mises à l’échelle, transitions et textures sont préparées avant le jeu.

## Reproduction

```powershell
python tools/preview_bavaria_ground.py --native-check
python -m unittest discover -s tests -p test_bavaria.py -v
python -m unittest discover -s tests -p test_bridge_water.py -v
python -m unittest discover -s tests -p test_pit_rims.py -v
```

Les vues avant/après sont dans `output/level09-ground/`. Le rapport `output/level09-ground-validation.json` contrôle six cadrages, les deux raccords du pont, les fosses, 540 images GPU et l’ancrage exact du sol lors d’un déplacement de caméra. Les réglages, scores et sauvegardes de cette prévisualisation sont temporaires et isolés.

Validation finale : 23 tests ciblés réussis (Bavière, eau du pont et bords de fosses). Les 540 images Direct3D 11 n’enregistrent ni décès ni nouveau transfert de texture ; la comparaison après un déplacement de caméra confirme l’ancrage du matériau au sol.

## Prompt de la ressource

Create a production game texture asset for JumpingJack, a richly painted realistic 2D side-scrolling adventure set in Bavarian alpine forests. Wide rectangular seamless horizontal terrain cross-section texture, width about 2048 and height about 512 (4:1). Entire image is fully opaque material, no scene, no text, no border, no props. A single perfectly horizontal walkable top edge at image y=0. Top 12 percent: one clear compact grey-beige gravel and weathered limestone footpath viewed at a shallow side angle, subtle warm cream highlight at its very top, sparse tiny moss flecks, never thick green grass. Remaining 88 percent: one coherent vertical cut face of naturally fractured alpine limestone, medium grey taupe and earth umber, large calm interlocking irregular stone masses with horizontal geological bedding and a few dark thin cracks, subtle amber light above, darker earth in lower recesses. Rock detail readable and restrained, not noisy crumpled photographic rock, no cobblestone grid, no stacked repeating strips, no giant boulders sticking above the flat top edge. Make rock color match weathered medieval stone arch bridge in a lush alpine landscape. Natural painted sharp material rendering, detailed but quiet, not pixel art or cartoon. Left and right boundaries must tile seamlessly with same colors and horizontal strata at matching heights. No shadows that reveal a single huge repeated motif, varied rock shapes across width. This is a ground-front texture for lower 150 native pixels of a 1920x1080 game; distinguish thin traversable top from vertical cliff face clearly.
