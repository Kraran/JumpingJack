# Guide du jeu : menus, options et sauvegardes

## Jouer

Au lancement normal, le film d’introduction est suivi de **La Fresque solaire**, qui raconte la transformation du capitaine Jack Johnson en Captain Solar. Le récit reste affiché le temps de le lire ; une touche, un clic ou un bouton permet de rejoindre le menu. F12 conserve sa fonction de capture. Depuis le menu principal ou la pause, **Aide → Histoire**, le premier onglet, permet de relire ce récit dans **Le Journal de bord**. Les deux écrans suivent la langue choisie et ne font pas avancer la partie.

La tour égyptienne du niveau 04 alterne désormais son mur d'origine et quatre compositions supplémentaires : reliefs royaux, niches à statues, scarabée ailé et ouvertures étoilées. Les panneaux se succèdent avec des raccords précalculés et conservent le défilement différentiel. [Ressources et fonctionnement](../assets/TOWER-BACKGROUNDS.md).

Le premier plan du niveau 02 utilise un sable doré à rides fines, dont les motifs suivent les pentes. De petits éclats minéraux partiellement enfouis enrichissent le pied des rochers. Le matériau reste solidaire du sol pendant le défilement ; le profil des dunes et les collisions sont conservés. [Texture et préparation](../assets/DESERT-SAND.md) · aperçu : `python tools/preview_desert_sand.py`.

Sur le menu principal, taper **INVI** sans valider lance une partie avec protection contre les ennemis et leurs tirs ; les chutes restent mortelles. **IN01** à **IN20** combinent cette protection avec le démarrage direct au niveau indiqué : par exemple **IN14** démarre au niveau 14 avec l’invincibilité active. **LV02** à **LV20** restent disponibles pour choisir un niveau sans invincibilité. Tout code saisi affiche **CHEAT : code** sur le HUD et exclut la partie des High Scores. Cet état est conservé pendant les changements de niveau, les reprises et les sauvegardes, séparément pour chaque joueur en hot seat. Une nouvelle partie normale retire le code ; les anciennes sauvegardes sans cet indicateur restent compatibles.

**BOS1** à **BOS5** sont les accès directs aux boss des mondes 1 à 5, à taper sur le même menu sans appuyer sur Entrée. **BOS1** ouvre l’arène de Sobek (niveau 04), **BOS2** celle d’Arès (08), **BOS3** celle de Lohengrin, le Cygne déchu (12), **BOS4** celle de M-16, le Colosse de fer (16), et **BOS5** celle de Pyroclaste, le Titan des braises (20), avec l’introduction et les vies habituelles, sans invincibilité. Les codes BOS suivent les mêmes règles de HUD, sauvegarde, hot seat et exclusion des High Scores que les autres codes.


Les bords des fosses présentent des cassures, des strates et de fines fissures adaptées au grès, au marbre ou à la roche locale. Quatre variantes par matériau restent ancrées au sol pendant le défilement, y compris sur les terrasses de hauteurs différentes. Ce relief est visuel : les limites de saut, collisions, checkpoints et références de sauvegarde restent identiques. Les contours sont précalculés dans un atlas GPU unique ; `python tools/preview_pit_rims.py --video` exporte des vues avant/après et un aperçu rapproché dans `output/pit-rims-*`.

L’**Atlas d’explorateur** trace les voyages Gizeh → Athènes, Athènes → Neuschwanstein, Neuschwanstein → New York et New York → Hollywood, puis zoome sur la destination. La séquence de 6,5 secondes suit le bilan du niveau 04, 08, 12 ou 16 ; Entrée, Espace, Échap, A, Start ou un clic permettent de la passer. Le titre et le cadre restent fixes, et les repères sont ancrés aux coordonnées géographiques. La musique reste au volume réduit des bilans. Les cinq destinations sont représentées et jouables. [Ressources, projection et animation](../assets/world-map/README.md).

