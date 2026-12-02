# Niveau 13 — eau animée de l’East River

`east_river_water.py` prépare au chargement une bande animée du panorama `new-york-east-river-v1.png`. L’image originale reste intacte : seules les réflexions et les petites crêtes de l’eau sont déformées. La rive, les bâtiments et le pied du pylône sont exclus par un masque fixe avec une marge de sécurité.

L’animation combine de faibles décalages horizontaux par ligne, un léger déplacement vertical des reflets et des traits lumineux peu contrastés. Quarante images forment une boucle de quatre secondes ; le mélange entre deux images successives adoucit le mouvement. Le motif des crêtes avance d’un espacement exact par période pour fermer la boucle.

L’atlas unique mesure 3 328×4 000 pixels (environ 51 Mio RGBA). Il est construit et transféré avant le jeu, sans fichier supplémentaire ni texture créée dans les méthodes de dessin. La bande couvre la course de caméra du niveau sans répétition horizontale et reste dans le plan de parallaxe 0,08. Elle est dessinée après le panorama, avant les bâtiments, fondations et plateformes.

L’horloge est le temps interpolé du niveau, déjà conservé dans les sauvegardes. La pause et ses sous-menus suspendent le temps de simulation ; l’eau garde donc sa phase. Aucun nouveau champ de sauvegarde et aucun changement des collisions, ressources ou règles de jeu.

## Vérification

```powershell
python -m unittest discover -s tests -p test_east_river_water.py -v
python -m unittest discover -s tests -p test_new_york.py -v
python tools/preview_east_river.py --video
```

Les tests comparent les images pour vérifier le mouvement de l’eau, la stabilité de la rive et du pied du pont, la boucle, l’interpolation, le scrolling du panorama, l’absence de chargement/allocation pendant le dessin, et la phase après pause et sauvegarde. La prévisualisation utilise une fenêtre cachée et ne charge aucun réglage, score ou sauvegarde du joueur.

La vidéo `output/east-river-water-demo.mp4` présente deux cadrages fixes : les quais puis le pont. Le rapport GPU est `output/east-river-water-validation.json` ; les captures sont `output/east-river-water-000.png`, `048.png`, `240.png` et `288.png` (avec le même préfixe).

Résultat : cinq tests d’eau et d’horloge, plus les onze tests New York, tous réussis. L’aperçu Direct3D 11 contrôle 480 images sans nouveau transfert de texture ; le mouvement de l’eau et la stabilité du sol sont confirmés par comparaison d’images. Vidéo de huit secondes, 1 920×420 à 60 images/s, sans piste audio.
