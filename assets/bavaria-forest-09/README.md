# Niveau 09 — Les Sentiers du Roi

Direction approuvée puis intégrée le 10 décembre 2026. Le titre du niveau reste « Les Sentiers de Bavière ». Les trois maquettes de `output/concepts/level09-sentiers-du-roi-v1/` sont des références artistiques ; les images de `output/forest-09-final/` sont des captures réelles du jeu.

## Progression

Un vieux chêne et un sous-bois de jeunes hêtres et de sapins encadrent le départ. La végétation s'ouvre autour du pont, avec un grand hêtre et le panorama du château visible entre les arbres. La dernière partie présente des affleurements calcaires, une souche et un sapin à silhouette nouvelle ; un chêne existant, de taille contenue, cadre le côté opposé. Les grands groupes ont chacun un emplacement fixe, sans boucle de répétition.

Le château, la vallée et les Alpes conservent leur panorama et leur position géographique. Le pont, ses culées, le décor sculpté de chêne et son eau animée sont conservés sans retouche.

## Ressources

Six PNG préparés avec **image_gen intégré** :

| Fichier | Usage |
| --- | --- |
| `natural-bank-v1.png` | Talus continu de terre, mousse et calcaire, contour naturel transparent. |
| `forest-floor-v1.png` | Surface de terre, petites feuilles et éclats de pierre plats, sans face de falaise. |
| `deep-grove-v1.png` | Sous-bois de hêtres et sapins, avec un tronc couché. |
| `old-oak-v1.png` | Grand chêne d'entrée, branches et racines complètes. |
| `clearing-beech-v1.png` | Hêtre de la clairière du pont. |
| `alpine-outcrop-v1.png` | Calcaire affleurant, souche et sapin enraciné. |

Prompts exacts et sources : `prompts.json` et `floor-prompt.json`. Les fichiers générés originaux et toutes les ressources précédentes sont conservés. Les sapins groupés et le chêne existants de `bavaria-outdoor-props-v1.png` sont chacun réemployés une seule fois à une taille adaptée.

## Plans du sol

`jumpingjack/alpine_forest.py` prépare toute la composition au chargement.

- Panorama à **0,08**, sous-bois et son assise à **0,24**, grands arbres et affleurements avec leur assise à **0,48**.
- Deux terrains continus de même famille minérale, en tuiles de **1 440 pixels** alternées en miroir. Les contours naturels raccordent les sols sans socles isolés. Le plan intermédiaire est légèrement atténué.
- Racines et appuis placés à `y=860` et `y=895` natifs sur leurs plans respectifs ; bord jouable conservé à `y=930`. Les tests vérifient que chaque ligne d'appui dispose d'un terrain opaque.
- Le talus conserve les proportions de sa texture après retrait de la grande marge transparente supérieure. Il n'est pas étiré pour combler les vides. Son intérieur opaque est restauré après filtrage en préservant les contours fins des herbes.
- Une surface peu profonde de terre et de feuilles rejoint le bord du parcours. Elle est préparée à une échelle uniforme, avec un grain plus petit au loin, et un fondu arrière de **24 pixels**. Cela évite de montrer une seconde face de falaise au-dessus du sol jouable.
- Les textures et raccords suivent des coordonnées absolues ; revenir en arrière retrouve les mêmes images. Tous les découpages, tailles, opacités et assemblages de ressources sont préparés en amont.

## Couloir du torrent

Un talus continu ne doit pas remplir les arches du pont. Les deux plans sont donc dégagés **sous `y=930`, à l'intérieur des coordonnées réelles du pont** `(3940…5650)` en unités du jeu. Ce découpage suit le pont à la vitesse du terrain jouable, tandis que les racines et la berge située au-dessus restent solidaires de leur propre parallaxe. Il s'agit uniquement de rectangles de dessin sur les textures existantes : aucune surface ni masque n'est créé dans le rendu.

Les sols demeurent continus derrière les cinq fosses hors de ce couloir. Le parcours, les collisions, les checkpoints, les ennemis, les tonnelets, les vies, l'énergie et les sauvegardes ne sont pas modifiés.

## Vérification

55 tests ciblés réussis : Bavière, eau du pont, tonnelets, bords de fosses, préparation au démarrage et chargement d'images. Après le dernier contrôle de largeur des tuiles, les trois tests spécifiques de la forêt ont été relancés avec succès. Ils vérifient les repères uniques, les appuis opaques, la couverture du terrain, le dégagement exact du torrent sur toute la caméra, la réversibilité et l'absence de préparation de ressources dans le rendu.

```powershell
.venv-build/Scripts/python.exe tools/preview_bavaria_world.py --forest-only --output output/forest-09-final --bridge-motion
```

L'outil existant a été étendu avec des réglages, sauvegardes et scores temporaires. Contrôle Direct3D 11 : **18 vues, 360 images de rendu contrôlées**, dont les cinq fosses et les deux approches du pont ; panoramique complet aller-retour ; **360 images de vidéo** du pont et de l'eau avec mouvement de caméra. Aucun nouveau transfert de texture dans ces scènes. Géométrie, score, vies et énergie conservés.

`preservation.json` compare la version locale d'avant cette modification à la version intégrée : neuf vues des niveaux 10 à 12 identiques pixel par pixel, ainsi que le pont, l'atlas d'eau, le sol jouable et sa bordure du 09. La référence locale, qui inclut les raffinements précédents du château, est conservée dans `output/forest-09-validation/baseline-bavaria-art.py`.

Captures, vidéo et rapports dans `output/forest-09-final/` : `highlights.jpg`, `contact-sheet.jpg`, `bridge-and-banks.mp4`, `verification.json` et `preservation.json`. Les contrôles portent sur le rendu et la préservation des parcours ; ils ne constituent pas une validation d'équilibrage des combats.