Après **12 secondes sans entrée** dans le menu principal ou ses sous-menus de démarrage, le mode démonstration joue automatiquement une séquence aléatoire pendant **12 secondes**, puis en choisit une autre. Le tirage couvre **25 possibilités : les 20 niveaux des cinq mondes et les 5 boss**, ces derniers démarrant directement dans leur arène. Chaque nouveau tirage exclut seulement la séquence précédente : 24 possibilités, avec retour A → B → A autorisé. Le pilote se déplace, prépare ses sauts avec la physique du héros et vise les ennemis avec le rayon solaire ; les arènes utilisent un pilote adapté aux gardes, aux plateformes et aux éclats renouvelables. Une touche, une action de manette, un clic, la molette ou un mouvement de souris revient au menu ; cette première entrée est consommée. La démonstration utilise un parcours indépendant et n’enregistre aucun score ni aucune sauvegarde. Elle ne se déclenche **jamais dans la pause ni dans ses sous-menus**, ni pendant une saisie d’initiales ou un passage de main entre joueurs.

L’entrée et la sortie de la démonstration utilisent un **fondu au noir de 0,4 seconde, suivi de 0,4 seconde de réapparition**. Entre deux séquences, ces durées passent à **0,2 seconde chacune**. La musique et les effets suivent le fondu, sans relancer la musique ni changer les réglages. Le retour conserve la sélection du menu ; les commandes restent consommées jusqu’à leur relâchement. Le voile noir est préparé avant son affichage, sans capture ni transformation d’image pendant le jeu. Vérification : `python tools/preview_attract_fades.py --gpu`.

Le menu **À propos** présente le jeu et son auteur, Franck Fornasari (Kraran), dans le décor de Jumping Jack. Le portrait à droite ouvre le profil GitHub ; **Dépôt GitHub** ouvre le dépôt du jeu. Le portrait est aussi accessible au clavier et à la manette, puis Entrée/A active le lien. Échap/B ou **Retour** revient au menu principal.

Après **Jouer**, choisissez **Un joueur** ou **Deux joueurs à tour de rôle**. À deux, chaque joueur conserve son propre score, ses trois vies, ses niveaux et ses points de reprise. Une vie perdue passe la main à l’autre joueur ; un écran indique le prochain joueur et attend sa confirmation. Le HUD affiche **JOUEUR 1** ou **JOUEUR 2**. Un joueur éliminé laisse l’autre poursuivre, puis un bilan compare les deux scores.

Tous les contrôles restent disponibles à chaque tour : deux joueurs au clavier, deux manettes, clavier et manette, ou une seule manette à se passer. Aucune affectation n’est nécessaire. Les sauvegardes conservent les deux parcours ; **Recommencer** remet les deux joueurs à zéro. Chacun peut enregistrer ses initiales dans les High Score à la fin de son parcours.

Double-cliquer sur **Lancer.bat**, puis choisir **Jouer** dans le menu. Au premier lancement, le jeu démarre en **plein écran Full HD 1 920 × 1 080 sur l’écran principal** ; les lancements suivants reprennent le réglage d’affichage choisi. F11 permet de revenir en fenêtre. Pour démarrer directement en fenêtre : `python -m jumpingjack --windowed`.

Python 3.10 à 3.13 et Pygame 2.6.1 sont nécessaires. Version vérifiée : Python 3.13 sur Windows. Depuis un terminal :

```powershell
git clone https://github.com/Kraran/JumpingJack.git
cd JumpingJack
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m jumpingjack
```

Si Python et les dépendances sont déjà installés, `python -m jumpingjack` ou **Lancer.bat** suffisent. Le lanceur utilise automatiquement l’environnement `.venv` ; s’il manque, ou s’il a été créé avec une version de Python trop récente pour Pygame (3.14 et plus), il le recrée avec Python 3.10 à 3.13 et installe les dépendances. Pour les scripts de prévisualisation vidéo, installer aussi les dépendances optionnelles avec `python -m pip install -r tools/requirements-dev.txt`.

### Chargement au démarrage

