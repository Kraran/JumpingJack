# Niveau 10 — Approche progressive du château

Quatre séquences approuvées : soutènements du versant, jardins en terrasse, dépendances puis grande porterie. Maquettes : `output/concepts/level10-hautes-portes-v1/`. Ressources de production créées avec l'outil intégré imagegen ; les prompts exacts et chemins source sont conservés dans `prompts.json`.

- `retaining-wall-v1.png` : mur bas, contreforts, drains et versant porté par la maçonnerie.
- `terrace-garden-v1.png` : balustrade, plantations et pavillon sur un soutènement commun.
- `service-courtyard-v1.png` : écurie, atelier et cour de service avec une assise continue.
- `curtain-wall-v1.png` : courtine à toiture d'ardoise raccordée à la grande porte existante.
- `distant-castle-v1.png` : panorama non répétitif avec un seul château sur sa crête.
- `courtyard-paving-v1.png` : pavés calcaires pour la transition des terres naturelles vers le parvis.

Les quatre architectures ont un vrai canal alpha ; les anciens fichiers sont conservés. Le terrain naturel et les feuilles du 09 sont réutilisés pour la transition depuis la forêt. Le sol calcaire jouable, ses lèvres et les textures des fosses restent inchangés.

`jumpingjack/castle_route_scenery.py` prépare les images et les mélanges au chargement. Les sols des plans 0,24 et 0,48 sont continus, avec un raccord supérieur fondu. Pour les trois constructions intermédiaires, une assise opaque suit tout le contour inférieur de l'image, y compris les angles relevés. Le calcaire se prolonge jusqu'au sol et des pentes latérales rejoignent le terrain commun. Architecture, assise et pavement sont assemblés dans une seule image à 0,48 : le paysage plus lent ne peut plus apparaître sous leurs coins.

La courtine et la porte sont assemblées avec un soubassement et un parvis propres, à vitesse 1 sur les deux axes de caméra. Le pavement sous cette entrée ne dépend plus du plan 0,48 situé derrière. Dimensions et positions de la maçonnerie et du seuil conservées ; les nouvelles assises sont des décors, sans collision.

Les terminaisons inférieures utilisent les trois talus illustrés existants de `bavaria-castle-foundations-v1.png` : rochers calcaires, mousse, herbes et petits restes de maçonnerie. Des paires différentes raccordent chaque construction au terrain, avec des proportions conservées et 512 pixels de marge de chaque côté pour garder les pointes des pentes en entier. Les angles inférieurs de la découpe d'origine sont fondus localement dans ces talus, et l'assise opaque suit le contour de tout l'ensemble. Le parvis se termine par un contour latéral irrégulier et un mélange étendu, sans tranche verticale nette. Tout reste préparé au chargement et solidaire du plan du bâtiment.

Contrôle des terminaisons naturelles : `output/castle-approach-10-natural-edges/final/`. Les 25 tests ciblés passent ; 1 077 points sous les assises restent fixes relativement aux bâtiments sur le rendu GPU. Les neuf vues comparées des niveaux 09, 11 et 12 restent identiques. Ressources et collisions d'origine conservées.

## Eau des deux bouches du soutènement

`jumpingjack/castle_drain_water.py` prépare deux petits atlas de 48 images à partir de l'eau déjà peinte dans le soutènement. Filets descendants, reflets et discrètes éclaboussures sont confinés aux sorties et à leurs rigoles ; grilles, lèvres et pierres restent fixes. Chaque écoulement a son propre déphasage sur une boucle de 1,6 seconde, avec interpolation entre les images. Les positions partagent exactement le plan 0,48 du bâtiment. Aucune ressource nouvelle n'est créée ou transformée pendant le rendu.

L'animation suit le temps interpolé du niveau : pause immobile, reprise et rewind déterministes, aucun état ni champ de sauvegarde ajouté. Les captures GPU et les films de contrôle sont produits par `tools/preview_bavaria_world.py --drain-motion --output output/castle-drain-water/final`. La vidéo rapprochée est un recadrage des captures du jeu, sans agrandissement.

Validation de l'eau : 34 tests ciblés réussis (jeu bavarois, fosses et rivière), dont le changement limité aux deux sorties, la pause, l'interpolation temporelle et la reproduction exacte après retour au même instant. Film de 480 images sur le rendu Direct3D11, aucun nouveau transfert de texture ni création de surface ou transformation pendant le rendu contrôlé ; géométrie, score, vies et énergie conservés. Ruff et `git diff --check` sans erreur.

## Quelques feuilles portées par la brise

Le vent dans les arbres et les grandes plantes a été entièrement retiré. Sapins, chêne, feuillage des jardins, arbre des dépendances et végétation de la courtine utilisent leurs images fixes d'origine. Les assises naturelles et l'eau animée sont conservées.

`jumpingjack/castle_foliage_wind.py` prépare seulement un minuscule atlas de feuilles détachées, en trois teintes mates (olive, vert sec et ocre) et douze orientations. Une ou deux petites feuilles au maximum sont visibles à la fois. Elles dérivent doucement vers la droite en descendant et en tournoyant, puis quittent la scène. Les sources sont espacées le long du parcours et rattachées aux plans 0,24 et 0,48 ; les feuilles lointaines passent derrière les constructions proches. Aucun mouvement ni changement de lumière n'est appliqué aux images des arbres.

