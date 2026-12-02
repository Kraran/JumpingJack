# Variantes d'oliviers grecs

Création avec l'outil intégré image_gen, transparence demandée et conservée.
Référence de style : `greece-near-v1.png`, arbre original à gauche.
Les fichiers générés sont conservés sans modification ; recadrage, mise à l'échelle
proportionnelle et composition des décors sont réalisés une seule fois au chargement.

## Olivier à couronne large — greece-olive-broad-v1.png

Use case: stylized-concept. Asset type: transparent high-resolution scenic prop for the existing ancient Greek side-scrolling game JumpingJack. Input image is STYLE REFERENCE ONLY: its LEFT olive tree establishes the realistic hand-painted rendering, muted silvery olive-green leaves, richly sculpted aged brown bark and warm golden light from upper left. Create ONE entirely NEW beautiful ancient Mediterranean olive tree, fully isolated on true transparent alpha. Variant: a broad low domed irregular canopy with airy gaps, thick hollow deeply gnarled trunk splitting into two powerful twisted boughs, several visible roots, distinctly different silhouette from the leaning reference tree. Complete tree and foliage entirely within frame, generous 5% transparent margin. Side-view orthographic scenic elevation; root baseline horizontal, ground seen only as a narrow footing of small pale limestone rocks and sparse Mediterranean grasses. Include one modest weathered fragment of broken Greek marble at the roots, no other architecture. Realistic cinematic richly detailed painted game art, sharp readable foliage and trunk texture, same lighting and palette as the reference, no stylized cartoon. Square image, canopy slightly wider than height, not a poster. No statue, no standing columns, no scenery backdrop, no horizon, no sky, no text, no drop shadow outside the footing, no glow, no solid background. This is a separate new asset, not an edit of the original panorama.

## Olivier élancé — greece-olive-wind-v1.png

Use case: stylized-concept. Asset type: transparent scenic tree prop for JumpingJack's ancient Greek world. The input panorama is STYLE REFERENCE ONLY; match the richly detailed realistic painted LEFT olive tree, its silvery olive-green foliage, warm upper-left golden sun and aged bark. Create ONE NEW full mature Mediterranean olive tree with a distinctly TALLER, OPEN, WIND-SCULPTED SILHOUETTE: slender ancient spiraling trunk leaning gently to the RIGHT, three gracefully curving boughs, asymmetrical separated airy clusters of small olive leaves, visible negative-space gaps between crowns. A beautiful substantial healthy ancient tree, not a skinny sapling, not a dead tree. Its crown should be narrower and higher than a broad umbrella olive. Complex knotted wood, pale silvery leaves on lit edges, cooler dark olive inner leaves, exposed roots planted on a narrow level footing of small pale limestone rocks and a few sparse grasses, one small broken ancient Greek marble fragment near roots. Side-view orthographic scenic elevation for a parallax backdrop, no perspective road. Whole tree fully visible with generous 6% clear transparent margin on all four sides; square canvas, detailed sharp game art. True alpha transparent background, natural internal leaf gaps. No statue, no standing columns, no sky or horizon, no environment, no ground slab, no text, no halo, no cast shadow outside the roots. Match reference artistry and warm muted colors, no cartoon styling. Separate new asset, not an edit of the panorama.

## Vérification

`python tools/preview_greek_olives.py --gpu` capture les trois décors à caméra
fixée, puis vérifie un aller-retour de défilement et l'absence de nouveaux transferts
de textures. Résultats : `output/greek-olive-validation.json`.
Les captures `output/greek-olive-1-in-game.png` à `output/greek-olive-3-in-game.png`
montrent les variantes au même emplacement du plan proche.