La jauge solaire prépare un champ d'intensité commun à ses deux palettes et les flammes réutilisent leurs calculs de turbulence pour les seize poses du héros. Cette préparation conserve le préchargement complet avant le menu. Le préchauffage hors écran restaure ensuite le bezel du menu (ou le choix manuel) avant de présenter l'image suivante. Mesure isolée : `python tools/benchmark_loading.py output/chargement-mesure.json` ; ajouter `--fullscreen` pour vérifier le plein écran.

Un écran Full HD s’affiche dès l’ouverture de la fenêtre, avant les décors et animations. La barre suit les étapes réelles de préparation : niveaux, héros, ennemis, collectibles, menus, sons, transfert des textures et préchauffage du rendu. Les textures sont envoyées par lots avec une mise à jour de la progression entre les lots. Le menu arrive quand le rendu est prêt, sans délai artificiel. Échap ou la fermeture de la fenêtre permet de quitter pendant le chargement ; les touches saisies pendant cette phase ne lancent pas une partie.

Le mode de test sans écran conserve les étapes mais n’affiche aucune image de chargement. Les textures et images de cet écran sont libérées après démarrage. [Aperçu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/loading-hero.png), régénérable avec `python tools/preview_loading.py --native-check` ; le rapport `output/loading-validation.json` vérifie que le menu apparaît sans avoir fait avancer la simulation.

### Menu et configuration

Le menu d’accueil propose **Jouer**, **Configuration**, **Charger une partie**, **High Score** et **Quitter**, sur le décor égyptien avec le héros en grand. Utiliser **↑ / ↓ et Entrée / Espace**, le **stick ou la croix et A**, ou la souris pour sélectionner une ligne. Le stick répète la navigation après un court délai ; la croix haut ne valide jamais une option. **Échap ou B** revient à l’écran précédent, reprend depuis la pause ou sélectionne **Quitter** depuis l’accueil. Start valide à l’accueil et reprend depuis la pause. Un appui de validation reste consommé jusqu’au relâchement des commandes, pour éviter un saut involontaire en entrant dans la partie.

