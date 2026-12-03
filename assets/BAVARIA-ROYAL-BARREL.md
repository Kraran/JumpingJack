# Tonnelet royal — monde 3

33 tonnelets sont placés dans les niveaux 09 à 12 : 8 / 8 / 9 / 8. Ils reprennent le gabarit solide de 38 × 64 unités, le rayon solaire, les 10 points à la casse et la persistance entre les vies des obstacles existants. Ils peuvent aussi être franchis en sautant sans consommer d’énergie. L’animation de 40 images en 0,8 seconde sépare les douelles et les cerclages, avec de la sciure ; les débris terminent au niveau du support. Leur dispersion reste contenue sur les plateformes les plus étroites. Un craquement de bois stéréo suit le volume des effets et le placement sonore existant.

## Ressources

- `bavaria-royal-barrel-v1.png` : source transparente créée par l’outil intégré image_gen à partir de la planche validée.
- `bavaria-royal-barrel-intact-v1.png` : sprite natif 57 × 96 pixels.
- `bavaria-royal-barrel-break-v1.png` : atlas précompilé 2048 × 960 pixels, 40 cellules de 256 × 192.
- `audio/royal-barrel-break-v1.wav` : bruitage de casse préparé, stéréo 44,1 kHz.

`tools/prepare_royal_barrel.py` prépare les dimensions natives, les fragments, leurs rotations, l’atlas et le son hors du jeu. Au chargement, seules les ressources finales sont lues et préchargées ; le dessin ne crée ni image ni texture et ne transforme aucun fragment.

## Placement et sauvegardes

Les positions sont définies dans `bavaria_levels.py` et `bavaria_tower.py` via VASES, champ déjà prévu pour les obstacles cassables. `royal_barrel.create_obstacles` centralise leur création pour le jeu et sa validation de sauvegarde. Le nom interne historique `vases` est conservé ; le rendu bavarois sélectionne les tonnelets.

Pour les tonnelets, seules les modifications (indice stable et état cassé) sont enregistrées : une collection vide signifie que tous les obstacles définis par le niveau sont intacts. Les sauvegardes actuelles avec une collection vide continuent donc à fonctionner sans réécriture ni migration de disposition. Les positions sont déterminées par le niveau, jamais par la sauvegarde. Chaque joueur en hot seat conserve son propre état. Recommencer le niveau les rétablit.

## Vérifications

Correction de la casse : la sciure est maintenant composée sur un calque transparent séparé, puis superposée aux fragments. Dessiner ses cercles directement sur les fragments remplaçait leur alpha et ouvrait une bande transparente dans le bois. Un test vérifie que la sciure n’efface aucun pixel opaque, y compris à la fin du fondu. Atlas régénéré ; démonstration corrigée : `output/royal-barrel-dust-fix-demo.mp4`.

- 58 tests réussis : tonnelets, vases, sauvegardes, hot seat, Bavière et préchauffage.
- Les 33 emplacements ont un appui complet, la place de se tenir dessus, des sauts possibles dans les deux sens, et des distances contrôlées des départs, checkpoints et médaillons.
- Audits avec tous les tonnelets intacts : 20 fosses franchissables, 4 médaillons accessibles et 96 étapes d’ascension validées, sans contact avec les lames.
- Démonstration native Direct3D11 : collision avant tir, destruction au rayon, passage après casse, trois vies conservées, aucun transfert de texture supplémentaire. Le pilote de démonstration est protégé et ses ennemis proches sont retirés : ce n’est pas une preuve d’équilibrage des combats.
- Le contrôle des emplacements réels, en lecture seule, ne trouve aucun emplacement rempli ; aucun fichier de sauvegarde n’est modifié. Les états intacts et cassés sont couverts par les tests de sauvegarde et hot seat. Rapport `output/royal-barrels-save-check.json`.

Commandes : `python tools/audit_royal_barrels.py --routes`, `python tools/preview_vase.py --native-check --level 9`, `python -m unittest tests.test_royal_barrel tests.test_vase tests.test_savegame tests.test_hotseat tests.test_bavaria tests.test_startup`.

Rapports : `output/royal-barrels-geometry.json`, `output/royal-barrels-routes.json`, `output/royal-barrel-validation.json`. Captures dans `output/royal-barrel-level-09.png` à `-12.png` ; film `output/royal-barrel-demo.mp4`.

## Prompt de création de la source

Production game prop, derived from the approved reference concept board. Extract/recreate ONLY the large intact TONNELET ROYAL barrel seen on the LEFT of the board, faithfully matching its design, not the board. ONE upright sealed narrow oak barrel, width-to-height about 38:64. Warm honey-brown sculpted oak staves, gently convex sides, flat stable bottom, slightly visible wooden lid, two dark midnight-blue iron hoops with small warm brass rivets. A small dark-blue shield with a golden swan centered on the front, shallow oak-leaf carvings above and below. Same painterly detailed tangible 2D side-scrolling game art as the board, light upper left, crisp recognizable shape, no extra ornament. Keep entire barrel in frame with clean margin. No platform, no ground, NO cast shadow, no backdrop, no dust, no splinters, no lettering, no borders, no other objects, no second barrel. TRUE transparent background. Barrel is fully intact, front-facing with very slight top view, baseline horizontal. Maintain exactly the visual identity of approved main barrel. High resolution portrait asset.
