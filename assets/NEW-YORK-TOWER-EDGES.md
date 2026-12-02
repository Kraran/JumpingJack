# Montants latéraux de la tour — niveau 16

La texture de marbre répétée des deux murs latéraux est remplacée par des montants d’acier gris-bleu, avec un liseré bronze sur la face intérieure. La nouvelle planche `new-york-tower-piers-v1.png` comporte trois variantes de plaques et d’usure. Les ressources précédentes restent conservées.

`tower_edges.py` prépare au chargement un atlas de 228 × 2 688 pixels : trois variantes, chacune dans les deux orientations. La face opaque de 96 pixels correspond exactement à l’épaisseur des murs de collision de 64 unités. Une ombre intérieure de 18 pixels raccorde le montant à la paroi ; elle s’arrête avant les premières plateformes.

Les sections longues de 896 pixels s’enchaînent avec un recouvrement de 64 pixels calculé avant le jeu. Le côté droit reprend le même profil en miroir. Les deux montants suivent les coordonnées absolues du monde à 1,00 ; la paroi derrière eux garde sa parallaxe verticale à 0,24. Les jonctions restent attachées à leurs hauteurs lorsque le joueur monte ou redescend.

Les sols, les plateformes, les limites physiques, les ennemis, les checkpoints et les 96 étapes de la route ne changent pas. Le rendu sélectionne uniquement des régions de l’atlas préchargé, sans créer ni redimensionner d’image pendant le scrolling.

## Contrôle

```powershell
python tools/preview_tower_edges.py --video
python -m unittest discover -s tests -p test_tower_edges.py -v
python tools/verify_new_york.py
```

Les vues avant/après de six hauteurs sont dans `output/tower-edges/`. La vidéo `output/tower-edges/tower-edges-demo.mp4` montre deux courtes ascensions contrôlées, à la base et dans les étages métalliques. Le contrôle GPU de 360 images est dans `output/tower-edges-validation.json`. Réglages, scores et sauvegardes sont temporaires et isolés ; les séquences protègent le héros des ennemis et ne constituent pas une traversée complète de combat.

Les 15 tests ciblés (montants et monde New York) passent. Ils vérifient notamment le déplacement exact du premier plan, y compris à travers les jonctions des variantes, la stabilité lors d’un retour à la même caméra, la couverture des murs physiques et le maintien de l’espace jouable dégagé.

## Prompt de la planche

Production sprite sheet for JumpingJack, richly hand-painted realistic 2D Art Deco Manhattan skyscraper platform game, matching blue-grey riveted steel walls, aged brass and warm amber light. Transparent background. Exactly THREE parallel tall narrow structural steel pilasters in THREE equal columns across a wide canvas about 1536x1536, each column containing one continuous long upright architectural beam. Orthographic FRONT elevation, no perspective convergence, absolutely vertical sides, same uniform silhouette width and height for all three variants. Each pilaster must extend all the way from TOP image boundary to BOTTOM image boundary, no top capital, no base foot, no floating object, because these are vertically tileable shaft sections. Dark desaturated blue-grey gunmetal steel box-girder, broad calm central face with subtle fine metal grain, two thin raised side flanges, restrained bronze edging on the RIGHT inner flange, very small sparse flush rivets and just one low-profile horizontal expansion joint per tall length. Three slightly different plate arrangements / subtle wear, same palette and compatible top/bottom ends so any variant can continue any other variant vertically. Broad central face opaque and solid, no hollow lattice, no holes, no ladders, no lights, no brick or marble, no heavy repeated horizontal bands, no decorations that look like shelves or ledges. Light gently catches the right inner edge, left outer edge darker. Source will be cropped to about 96 native pixels wide by 960 pixels tall as the LEFT boundary of a 1920x1080 game screen; clear massive architectural framing without visual clutter. The right boundary will mirror it. Strong but quiet silhouette, high-quality painterly game material. Transparent empty gutters between all three beams, no checkerboard drawn into the artwork, no background scene, no labels or text.