Dans la pause, **Recommencer** relance une partie au niveau 01 avec le score et la progression remis à zéro, sans supprimer les sauvegardes ni modifier les réglages. **Quitter** et **Recommencer** demandent un maintien de **0,8 seconde** sur Entrée/Espace, A ou le bouton gauche de la souris. Une jauge dorée indique la progression, comme dans [Fluvial Strike](https://github.com/Kraran/FluvialStrike/blob/main/Prototype/flight_menu.gd). Un relâchement, un changement de sélection, une déconnexion de manette ou une perte de focus annule le maintien. Les autres actions restent immédiates.

### High Score

Les **15 meilleurs scores locaux** sont conservés dans `data/highscores.json`, dans le dossier du jeu,
avec les trois initiales et le niveau atteint. Le fichier personnel est exclu de Git.
Après un **Game Over**, valider le bilan propose
la saisie des initiales si le score entre au classement. Les victoires de niveau
continuent normalement vers le niveau suivant.

- **Clavier :** taper directement trois lettres A–Z, puis **Entrée** ; **Retour arrière**
  corrige la lettre précédente. Les flèches permettent également de choisir les lettres.
- **Manette :** **↑ / ↓** change la lettre, **← / →** choisit sa position, **A** avance
  et valide sur la troisième lettre, **Start** enregistre ; **B** recule d'une lettre
  ou ignore l'inscription depuis la première position. Le stick demande un retour
  au repos entre les changements, comme dans Fluvial Strike.
- **Souris :** cliquer une lettre pour la sélectionner, puis **Enregistrer** ou **Ignorer**.

Le classement s'ouvre après l'enregistrement et met le nouveau score en surbrillance.
**Retour** revient au bilan ; on peut ensuite recommencer. La page **High Score** du
menu principal permet de consulter le classement à tout moment. La musique garde
le volume réduit des bilans pendant la saisie et le classement de fin de partie.

L'écriture du fichier est atomique ; en cas d'échec, la saisie reste ouverte pour
réessayer. Les anciennes sauvegardes restent compatibles. Une partie chargée conserve
son identité afin de ne pas ajouter plusieurs fois le même résultat ; un meilleur
résultat de cette même partie remplace son ancien score. Les tests sans écran utilisent
un classement en mémoire, sauf chemin explicite vers un fichier temporaire.

`python tools/preview_high_scores.py --gpu` vérifie les deux écrans et la relecture
du classement dans un dossier temporaire, avec des scores d'exemple uniquement.

Le curseur est masqué pendant la partie et sur les bilans. Dans les menus, seul un mouvement réel de la souris le fait apparaître ; il disparaît après **trois secondes sans mouvement**, même si la partie est en pause. Un clic ou une commande clavier/manette ne prolonge pas ce délai.

La configuration indique le **mode réel** (plein écran ou fenêtre) et la **résolution de la fenêtre ou du bureau**, plus la résolution de rendu lorsqu’elle diffère. Elle permet de choisir **plein écran ou fenêtre**, d’activer ou couper la **synchro verticale (VSync)**, les **effets sonores** et les **vibrations de manette**, et d’afficher un **compteur FPS discret** pendant le jeu. La VSync est activée par défaut. Si le système ne peut pas l’appliquer tout de suite, le jeu le signale et utilise une cadence logicielle, ou l’applique au prochain changement d’affichage. Entrée, A, un clic ou ← / → change une option ; maintenir gauche ou droite à la manette ne répète pas les changements d’affichage. Les préférences sont enregistrées immédiatement et de façon atomique dans `data/settings.json`, dans le dossier du jeu ; ce fichier personnel est exclu de Git. Un fichier absent ou invalide utilise les valeurs par défaut. Le mode de test sans écran ne lit ni n’écrit ces préférences, sauf chemin explicitement fourni.

**Configuration → Commandes** permet de réaffecter les 20 actions dans trois onglets : **Jeu**, **Menus** et **Raccourcis**. Sélectionnez une case clavier ou manette puis appuyez sur la commande souhaitée. Les boutons, croix, directions des deux sticks et gâchettes sont pris en charge, y compris les manettes utilisées via le repli joystick. **Ajouter une commande** conserve les alternatives existantes ; **Effacer cette case** libère une affectation. Un conflit propose d’échanger les affectations (ou de transférer une commande ajoutée), avec annulation sélectionnée par défaut. Échap annule une capture clavier ; **Attribuer Échap** permet de choisir cette touche. Une capture expire après dix secondes et ne lance pas l’attract mode. L’éditeur garde sa navigation de secours par flèches, Entrée/Échap et A/B, indépendamment des affectations modifiées.

**Rétablir les commandes par défaut** restaure le clavier et la manette après confirmation, en conservant les autres réglages et la partie. Les commandes sont communes aux joueurs, enregistrées dans les préférences et reflétées dans l’aide. Les sauvegardes de parties conservent leur format. Aperçus et contrôle GPU : `python tools/preview_controls.py --gpu`.

L’indication **MANETTE CONNECTÉE** apparaît sous le héros du menu d’accueil. En cours de partie, une déconnexion, une perte détectée à la lecture ou la disparition d’une manette met immédiatement le jeu en pause et annule les actions en attente. À la reconnexion, le message de déconnexion disparaît et la pause reste active ; reprendre avec un nouvel appui sur A, Start ou Entrée. Un bouton maintenu pendant la reconnexion est consommé. La réouverture du même périphérique SDL ou une manette nouvellement détectée mais pas encore prête ne déclenche pas de fausse déconnexion. Jouer uniquement au clavier sans manette ne déclenche pas de pause.

La pause propose **Reprendre**, **Configuration**, **Charger une partie**, **Recommencer**, **Menu principal**, **Aide** et **Quitter**. Le chargement ouvre les cinq cases et demande confirmation avant de remplacer la partie ; Annuler est sélectionné par défaut et Retour revient à la pause. La configuration ouverte depuis la pause conserve la partie figée ; revenir puis reprendre conserve les vies, les médaillons et les ennemis éliminés. Revenir au menu principal puis choisir Jouer lance une nouvelle partie. **R / View** conserve son rôle de redémarrage du niveau depuis le jeu ou la pause. F3 garde l’affichage technique de diagnostic, indépendant du petit compteur FPS.

### Langues

**Configuration → Langue** ouvre une grille de **20 langues**, chacune précédée d’un petit drapeau et affichée dans son écriture native : français, anglais, allemand, espagnol, italien, portugais, néerlandais, polonais, tchèque, roumain, hongrois, turc, suédois, danois, norvégien (bokmål), finnois, islandais, russe, bulgare et serbe. Les trois dernières utilisent le cyrillique. Les drapeaux sont dessinés dans un atlas préchargé et ne dépendent pas des emojis Windows.

Utiliser les flèches ou le stick, A / Entrée ou un clic pour choisir. La ligne Langue de la configuration permet aussi de parcourir les langues avec ← / →. Le changement s’applique immédiatement aux menus, commandes, messages, HUD et résumés des sauvegardes. La langue est conservée dans `data/settings.json` et s’applique au prochain écran de chargement. Elle ne modifie ni la partie ni les fichiers de sauvegarde. Au premier démarrage, la langue d’affichage du système est détectée avant l’écran de chargement. Une traduction disponible est sélectionnée automatiquement ; sinon, le jeu utilise l’anglais. Les variantes régionales sont reconnues (par exemple fr-CA et pt-BR), et le norvégien no est associé au bokmål nb. Ce premier choix est enregistré : une langue déjà sélectionnée dans les options reste prioritaire. Un ancien fichier sans langue bénéficie de cette détection en conservant ses autres réglages ; une langue enregistrée mais indisponible revient à l’anglais.

Les textes sont stockés hors du rendu dans `localization.py` (catalogues complets, libellés et résumés dynamiques). Les polices prennent en charge les caractères latins et cyrilliques, et une police DejaVu fournie avec le jeu complète les glyphes manquants (flèches comprises) ; les longs libellés sont ajustés à leur espace. Un changement de langue remplace les textures de texte puis les préchauffe pendant le menu pour préserver la fluidité en jeu. Les diagnostics techniques F3 restent destinés au développement.

[Sélecteur de langue](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/languages-fr.png) · [Configuration en russe](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/language-settings-ru.png), régénérables avec `python tools/preview_languages.py --native-check`. Cette vérification utilise des préférences et sauvegardes temporaires.

### Sauvegarder et charger une partie

La sauvegarde est proposée uniquement dans le **bilan de fin de niveau**, après le boss lorsqu’il y en a un. Choisir **Sauvegarder**, puis l’un des **cinq emplacements**. Le bilan résume les vies, objets ramassés, ennemis vaincus, morts, durée et points. Une case occupée demande confirmation avant remplacement ; **Annuler** est sélectionné par défaut. Le bouton **Continuer** lance la suite. Les écrans acceptent clavier, souris et manette ; Échap / B revient à l’écran précédent.

Une nouvelle sauvegarde reprend au **début du niveau suivant**, avec le score, les vies, l’énergie, les médaillons et le cycle conservés, sans doubler les bonus. Les transitions entre mondes sont préservées. Les anciennes cases restent chargeables. En hot seat, les deux parcours indépendants sont enregistrés ensemble. Le jeu reste figé dans les menus et le bouton de validation est consommé avant de reprendre les commandes. [Fonctionnement détaillé](level-results.md).

Les fichiers personnels `data/saves/slot-1.json` à `data/saves/slot-5.json` sont exclus de Git. Ils sont versionnés, validés avant chargement et remplacés atomiquement après écriture complète ; un échec conserve la sauvegarde précédente. Les cases vides, endommagées ou incompatibles sont signalées sans lancer de partie. Les tests sans écran utilisent des cases en mémoire, sauf dossier explicitement fourni.

[Aperçu des cinq cases](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/savegame-load.png) · [Démonstration animée](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/savegame-demo.mp4), régénérable avec `python tools/preview_savegame.py --native-check`. Cette démonstration utilise exclusivement un dossier temporaire.

![Menu de démarrage](images/readme/menu-title.png)

[Aperçu des menus et des réglages](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/menu-demo.mp4), régénérable avec `python tools/preview_menu.py --native-check`. La vérification GPU couvre aussi l’aller-retour plein écran/fenêtre, l’ouverture de la configuration depuis la pause et le retour au jeu, sans nouveau transfert de texture pendant le rendu. Le cache GPU garde jusqu’à 4096 textures pour conserver les poses des personnages, les textes des menus et les ressources des douze niveaux préchargés.

| Touche | Action |
| --- | --- |
| Flèches gauche / droite, Q / D ou A / D | Courir ; diriger le héros en l’air |
| Espace, flèche haut, Z ou W | Grand saut depuis le sol |
| Appuyer de nouveau en l’air | Couper l’élan vertical / freiner la chute |
| Maintenir le saut en descente | Planer lentement |
| Échap | Pause / reprise ; sélectionner Quitter depuis l’accueil |
| R | Recommencer le niveau |
| F11 | Plein écran / fenêtre |
| F12 | Capture PNG de l’écran, bezel compris, dans le dossier `data/captures/` du jeu |
| F3 | FPS, cadence P95, écran, VSync et rapports des trois plans |
| M | Activer / couper les effets sonores |
| F | Tirer le rayon solaire |
| Bas ou S maintenu | S’accroupir ; F tire plus bas dans cette position |

**F12** fonctionne pendant le jeu, les animations et dans tous les menus. L’image enregistrée comprend toute la sortie affichée, avec le bezel éventuel. Le dossier `data/captures/` est créé automatiquement à la première capture ; les fichiers PNG portent un nom horodaté et ne remplacent jamais une capture précédente. Un bref message confirme l’enregistrement ou signale un échec d’écriture. L’encodage PNG s’effectue en arrière-plan et les captures restent locales, exclues de Git.

Une manette reconnue par SDL (Xbox, PlayStation, Switch Pro et la plupart des manettes génériques) peut être branchée avant ou pendant la partie. Le stick gauche et la croix se combinent avec le clavier. Le bouton du bas suit le nom SDL **A** : A sur Xbox, Croix sur PlayStation.

| Manette | Action |
| --- | --- |
| Stick gauche, croix gauche / droite | Courir ; diriger le héros en l’air |
| A ou croix haut | Grand saut ; un nouvel appui freine en l’air |
| Stick ou croix vers le bas + nouvel appui sur le saut | Poser la main et descendre à travers une plateforme |
| Maintenir A ou la croix haut en descente | Planer lentement |
| Start (Options) | Démarrer, pause / reprise, rejouer |
| A sur l’accueil, la pause ou l’écran final | Démarrer, reprendre ou rejouer |
| View / Back (Share, Create) | Recommencer le niveau |
| RB (R1) | Activer / couper les effets sonores |
| Gâchette droite RT (R2) ou B (Cercle sur PlayStation) | Tirer le rayon solaire |
| Stick ou croix vers le bas maintenu | S’accroupir ; RT / B tire plus bas dans cette position |

Une manette absente de la base SDL utilise la disposition Xbox habituelle : axe horizontal 0, croix, bouton 0 pour le saut, 7 ou 9 pour Start, 6 ou 8 pour View, 5 pour le son. La zone morte du stick est de 28 %. Maintenir le saut ne relance pas un saut à l’atterrissage.

### Vibrations

Les manettes compatibles reçoivent une impulsion de **170 ms à la réception d’une grande chute** (réception lourde dès 280 unités), avec une intensité de 55 % sur le moteur grave et 25 % sur le moteur aigu. La mort du héros, par chute ou contact avec un ennemi, déclenche une vibration plus forte : **400 ms à 100 % sur les deux moteurs**. La mort prend la priorité si elle coïncide avec une réception lourde. Les petites et moyennes réceptions ainsi que les arrivées en planant ne vibrent pas. Un choc de tête sous une plateforme déclenche une impulsion de 110 ms (35 % grave, 60 % aigu), indépendante du son ; les chocs latéraux ne vibrent pas. La vibration de mort reste prioritaire en cas de simultanéité.

Les vibrations s’arrêtent à la pause, à la perte de focus, lors d’un redémarrage, d’un débranchement ou de la fermeture du jeu. Elles sont indépendantes du réglage du son. Une manette sans vibrations continue de fonctionner normalement. Les valeurs sont réglables dans `RUMBLE_EFFECTS` de `gamepad.py`. API : [Pygame Controller.rumble](https://www.pygame.org/docs/ref/sdl2_controller.html#pygame._sdl2.controller.Controller.rumble) et [Joystick.rumble](https://www.pygame.org/docs/ref/joystick.html#pygame.joystick.Joystick.rumble).

Les plateformes sont solides sur toutes leurs faces. Un choc de tête sous une plateforme produit un son métallique « bong » et une brève vibration de 110 ms (35 % grave, 60 % aigu). Les chocs latéraux sont silencieux et ne vibrent pas. Un choc de tête, ou un choc latéral pendant le vol plané, annule immédiatement le planage et force la chute normale ; maintenir, relâcher ou réappuyer sur le saut ne permet pas de planer ni de freiner en l’air avant le prochain atterrissage. Un même contact ne répète pas le son ni la vibration en boucle. Depuis une plateforme, maintenir le stick gauche ou la croix vers le bas puis appuyer sur le saut déclenche une descente volontaire. Au clavier : flèche bas ou S + saut. Le héros fléchit les genoux et pose une main pendant 0,18 seconde, puis passe vers le bas ; le geste complet compte douze poses sur 0,36 seconde. Le déplacement horizontal reprend dès le départ vers le bas. Seule la plateforme quittée est traversée, jusqu’à ce que le corps soit entièrement dégagé, pas les supports inférieurs ni le sol. Maintenir la combinaison ne fait pas traverser plusieurs plateformes successives et ne déclenche pas automatiquement le vol plané ; relâcher puis réappuyer sur le saut permet de freiner ou planer. Les réceptions et vibrations suivent ensuite la hauteur réellement descendue. La descente volontaire est indisponible sur le sol et pendant la récupération d’une réception lourde.

## Cadres d’écran

Les écrans larges peuvent afficher un décor fixe dans les marges via **Configuration → Cadre d’écran** : **Aucun**, **Automatique**, **Or d’Horus**, **Marbre et lauriers**, **Pierre et chêne**, **Empire Art déco**, **Âge d’or** ou **Éclipse solaire**. Le choix est appliqué immédiatement et mémorisé dans les préférences. Le mode automatique, proposé par défaut, utilise le cadre égyptien aux niveaux **01 à 04**, le cadre grec aux niveaux **05 à 08**, **Pierre et chêne aux niveaux 09 à 12**, **Empire Art déco aux niveaux 13 à 16**, puis **Âge d’or aux niveaux 17 à 20**. Les menus de démarrage et l’Atlas conservent Éclipse solaire. La sélection fonctionne au clavier, à la manette et à la souris, depuis l’accueil comme depuis la pause.

Les images du cadre conservent leurs proportions : elles couvrent chaque marge par recadrage, en gardant le bord proche du jeu. Elles ne suivent pas le scrolling. Le cadre couvre aussi les éventuelles marges horizontales ; lorsque l’image du jeu remplit déjà l’écran, il reste invisible. La zone de jeu et sa mise à l’échelle entière restent identiques, ainsi que les coordonnées de souris. Les trois atlas sont dans `assets/bezels/`, et `python tools/verify_bezels.py` vérifie le rendu GPU, le recadrage, les coordonnées et l’enregistrement du choix avec des données temporaires.
