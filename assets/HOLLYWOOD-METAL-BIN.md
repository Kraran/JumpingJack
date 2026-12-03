# Hollywood — poubelle métallique cassable

32 poubelles ordinaires de tôle galvanisée équipent les niveaux 17 à 20 : huit par niveau. Elles reprennent la proposition validée, avec un couvercle, des cannelures, de petites poignées et un liseré turquoise usé. Le belvédère final du niveau 20 reste dégagé : aucune poubelle après l’abscisse 13 000.

## Ressources

- `hollywood-metal-bin-v1.png` : source transparente créée avec l’outil intégré image_gen.
- `hollywood-metal-bin-intact-v1.png` : sprite natif 57 × 96 pixels.
- `hollywood-metal-bin-break-v1.png` : atlas 2048 × 960, 40 cellules 256 × 192, animation de 0,8 seconde.
- `audio/hollywood-bin-break-v1.wav` : choc et rebonds métalliques, stéréo 44,1 kHz, 0,55 seconde.

`tools/prepare_hollywood_bin.py` prépare l’ensemble hors du jeu. Le couvercle se détache et tourne indépendamment ; des fragments de tôle et trois petits papiers suivent des trajectoires de chute, puis se posent sur le support. Aucun corps haut ne reste debout après la casse. Les débris sont composés par alpha sur des surfaces séparées : aucun effet translucide n’efface les autres fragments. Leur dispersion reste limitée aux supports étroits.

Le chargement ne lit que les petites ressources finales et les précharge. Le rendu utilise le lecteur d’atlas déjà employé pour les tonnelets et les bornes de presse : aucune découpe, rotation, transformation ou création de texture pendant le dessin. Le bruitage respecte le volume des effets et la spatialisation stéréo existante.

## Mécanique et état de partie

Même gabarit solide de 38 × 64 unités que les autres obstacles, même rayon solaire et même récompense de 10 points à la destruction. Les poubelles se franchissent aussi en sautant sans dépenser d’énergie. Les emplacements figurent dans VASES de `hollywood_levels.py` ; la fabrique et le canal de sauvegarde existants sont réutilisés, avec un type et une sélection de sprites propres à Hollywood.

Seuls les obstacles cassés sont enregistrés avec leur indice stable et leur état. Une liste vide signifie que tous les obstacles du niveau sont intacts ; les sauvegardes actuelles restent lisibles sans migration ni réécriture de disposition. Les destructions persistent après une mort et une reprise au checkpoint, sont séparées entre joueurs en hot seat et sont effacées par un redémarrage du niveau. Au cycle suivant, les nouveaux exemplaires sont intacts ; le score et le cycle suivent les règles existantes.

## Vérification

72 tests réussis couvrent les poubelles, les bornes de presse, les tonnelets, les vases, les sauvegardes, le hot seat, Hollywood et le préchauffage. Ils vérifient aussi le retour au niveau 01, la conservation du score et le rétablissement des poubelles au nouveau cycle.

Les 32 emplacements passent les contrôles d’appui, de hauteur libre, de sauts dans les deux sens et de dégagement des départs, checkpoints et médaillons. Les parcours audités incluent toutes les poubelles intactes : 25 fosses franchissables et quatre médaillons accessibles. Aucun niveau n’est transformé en tour.

La démonstration Direct3D11 contrôle le blocage avant le tir, la casse réelle, le passage ensuite et les débris. Les trois vies sont conservées et aucun transfert de texture supplémentaire n’a lieu. Des captures montrent les quatre niveaux. Le pilote de démonstration est protégé et les ennemis proches sont retirés : ces contrôles valident la géométrie et le rendu, pas l’équilibrage du combat. La vidéo a été décodée entièrement sans erreur.

Outils : `python tools/audit_royal_barrels.py --hollywood --routes`, `python tools/preview_vase.py --native-check --level 17`, `python -m unittest tests.test_hollywood_bin tests.test_city_press tests.test_royal_barrel tests.test_vase tests.test_savegame tests.test_hotseat tests.test_hollywood tests.test_startup`.

Rapports : `output/hollywood-bin-geometry.json`, `output/hollywood-bin-routes.json`, `output/hollywood-bin-validation.json`. Film : `output/hollywood-bin-demo.mp4`. Captures `output/hollywood-bin-level-17.png` à `-20.png`, puis `-game.png`, `-shattering.png`, `-debris.png`.

## Prompt exact de la source

Production transparent sprite for JumpingJack world 5, based faithfully on the attached approved concept board. Recreate ONLY the large intact ordinary metal trash can on the LEFT. ONE conventional upright galvanized-steel garbage can with fitted removable low round lid, one modest flat lid handle, shallow vertical corrugations, rolled rims, small side handles folded close to the body. Silver-grey zinc, subtle oxidation, a few shallow dents, tiny worn turquoise accent along bottom rim exactly like reference. Functional everyday object, no gold trim, no emblems, no logos, no film motifs, no decorations. Preserve the plain familiar silhouette and painterly tangible detailed 2D game art from approved design. Front view for a side-scrolling game with a small visible top plane, flat stable bottom, light from upper left, overall width-to-height near 38:64. Full closed intact can, clean generous margin. No background, floor, cast shadow, platform, particles, trash, second object, label, border or text. TRUE transparent background, crisp clean alpha, portrait asset.