Les trajectoires dépendent exclusivement du temps interpolé du niveau : pause, rewind et retour au même instant restent déterministes. Aucun nouvel état de sauvegarde, aucune collision et aucun effet sur la progression. Atlas et orientations préparés au chargement ; aucune création ni transformation d'image pendant le rendu.

Contrôle : `tools/preview_bavaria_world.py --leaves-motion --output output/castle-loose-leaves/final`. Les vidéos montrent trois vues fixes du jeu et leurs recadrages natifs. Les anciens essais de vent restent archivés dans les dossiers `output/castle-foliage-wind*/`.

Validation des feuilles : 37 tests ciblés réussis. L'intégralité du décor est identique pixel par pixel à deux instants lorsque les effets animés (feuilles, eau et désormais éclairage des lanternes) sont masqués ; densité maximale de deux feuilles, parallaxe, pause et retour arrière contrôlés. Film GPU Direct3D11 de 1 152 images sans nouveau transfert de texture ni préparation d'image pendant le rendu. Parcours, score, vies et énergie inchangés. Ruff et `git diff --check` sans erreur.

## Lumières de la porterie

`jumpingjack/castle_gate_lights.py` prépare quatre petits atlas d'émission : deux lanternes sur la façade et deux dans le passage. Halo ambré local, vitres plus lumineuses et petite variation de la flamme, avec des déphasages entre les lampes sur une boucle de 3,2 secondes. L'émission reste toujours allumée et ne touche ni la luminosité globale du château ni la végétation. Le cœur lumineux est limité au polygone des vitres ; la petite lumière diffuse atteint seulement la pierre voisine.

Le scintillement est légèrement renforcé après le premier essai : variation d'intensité plus ample, halo plus présent avec une petite respiration de sa portée et mouvement de flamme plus lisible. La zone maximale éclairée reste identique ; aucun nouvel éclairage global ni extinction des lanternes.

Les lumières sont dessinées en addition après la porterie, avec exactement les mêmes origines et la même caméra à vitesse 1. Les intensités sont préparées dans les pixels RGB pour assurer un comportement identique du mélange additif logiciel et GPU. Aucune création d'image ni transformation pendant le jeu. Animation liée au temps interpolé du niveau, donc pause et rewind déterministes, sans nouvel état de sauvegarde.

## Oiseaux dans le ciel lointain

`jumpingjack/castle_sky_birds.py` prépare un petit atlas de silhouettes bleu-gris, avec deux tailles et seize poses de battement d'ailes. Deux petits duos et un oiseau isolé traversent lentement le panorama, en alternant battements et vol plané. Leur envergure est d'environ 11 à 15 pixels natifs ; ils se distinguent nettement des grands vautours robots ennemis.

Les oiseaux ont désormais leur propre plan à 0,12, entre le panorama à 0,08 et les arbres à 0,24. Leur défilement ne se confond plus avec celui du ciel peint. Le déplacement propre est plus lisible et le premier duo vole en sens contraire de la progression habituelle du héros, pour éviter l'impression de silhouettes fixées à l'écran. Ils sont dessinés avant les arbres, les jardins, les dépendances et la porte, qui les masquent naturellement. Les trajectoires restent dans la bande de ciel et rebouclent hors de tous les cadrages possibles. Aucun acteur ennemi, collision, son ou point de score ajouté. Le temps interpolé du niveau pilote vol et ailes, donc pause et rewind déterministes, sans nouvel état sauvegardé ni création de ressource pendant le rendu.

Contrôle courant : `tools/preview_bavaria_world.py --sky-birds-motion --output output/castle-sky-birds/parallax-in-game`. La vidéo rapprochée est un recadrage natif du jeu, sans agrandissement. Le diagnostic `--bird-parallax-check` montre séparément huit secondes de vol à caméra fixe, puis huit secondes de déplacement de caméra à temps figé pour isoler la parallaxe ; un exemplaire est conservé dans `output/castle-sky-birds/parallax/`.

Validation des oiseaux corrigés : 42 tests ciblés réussis (jeu bavarois, fosses et rivière), dont plan distinct à 0,12, déplacement visible à caméra fixe, mouvement limité au ciel, pause et retour arrière. Une marche protégée sur le premier sol teste aussi le branchement réel du temps de jeu et de la caméra ; elle ne constitue pas un essai d'équilibrage des combats. Diagnostic GPU Direct3D11 de 960 images, sans nouveau transfert de texture ni préparation d'image pendant le rendu. Parcours, score, vies et énergie inchangés ; Ruff et `git diff --check` sans erreur. Les contrôles de décor fixe masquent également les oiseaux, en plus de l'eau, des feuilles détachées et des lanternes.

Contrôle : `tools/preview_bavaria_world.py --gate-lights-motion --output output/castle-gate-lights/final`. Les 39 tests ciblés réussissent, notamment le changement limité aux quatre zones de lueur et le gel en pause. Vidéo GPU Direct3D11 de 480 images sans nouveau transfert de texture. Parcours, score, vies, énergie, eau, feuilles et assises conservés ; Ruff et `git diff --check` sans erreur.
