# Capitaine Jenny

Chaque joueur choisit Jack ou Jenny après ses initiales. Le choix reste associé à la partie dans la sauvegarde. Les anciennes sauvegardes utilisent Jack.

Le jeu charge les 156 poses de `jenny-v1.png` à leur résolution de rendu. La grille contient 12 colonnes de cellules transparentes de 120 × 120 pixels, lues de gauche à droite puis de haut en bas. Chaque entrée de `jenny-v1.json` donne l’indice de départ à partir de zéro, le nombre de poses et la position horizontale du pivot en pixels. Le pivot vertical vaut 115. La course, le saut et le vol plané laissent davantage de place à gauche pour la cape.

`HeroAnimator` applique les mêmes états et durées aux deux personnages. Les poses `stairs_turn` et `stairs_climb` servent aux sorties du temple et du château. Le portrait du sélecteur utilise `jenny-menu-v1.png`. Les dimensions visuelles de Jenny ne modifient ni les collisions ni la trajectoire du rayon solaire.

## Animations de mort

Chaque planche `jenny-*-death-v1.png` contient 16 poses sur une grille de 4 × 4. Le point d’appui vertical est à 150 pixels. Le pivot horizontal est à 72 pixels, sauf pour le crocodile terrestre (208) et l’attaque aquatique (128). Les deux orientations et les 64 images intermédiaires de chaque séquence sont préparées au chargement.

Les contacts électriques partagent la planche du scarabée. La foudre de Zeus la recolore en or. Les flammes normales et celles d’Hadès suivent le contour de Jenny. Les lames, l’épée, le laser et les puits disposent chacun de leur propre planche. Si Jenny tombe dans l’eau après avoir perdu une vie, sa dernière pose d’électrocution s’enfonce sous la surface sans déclencher le crocodile.

## Cris

Le script `python tools/prepare_jenny_screams.py` produit les trois variantes vocales à partir des masters WAV de Jack. Il ajuste la hauteur et les résonances de chaque voix en conservant la durée d’origine. Il génère aussi les versions de la chute et des flammes avec l’écho des souterrains. La préparation utilise NumPy et la version de FFmpeg fournie avec imageio-ffmpeg avec le filtre Rubber Band.

Les attaques du crocodile sur terre et dans l’eau utilisent le même cri. Le jeu sélectionne la voix du personnage actif au moment où le son se déclenche. Les bruitages sans voix restent communs aux deux personnages.
