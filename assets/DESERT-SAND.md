# Sable du niveau 02

L'ombre de contact du héros (`dune_shadow.py`) est projetée colonne par colonne sur le profil exact du sable. Elle épouse les montées, descentes et crêtes, et se coupe à la limite des berges. Son dégradé est préchargé sur GPU ; aucune image n'est créée pendant le dessin. Les supports plats conservent leur ombre habituelle.

`DuneDrifts` complète les soulèvements aériens par de rares glissements à l'intérieur de la surface visible des dunes : grains, lueurs et voiles discrets se déplacent sur les rides à plus de 14 unités sous la crête. Une séquence dure 2,6 secondes, au plus toutes les 36 secondes par point, avec un décalage par rapport aux bourrasques au-dessus du sol. Les atlas sont précalculés et découpés selon le profil du sable. Même horloge de niveau, pause, sauvegardes et ancrage au sol ; aucune modification des collisions. Aperçu : `python tools/preview_sand_gusts.py --interior`.

De rares soulèvements de sable (`sand_gusts.py`) durent 1,9 seconde et reviennent au plus toutes les 28 secondes par point. Les points sont espacés le long des dunes sèches, hors de la rivière et des rochers. Les grains suivent la hauteur réelle du sable et dérivent au ras du sol. Chaque séquence possède son atlas GPU préchargé, avec interpolation entre poses ; aucun calcul de particules ou chargement de texture n'est effectué pendant le dessin. L'horloge interpolée du niveau assure l'arrêt en pause et la reprise des sauvegardes sans nouveau champ. Aperçu : `python tools/preview_sand_gusts.py`.

Direction validée : proposition A (sable fin sculpté par le vent), avec les touches minérales de C près des affleurements. Les maquettes sont conservées dans `output/concepts/desert-sand/`.

`desert-sand-wind-v2.png` est une texture opaque générée avec l'outil intégré `image_gen`. L'ancienne ressource `desert-sand-v1.png` est conservée. La nouvelle texture reste à sa résolution native, sans l'ancien écrasement vertical à 210 pixels.

`DesertArt.sand_patch()` prépare le matériau en coordonnées absolues du monde et infléchit ses motifs selon le profil des dunes. Les répétitions alternent leur sens pour raccorder exactement les pixels des bords de la texture. Les portions de terrain et les congères au pied des rochers utilisent le même échantillonnage. De minuscules fragments partiellement enfouis sont dessinés au chargement près des affleurements existants, sur une grille mondiale déterministe, sans ajouter de collisions. Le contour éclairé reprend la couleur locale du sable. L'estompage sous l'eau est conservé.

Les surfaces préparées sont préchargées sur GPU ; le dessin du terrain ne transforme aucune texture et suit la caméra du sol à vitesse 1. La géométrie, le mouvement du héros et les données des sauvegardes sont inchangés.

Vérification : `python tools/preview_desert_sand.py` produit trois captures, une vidéo et `output/desert-sand-v2-validation.json`. Les tests `test_dunes.py` et `test_desert.py` couvrent notamment les hauteurs de collision, les berges, la rivière et les reprises.
