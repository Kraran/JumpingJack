# Borne de presse Art déco — monde 4

32 bornes, huit par niveau de 13 à 16, reprennent la planche validée : métal bleu pétrole, laiton, vitre et journal ivoire. Même obstacle solide de 38 × 64 unités que les autres cassables ; franchissable par un saut sans dépenser d’énergie. Le rayon solaire libère le passage et attribue 10 points par borne.

## Ressources

- `new-york-press-box-v1.png` : source transparente créée avec l’outil intégré image_gen.
- `new-york-press-box-intact-v1.png` : sprite natif 57 × 96 pixels.
- `new-york-press-box-break-v1.png` : atlas 2048 × 960, 40 cellules 256 × 192, animation de 0,8 seconde.
- `audio/city-press-break-v1.wav` : choc de métal, verre et papier, stéréo 44,1 kHz, 0,48 seconde.

`tools/prepare_city_press.py` prépare hors jeu les panneaux, les éclats de verre et les feuilles qui ondulent, se replient puis retombent. Les fragments sont composés par alpha sur des surfaces séparées : pas de bande transparente creusée par un effet. Tous les débris terminent sur le support ; leur dispersion reste contenue sur les plateformes étroites. En jeu, seules les images finales préchargées sont dessinées, sans découpage, rotation, redimensionnement ou création de texture. Le bruitage suit le volume des effets et la spatialisation existante.

## Niveaux et sauvegardes

Positions définies par VASES dans `new_york_levels.py` et `new_york_tower.py`. `CityPress` reprend la physique des vases ; `CityPressSprites` réutilise le lecteur d’atlas du tonnelet. La fabrique d’obstacles existante crée les objets régionaux ; `Game.obstacle_sprites` sélectionne leur apparence. Les premiers mondes et les tonnelets bavarois conservent leurs ressources.

Seules les bornes cassées sont enregistrées avec leur indice stable et leur état, comme les tonnelets. Une collection vide représente toutes les bornes intactes : les sauvegardes actuelles restent lisibles sans migration ni réécriture de disposition. Les destructions persistent entre les vies et les checkpoints, restent indépendantes entre joueurs en hot seat et sont rétablies en recommençant le niveau.

## Vérifications

57 tests ciblés couvrent les bornes, les tonnelets, les vases, les sauvegardes, le hot seat, New York et le préchauffage. Après correction d’une attente de test (un rayon dégagé peut atteindre une seconde borne), les six tests propres aux bornes ont été rejoués avec succès.

Audit des 32 emplacements : appui complet, place pour se tenir dessus, sauts dans les deux sens, départs et checkpoints dégagés. Parcours avec toutes les bornes intactes : 20 fosses, quatre médaillons et 96 étapes de la tour validées ; aucune lame touchée pendant l’ascension auditée. Les positions sont ajustées pour préserver ces accès.

Démonstration native Direct3D11 : blocage avant le tir, casse réelle, passage après le tir, trois vies conservées, zéro transfert de texture supplémentaire. Le pilote est protégé et ses ennemis proches sont retirés ; cela vérifie la géométrie et le rendu, pas l’équilibrage du combat. La vidéo livrée passe le décodage complet.

Commandes : `python tools/audit_royal_barrels.py --city --routes`, `python tools/preview_vase.py --native-check --level 13`, `python -m unittest tests.test_city_press tests.test_royal_barrel tests.test_vase tests.test_savegame tests.test_hotseat tests.test_new_york tests.test_startup`.

Rapports : `output/city-press-geometry.json`, `output/city-press-routes.json`, `output/city-press-validation.json`. Film : `output/city-press-demo.mp4`. Captures : `output/city-press-level-13.png` à `-16.png`, `-game.png`, `-shattering.png` et `-debris.png`.

## Prompt exact de la source

Production transparent sprite for JumpingJack world 4, based faithfully on the approved attached concept board. Recreate ONLY the large intact BORNE DE PRESSE on the left: ONE small freestanding narrow vertical Art Deco newspaper dispenser. Midnight petrol-blue enamel steel body, restrained bronze/gold edges and geometric fan crest on its stepped FLAT top, slightly worn paint, a large front glass window containing one cream newspaper with a simple dark Manhattan skyline illustration and abstract illegible grey print lines, a small stack of folded newspapers at bottom of window. Lower plain rectangular blue metal access panel with brass corner rivets. Stable flat base, no projecting feet. Entire prop visible, frontal side-scrolling camera with only minimal top plane, width-to-height close to 38:64. Preserve the exact silhouette and design language of the approved dispenser, painterly tangible detailed 2D game art, upper-left lighting. No platform, no wall, no floor, NO cast shadow, no background, no labels or readable text, no second object, no framing, no particles. TRUE TRANSPARENT BACKGROUND, clean alpha edges, full object with margin, portrait asset.
