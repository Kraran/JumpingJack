# Niveau 07 — Les Galeries du marbre

Une progression fixe remplace le retour périodique du même groupe colonne–linteau–amphore : **vestibule d'origine → salle des offrandes → galerie des Muses → salle d'Hélios**.

## Ressources

- [offerings-v1.png](offerings-v1.png) : procession sculptée, offrandes en niches rectangulaires, boucliers et céramiques reculées dans le mur ; lumière chaude étroite à gauche.
- [muses-v1.png](muses-v1.png) : statues drapées, rouleau, lyre et banc de marbre ; éclairage plus doux et plus frais.
- [helios-v1.png](helios-v1.png) : Hélios et disque solaire sculpté, exèdres latérales, lumière dorée sous une ouverture de toiture.
- [prompts.json](prompts.json) : instructions de l'outil intégré **imagegen**, avec capture réelle du niveau et décor original comme références.

Les trois nouveaux panneaux sont opaques et comportent leur plafond, leurs piers de jonction et leur soubassement. Ils ne contiennent ni HUD, ni héros, ni plateformes jouables, ni ennemis ou objets à ramasser. Les images et ressources d'origine sont conservées.

La marge d'ombre extérieure de 7 pixels natifs à gauche d'Hélios est retirée pendant la préparation pour que la jonction commence directement sur la pierre du pilier.

## Assemblage

`jumpingjack/greek_gallery.py` prépare tous les panneaux et textures pendant le chargement. Les salles occupent le plan intermédiaire à **0,24**, aux abscisses natives **0 / 1640 / 3400 / 5040**, et se recouvrent derrière leurs piers de pierre. Le recouvrement préserve les deux boucliers de la salle des offrandes. L'entrée reprend les pixels du décor existant. Une seule grande colonne est conservée à l'entrée sur le plan proche **0,48**, avec un soubassement continu qui demeure visible à travers les fosses. Seuls les matériaux du soubassement sont répétés ; ni les salles ni les grands objets ne bouclent. Le panorama d'origine reste sur son plan lointain **0,08** derrière les murs.

Positions et arrondis sont absolus, indépendants du sens de déplacement, du joueur ou du cycle. Aucun chargement, découpage ou redimensionnement de ressource ne se produit pendant le dessin. Les plateformes, le plafond de collision, les fosses, les piques, les ennemis, les objets, les checkpoints, les récompenses et les sauvegardes sont conservés.

## Vérification

Les faisceaux des ouvertures sont animés par `jumpingjack/gallery_sunlight.py` : trois poses préparées au chargement font varier la direction de la partie basse de chaque faisceau, avec des filets lumineux et des poussières déterministes plus visibles. Boucle de 8 secondes ; départ fixe au plafond, amplitude de 180 pixels natifs à la base avant atténuation. Ils suivent le plan des salles à 0,24, sont coupés aux recouvrements et précèdent le plan proche et les éléments jouables. Le temps interpolé de simulation fige l'effet en pause et permet le retour arrière, sans état supplémentaire à sauvegarder. Prévisualisation dédiée : `python tools/preview_greek_world.py --native-check --sunlight-motion --output output/gallery-sunlight-motion-v2`.

Version initiale vérifiée : 17 tests grecs réussis ; boucle Direct3D11 de 720 images, retour identique à 12 secondes et zone extérieure à l'effet inchangée. Le contrôle complémentaire des 21 vues et du défilement dans les deux sens confirme zéro transfert supplémentaire de texture, géométrie et compteurs inchangés. Cette première version ne modulait que l'intensité ; elle a été remplacée par le balancement visible décrit ci-dessus.

Version avec balancement : test ciblé boucle/pause/absence de préparation tardive réussi ; 480 images Direct3D11 sur 8 secondes, boucle identique, zéro transfert supplémentaire de texture et géométrie inchangée. Rapport et vidéo dans `output/gallery-sunlight-motion-v2/`.

`python tools/preview_greek_world.py --native-check --scenery-only --level 7 --output output/greek-gallery-07-review` utilise le rendu réel et des fichiers de joueur temporaires. Il capture les vues régulières, les neuf fosses et les trois jonctions de salles, puis parcourt toute la caméra dans les deux sens en interdisant les chargements et transformations pendant le rendu. Il vérifie les transferts de textures, la géométrie et les compteurs. Ces contrôles portent sur le décor et le rendu, sans prétendre valider l'équilibrage des combats.

Résultats : 46 tests ciblés réussis (`test_greece`, `test_rendering`, `test_startup`, `test_image_loading`), puis 16 tests grecs après ajustement des jonctions et les deux tests de couverture après la dernière retouche du bord d'Hélios. Vérification finale Direct3D11 : **21 captures**, aucun transfert supplémentaire de texture pendant le défilement, géométrie et compteurs inchangés. Ruff et `git diff --check` réussis. Les captures réelles et le rapport se trouvent dans `output/greek-gallery-07-review/`.
