# Jumping Jack — Les sables d’Horus

Version actuelle : **0.9.0**. Le numéro est défini dans `version.py` et affiché au **chargement** et dans **À propos**.

Cette version réunit les cinq mondes et leurs cinq boss, l’aide illustrée, les commandes configurables et les transitions du mode démonstration. [Nouveautés](CHANGELOG.md) · [Contrôles de publication](RELEASE-0.9.0.md).

L’entrée **Aide**, accessible depuis le menu principal et la pause, présente cinq rubriques : commandes, énergie et vies, boss, score illustré par les sprites du jeu, puis parties et cycles. La lecture suspend la simulation et ne déclenche pas la démonstration automatique. Les miniatures et les pages sont préparées au chargement.

Le chargement présente les cinq mondes, puis une introduction vidéo de 21 secondes précède le menu. Un clic, une touche ou un bouton de manette permet de la passer. Elle respecte le volume de musique et n’est pas rejouée en revenant au menu. [Ressources et fonctionnement](assets/intro/README.md).

L'équilibrage prévoit **cinq mondes de quatre niveaux**. Les vingt niveaux disposent de poursuites et de délais d’attaque progressifs, jusqu’à la cible finale d’Hollywood. Les paramètres, l'audit des franchissements et les règles de conservation des sauvegardes sont détaillés dans [BALANCING.md](BALANCING.md).

Après le niveau 20, la même partie reprend au niveau 01 : les ennemis et leurs tirs vont à **×2 au deuxième cycle, ×3 au troisième**, et ainsi de suite. **Tous les gains de score suivent aussi ce multiplicateur**, y compris les objets, ennemis, médaillons et bonus de fin de niveau : barème du cycle 1 × numéro du cycle. Les points déjà acquis, les vies restantes et les codes sont conservés ; le numéro de cycle apparaît sur le HUD et suit les sauvegardes ainsi que chaque joueur en hot seat. Le Game Over reste définitif. [Règles des cycles](CAMPAIGN-CYCLES.md).

Jeu de plateforme développé en Python / Pygame. Le déplacement s’inspire du grand saut et du contrôle aérien de Mighty Bomb Jack ; la caméra amortie et le défilement continu recherchent la souplesse de Hollow Knight. Le jeu propose sa propre physique, sans prétendre reproduire exactement celle des références.

![Le héros dans le désert égyptien](docs/images/readme/hero-animation-game.png)

## Monde 3 — Les Cimes du Roi

Les niveaux **09 à 12** traversent les sentiers alpins de Bavière, la route des hautes portes, les salles royales puis l’intérieur d’une tour verticale. Neuschwanstein est visible de loin au 09 ; l’entrée du château termine le 10. Les chevaliers automates portent une armure d’acier et un bouclier au cygne, avec les comportements de poursuite et d’attaque existants. Le sommet du 12 mène désormais à l’Atlas vers New York.

Les niveaux **13 à 16** traversent les quais de l’East River et le pont de Brooklyn, les rues sous le métro aérien, le hall d’un gratte-ciel Art déco puis son ascension verticale jusqu’au toit. Acier riveté, pierre et bronze donnent leurs matières aux plateformes ; les gardiens industriels conservent les comportements existants. Le niveau 16 mène désormais à l’Atlas vers Hollywood. Les sauvegardes, checkpoints, deux parcours en hot seat et High Scores couvrent les vingt niveaux. Essai : `python main.py --windowed --play --level 13`. Codes `LV13` à `LV16`. [Réalisation et vérifications](NEW-YORK-WORLD.md) · [Ressources et prompts](assets/NEW-YORK-WORLD-PROMPTS.md).

Essai direct : `python main.py --windowed --play --level 9`. Les codes du menu `LV09`, `LV10`, `LV11` et `LV12` sont disponibles. Les décors utilisent les plans 0,08 / 0,24 / 0,48, trois variantes par plan et des fondations solidaires de leur architecture. [Réalisation et vérifications](BAVARIA-WORLD.md) · [Ressources et prompts](assets/BAVARIA-WORLD-PROMPTS.md).

## Monde 5 — Hollywood

Les niveaux **17 à 20** traversent le boulevard des premières, les décors extérieurs des studios, un grand plateau de tournage, puis les collines et l’enseigne Hollywood au couchant. Marquises en laiton et turquoise, praticables en bois et passerelles bleu pétrole suivent les planches validées. Le 20 clôt chaque cycle par une traversée horizontale en terrasses et un belvédère, avec un bilan des cinq mondes avant le retour au 01 au cycle suivant. Essai : python main.py --windowed --play --level 17 ; codes **LV17–LV20** et **IN17–IN20**. [Réalisation et limites de vérification](HOLLYWOOD-WORLD.md) · [Ressources et prompts](assets/HOLLYWOOD-WORLD-PROMPTS.md).

## Jouer

La tour égyptienne du niveau 04 alterne désormais son mur d'origine et quatre compositions supplémentaires : reliefs royaux, niches à statues, scarabée ailé et ouvertures étoilées. Les panneaux se succèdent avec des raccords précalculés et conservent le défilement différentiel. [Ressources et fonctionnement](assets/TOWER-BACKGROUNDS.md).

Le premier plan du niveau 02 utilise un sable doré à rides fines, dont les motifs suivent les pentes. De petits éclats minéraux partiellement enfouis enrichissent le pied des rochers. Le matériau reste solidaire du sol pendant le défilement ; le profil des dunes et les collisions sont conservés. [Texture et préparation](assets/DESERT-SAND.md) · aperçu : `python tools/preview_desert_sand.py`.

Sur le menu principal, taper **INVI** sans valider lance une partie avec protection contre les ennemis et leurs tirs ; les chutes restent mortelles. **IN01** à **IN20** combinent cette protection avec le démarrage direct au niveau indiqué : par exemple **IN14** démarre au niveau 14 avec l’invincibilité active. **LV02** à **LV20** restent disponibles pour choisir un niveau sans invincibilité. Tout code saisi affiche **CHEAT : code** sur le HUD et exclut la partie des High Scores. Cet état est conservé pendant les changements de niveau, les reprises et les sauvegardes, séparément pour chaque joueur en hot seat. Une nouvelle partie normale retire le code ; les anciennes sauvegardes sans cet indicateur restent compatibles.

**BOS1** à **BOS5** sont les accès directs aux boss des mondes 1 à 5, à taper sur le même menu sans appuyer sur Entrée. **BOS1** ouvre l’arène de Sobek (niveau 04), **BOS2** celle d’Arès (08), **BOS3** celle de Lohengrin, le Cygne déchu (12), **BOS4** celle de M-16, le Colosse de fer (16), et **BOS5** celle de Pyroclaste, le Titan des braises (20), avec l’introduction et les vies habituelles, sans invincibilité. Les codes BOS suivent les mêmes règles de HUD, sauvegarde, hot seat et exclusion des High Scores que les autres codes.


Les bords des fosses présentent des cassures, des strates et de fines fissures adaptées au grès, au marbre ou à la roche locale. Quatre variantes par matériau restent ancrées au sol pendant le défilement, y compris sur les terrasses de hauteurs différentes. Ce relief est visuel : les limites de saut, collisions, checkpoints et références de sauvegarde restent identiques. Les contours sont précalculés dans un atlas GPU unique ; `python tools/preview_pit_rims.py --video` exporte des vues avant/après et un aperçu rapproché dans `output/pit-rims-*`.

L’**Atlas d’explorateur** trace les voyages Gizeh → Athènes, Athènes → Neuschwanstein, Neuschwanstein → New York et New York → Hollywood, puis zoome sur la destination. La séquence de 6,5 secondes suit le bilan du niveau 04, 08, 12 ou 16 ; Entrée, Espace, Échap, A, Start ou un clic permettent de la passer. Le titre et le cadre restent fixes, et les repères sont ancrés aux coordonnées géographiques. La musique reste au volume réduit des bilans. Les cinq destinations sont représentées et jouables. [Ressources, projection et animation](assets/world-map/README.md).

Après **12 secondes sans entrée** dans le menu principal ou ses sous-menus de démarrage, le mode démonstration joue automatiquement une séquence aléatoire pendant **12 secondes**, puis en choisit une autre. Le tirage couvre **25 possibilités : les 20 niveaux des cinq mondes et les 5 boss**, ces derniers démarrant directement dans leur arène. Chaque nouveau tirage exclut seulement la séquence précédente : 24 possibilités, avec retour A → B → A autorisé. Le pilote se déplace, prépare ses sauts avec la physique du héros et vise les ennemis avec le rayon solaire ; les arènes utilisent un pilote adapté aux gardes, aux plateformes et aux éclats renouvelables. Une touche, une action de manette, un clic, la molette ou un mouvement de souris revient au menu ; cette première entrée est consommée. La démonstration utilise un parcours indépendant et n’enregistre aucun score ni aucune sauvegarde. Elle ne se déclenche **jamais dans la pause ni dans ses sous-menus**, ni pendant une saisie d’initiales ou un passage de main entre joueurs.

L’entrée et la sortie de la démonstration utilisent un **fondu au noir de 0,4 seconde, suivi de 0,4 seconde de réapparition**. Entre deux séquences, ces durées passent à **0,2 seconde chacune**. La musique et les effets suivent le fondu, sans relancer la musique ni changer les réglages. Le retour conserve la sélection du menu ; les commandes restent consommées jusqu’à leur relâchement. Le voile noir est préparé avant son affichage, sans capture ni transformation d’image pendant le jeu. Vérification : `python tools/preview_attract_fades.py --gpu`.

Le menu **À propos** présente le jeu et son auteur, Franck Fornasari (Kraran), dans le décor de Jumping Jack. Le portrait à droite ouvre le profil GitHub ; **Dépôt GitHub** ouvre le dépôt du jeu. Le portrait est aussi accessible au clavier et à la manette, puis Entrée/A active le lien. Échap/B ou **Retour** revient au menu principal.

Après **Jouer**, choisissez **Un joueur** ou **Deux joueurs à tour de rôle**. À deux, chaque joueur conserve son propre score, ses trois vies, ses niveaux et ses points de reprise. Une vie perdue passe la main à l’autre joueur ; un écran indique le prochain joueur et attend sa confirmation. Le HUD affiche **JOUEUR 1** ou **JOUEUR 2**. Un joueur éliminé laisse l’autre poursuivre, puis un bilan compare les deux scores.

Tous les contrôles restent disponibles à chaque tour : deux joueurs au clavier, deux manettes, clavier et manette, ou une seule manette à se passer. Aucune affectation n’est nécessaire. Les sauvegardes conservent les deux parcours ; **Recommencer** remet les deux joueurs à zéro. Chacun peut enregistrer ses initiales dans les High Score à la fin de son parcours.

Double-cliquer sur **Lancer.bat**, puis choisir **Jouer** dans le menu. Au premier lancement, le jeu démarre en **plein écran Full HD 1 920 × 1 080 sur l’écran principal** ; les lancements suivants reprennent le réglage d’affichage choisi. F11 permet de revenir en fenêtre. Pour démarrer directement en fenêtre : `python main.py --windowed`.

Python 3.10 ou ultérieur et Pygame 2.6.1 sont nécessaires. Version vérifiée : Python 3.13 sur Windows. Depuis un terminal :

```powershell
git clone https://github.com/Kraran/JumpingJack.git
cd JumpingJack
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

Si Python et les dépendances sont déjà installés, `python main.py` ou **Lancer.bat** suffisent. Le lanceur utilise automatiquement l’environnement `.venv` s’il existe. Pour les scripts de prévisualisation vidéo, installer aussi les dépendances optionnelles avec `python -m pip install -r requirements-dev.txt`.

### Chargement au démarrage

La jauge solaire prépare un champ d'intensité commun à ses deux palettes et les flammes réutilisent leurs calculs de turbulence pour les seize poses du héros. Cette préparation conserve le préchargement complet avant le menu. Le préchauffage hors écran restaure ensuite le bezel du menu (ou le choix manuel) avant de présenter l'image suivante. Mesure isolée : `python tools/benchmark_loading.py output/chargement-mesure.json` ; ajouter `--fullscreen` pour vérifier le plein écran.

Un écran Full HD s’affiche dès l’ouverture de la fenêtre, avant les décors et animations. La barre suit les étapes réelles de préparation : niveaux, héros, ennemis, collectibles, menus, sons, transfert des textures et préchauffage du rendu. Les textures sont envoyées par lots avec une mise à jour de la progression entre les lots. Le menu arrive quand le rendu est prêt, sans délai artificiel. Échap ou la fermeture de la fenêtre permet de quitter pendant le chargement ; les touches saisies pendant cette phase ne lancent pas une partie.

Le mode de test sans écran conserve les étapes mais n’affiche aucune image de chargement. Les textures et images de cet écran sont libérées après démarrage. [Aperçu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/loading-hero.png), régénérable avec `python preview_loading.py --native-check` ; le rapport `output/loading-validation.json` vérifie que le menu apparaît sans avoir fait avancer la simulation.

### Menu et configuration

Le menu d’accueil propose **Jouer**, **Configuration**, **Charger une partie**, **High Score** et **Quitter**, sur le décor égyptien avec le héros en grand. Utiliser **↑ / ↓ et Entrée / Espace**, le **stick ou la croix et A**, ou la souris pour sélectionner une ligne. Le stick répète la navigation après un court délai ; la croix haut ne valide jamais une option. **Échap ou B** revient à l’écran précédent, reprend depuis la pause ou sélectionne **Quitter** depuis l’accueil. Start valide à l’accueil et reprend depuis la pause. Un appui de validation reste consommé jusqu’au relâchement des commandes, pour éviter un saut involontaire en entrant dans la partie.

Dans la pause, **Recommencer** relance une partie au niveau 01 avec le score et la progression remis à zéro, sans supprimer les sauvegardes ni modifier les réglages. **Quitter** et **Recommencer** demandent un maintien de **0,8 seconde** sur Entrée/Espace, A ou le bouton gauche de la souris. Une jauge dorée indique la progression, comme dans [Fluvial Strike](https://github.com/Kraran/FluvialStrike/blob/main/Prototype/flight_menu.gd). Un relâchement, un changement de sélection, une déconnexion de manette ou une perte de focus annule le maintien. Les autres actions restent immédiates.

### High Score

Les **15 meilleurs scores locaux** sont conservés dans `highscores.json`, à côté du jeu,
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

La configuration permet de choisir **plein écran ou fenêtre**, d’activer ou couper les **effets sonores** et les **vibrations de manette**, et d’afficher un **compteur FPS discret** pendant le jeu. Entrée, A, un clic ou ← / → change une option ; maintenir gauche ou droite à la manette ne répète pas les changements d’affichage. Les préférences sont enregistrées immédiatement et de façon atomique dans `settings.json`, à côté du jeu ; ce fichier personnel est exclu de Git. Un fichier absent ou invalide utilise les valeurs par défaut. Le mode de test sans écran ne lit ni n’écrit ces préférences, sauf chemin explicitement fourni.

**Configuration → Commandes** permet de réaffecter les 20 actions dans trois onglets : **Jeu**, **Menus** et **Raccourcis**. Sélectionnez une case clavier ou manette puis appuyez sur la commande souhaitée. Les boutons, croix, directions des deux sticks et gâchettes sont pris en charge, y compris les manettes utilisées via le repli joystick. **Ajouter une commande** conserve les alternatives existantes ; **Effacer cette case** libère une affectation. Un conflit propose d’échanger les affectations (ou de transférer une commande ajoutée), avec annulation sélectionnée par défaut. Échap annule une capture clavier ; **Attribuer Échap** permet de choisir cette touche. Une capture expire après dix secondes et ne lance pas l’attract mode. L’éditeur garde sa navigation de secours par flèches, Entrée/Échap et A/B, indépendamment des affectations modifiées.

**Rétablir les commandes par défaut** restaure le clavier et la manette après confirmation, en conservant les autres réglages et la partie. Les commandes sont communes aux joueurs, enregistrées dans les préférences et reflétées dans l’aide. Les sauvegardes de parties conservent leur format. Aperçus et contrôle GPU : `python tools/preview_controls.py --gpu`.

L’indication **MANETTE CONNECTÉE** apparaît sous le héros du menu d’accueil. En cours de partie, une déconnexion, une perte détectée à la lecture ou la disparition d’une manette met immédiatement le jeu en pause et annule les actions en attente. À la reconnexion, le message de déconnexion disparaît et la pause reste active ; reprendre avec un nouvel appui sur A, Start ou Entrée. Un bouton maintenu pendant la reconnexion est consommé. La réouverture du même périphérique SDL ou une manette nouvellement détectée mais pas encore prête ne déclenche pas de fausse déconnexion. Jouer uniquement au clavier sans manette ne déclenche pas de pause.

La pause propose **Reprendre**, **Configuration**, **Sauvegarder**, **Menu principal** et **Quitter**. La configuration ouverte depuis la pause conserve la partie figée ; revenir puis reprendre conserve les vies, les médaillons et les ennemis éliminés. Revenir au menu principal puis choisir Jouer lance une nouvelle partie. **R / View** conserve son rôle de redémarrage du niveau depuis le jeu ou la pause. F3 garde l’affichage technique de diagnostic, indépendant du petit compteur FPS.

### Langues

**Configuration → Langue** ouvre une grille de **20 langues**, chacune précédée d’un petit drapeau et affichée dans son écriture native : français, anglais, allemand, espagnol, italien, portugais, néerlandais, polonais, tchèque, roumain, hongrois, turc, suédois, danois, norvégien (bokmål), finnois, islandais, russe, bulgare et serbe. Les trois dernières utilisent le cyrillique. Les drapeaux sont dessinés dans un atlas préchargé et ne dépendent pas des emojis Windows.

Utiliser les flèches ou le stick, A / Entrée ou un clic pour choisir. La ligne Langue de la configuration permet aussi de parcourir les langues avec ← / →. Le changement s’applique immédiatement aux menus, commandes, messages, HUD et résumés des sauvegardes. La langue est conservée dans `settings.json` et s’applique au prochain écran de chargement. Elle ne modifie ni la partie ni les fichiers de sauvegarde. Au premier démarrage, la langue d’affichage du système est détectée avant l’écran de chargement. Une traduction disponible est sélectionnée automatiquement ; sinon, le jeu utilise l’anglais. Les variantes régionales sont reconnues (par exemple fr-CA et pt-BR), et le norvégien no est associé au bokmål nb. Ce premier choix est enregistré : une langue déjà sélectionnée dans les options reste prioritaire. Un ancien fichier sans langue bénéficie de cette détection en conservant ses autres réglages ; une langue enregistrée mais indisponible revient à l’anglais.

Les textes sont stockés hors du rendu dans `localization.py` (catalogues complets, libellés et résumés dynamiques). Les polices prennent en charge les caractères latins et cyrilliques ; les longs libellés sont ajustés à leur espace. Un changement de langue remplace les textures de texte puis les préchauffe pendant le menu pour préserver la fluidité en jeu. Les diagnostics techniques F3 restent destinés au développement.

[Sélecteur de langue](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/languages-fr.png) · [Configuration en russe](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/language-settings-ru.png), régénérables avec `python preview_languages.py --native-check`. Cette vérification utilise des préférences et sauvegardes temporaires.

### Sauvegarder et charger une partie

Depuis **Pause → Sauvegarder**, choisir l’un des **cinq emplacements**. Chaque case affiche la date et l’heure locales, le niveau, les vies, la progression, les éclats ramassés, les médaillons, l’énergie solaire et le temps de jeu. Une case occupée demande confirmation avant remplacement ; **Annuler** est sélectionné par défaut. Depuis l’accueil, **Charger une partie** reprend la sauvegarde sélectionnée. Les écrans acceptent clavier, souris et manette ; Échap / B revient à l’écran précédent.

La reprise conserve la position et le mouvement du héros, les animations en cours, la réserve solaire, les collectibles, les points de reprise et l’état des ennemis, y compris ceux déjà éliminés. Le jeu reste figé dans les menus et le bouton de validation est consommé avant de reprendre les commandes.

Les fichiers personnels `saves/slot-1.json` à `saves/slot-5.json` sont exclus de Git. Ils sont versionnés, validés avant chargement et remplacés atomiquement après écriture complète ; un échec conserve la sauvegarde précédente. Les cases vides, endommagées ou incompatibles sont signalées sans lancer de partie. Les tests sans écran utilisent des cases en mémoire, sauf dossier explicitement fourni.

[Aperçu des cinq cases](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/savegame-load.png) · [Démonstration animée](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/savegame-demo.mp4), régénérable avec `python preview_savegame.py --native-check`. Cette démonstration utilise exclusivement un dossier temporaire.

![Menu de démarrage](docs/images/readme/menu-title.png)

[Aperçu des menus et des réglages](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/menu-demo.mp4), régénérable avec `python preview_menu.py --native-check`. La vérification GPU couvre aussi l’aller-retour plein écran/fenêtre, l’ouverture de la configuration depuis la pause et le retour au jeu, sans nouveau transfert de texture pendant le rendu. Le cache GPU garde jusqu’à 4096 textures pour conserver les poses des personnages, les textes des menus et les ressources des douze niveaux préchargés.

| Touche | Action |
| --- | --- |
| Flèches gauche / droite, Q / D ou A / D | Courir ; diriger le héros en l’air |
| Espace, flèche haut, Z ou W | Grand saut depuis le sol |
| Appuyer de nouveau en l’air | Couper l’élan vertical / freiner la chute |
| Maintenir le saut en descente | Planer lentement |
| Échap | Pause / reprise ; sélectionner Quitter depuis l’accueil |
| R | Recommencer le niveau |
| F11 | Plein écran / fenêtre |
| F12 | Capture PNG de l’écran, bezel compris, dans le dossier `captures/` du jeu |
| F3 | FPS, cadence P95, écran, VSync et rapports des trois plans |
| M | Activer / couper les effets sonores |
| F | Tirer le rayon solaire |
| Bas ou S maintenu | S’accroupir ; F tire plus bas dans cette position |

**F12** fonctionne pendant le jeu, les animations et dans tous les menus. L’image enregistrée comprend toute la sortie affichée, avec le bezel éventuel. Le dossier `captures/` est créé automatiquement à la première capture ; les fichiers PNG portent un nom horodaté et ne remplacent jamais une capture précédente. Un bref message confirme l’enregistrement ou signale un échec d’écriture. L’encodage PNG s’effectue en arrière-plan et les captures restent locales, exclues de Git.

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

## Premier niveau

Un parcours de 9 600 unités dans un désert égyptien, avec pyramides, sphinx et temple. Ramasser les **52 éclats solaires**, éviter les scarabées volants, les crocodiles du Nil et les gardiens solaires de la seconde moitié, puis sortir par le bord droit de l’écran. La caméra termine son défilement à la limite du niveau ; le héros poursuit son mouvement et quitte entièrement l’écran avant l’affichage du bilan. La porte de fin a été retirée. Le sol se prolonge hors champ pour permettre une sortie en courant sans chute. Les éclats sont facultatifs pour terminer. L’écran de fin propose de continuer vers le deuxième niveau ; le bilan du désert indique les éclats, le temps et les morts du niveau 02.

Un seul **obélisque SF** sert de point de reprise, exactement au milieu du niveau (x = 4 800). Les trois anciens points ont été retirés. S’en approcher au sol lance une lumière qui monte du socle jusqu’au pyramidion en **1,2 seconde**, puis crépite en permanence. La reprise est acquise dès le début de l’activation ; une mort conserve l’obélisque allumé et les éclats collectés. Le héros réapparaît légèrement à sa gauche (x = 4 740), sur le sol avant la fosse, avec une brève protection. Recommencer le niveau réinitialise le point de reprise.

Les **21 plateformes suspendues** utilisent cinq largeurs fixes, toutes présentes dans chaque moitié du niveau : très petite **120**, petite **180**, moyenne **240**, grande **300** et très grande **360 unités**. La moyenne correspond à la largeur médiane des anciennes plateformes. Leur épaisseur reste de 32 unités. La disposition horizontale est adaptée à ces largeurs ; chaque plateforme porte deux éclats, pour un total conservé de 52 éclats dans le niveau.

Le dessin retenu est **« Pierre sacrée »** : grès sculpté, disque solaire ailé, hiéroglyphes et embouts de bronze ornés de faucons. Les cinq variantes sont préchargées dans un seul atlas Full HD ; chaque sprite occupe exactement le rectangle de collision de sa plateforme. Source et prompt : [assets/SACRED-PLATFORMS-PROMPT.md](assets/SACRED-PLATFORMS-PROMPT.md).

Quatre plateformes de la seconde moitié portent des **pics de bronze tournés vers le bas** (x = 5 220, 6 040, 6 900 et 8 190). Ils sont mortels uniquement lorsque le héros les heurte en remontant par dessous. Les contacts latéraux, une chute et la descente Bas + A ne tuent pas. Les pointes dépassent de 26 unités et laissent libre le passage au sol. Les rangées comptent une lame de moins que le remplissage complet et sont centrées pour dégager les bords biseautés (au moins 14 unités de marge de chaque côté). Une mort déclenche les deux moteurs à 100 % pendant 400 ms et renvoie au point de reprise, sans « bong ». [Dessin et prompt](assets/PLATFORM-SPIKES-PROMPT.md) · [Aperçu des trois cas](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/platform-spikes-demo.mp4), régénérable avec `python preview_spikes.py` (`--native-check` pour le GPU).

`python tools/verify_level_layout.py` recherche des sauts avec la vraie physique et les plateformes solides. La vérification rejette les sauts heurtant les pics et atteint les 28 supports (21 plateformes et 7 portions de sol) depuis le départ, avec une approche en course et des sauts normaux ou planés. Elle vérifie la géométrie sans simuler les ennemis ni garantir la difficulté pour un joueur. Les trajets trouvés sont enregistrés dans `output/level-layout-validation.json`.

Le corps métallique et les deux textures de l’obélisque sont préchargés sur le GPU. L’animation comporte 72 poses d’allumage et 48 poses de crépitement sur 2,4 secondes (20 poses/s) ; son horloge suit la simulation et se fige en pause. Dessin et prompt : [assets/SOLAR-OBELISK-PROMPT.md](assets/SOLAR-OBELISK-PROMPT.md). Aperçu : [activation de l’obélisque](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/obelisk-demo.mp4), régénérable avec `python preview_obelisk.py` ; ajouter `--native-check` pour vérifier le rendu GPU.

## Deuxième niveau — Le désert

Le bilan du premier niveau propose **Entrée, Start ou A pour continuer** vers le niveau 02. Les vies et les médaillons sont conservés ; la réserve solaire conserve sa valeur au passage de niveau. Le niveau mesure **14 400 unités**, soit **50 % de plus** que le premier. Pour le tester directement, taper **LV02** dans le **menu de démarrage**, sans appuyer sur Entrée : le niveau 2 commence immédiatement avec trois vies et zéro médaillon. Les majuscules, minuscules et chiffres du pavé numérique sont acceptés ; les modificateurs Maj/Caps Lock n’interrompent pas le code. La saisie est limitée à l’accueil, avec huit secondes maximum entre caractères. Le menu conserve son aspect et ses actions habituelles. La commande `python main.py --level 2 --play` reste disponible (ajouter `--windowed` pour une fenêtre).

La première zone longe le **Nil**, entre x = 700 et 3 140. **Cinq passerelles de bois** forment le chemin au-dessus de l’eau, avec des joncs et des crocodiles sur les rives et une passerelle. Toucher l’eau est mortel, même en planant ou pendant la protection de réapparition. Les deux berges descendent progressivement jusqu’au niveau du Nil. Une bande de sable humide et un talus immergé se fondent sous l’eau, accompagnés de remous discrets préchargés en 48 poses par rive. Le sable du bord reste praticable ; le danger correspond toujours à l’eau de la rivière. Un saut normal ou un vol plané depuis la rive ne suffit pas à atteindre l’autre bord sans utiliser les passerelles. Scarabées et vautours occupent également cette zone.

Après les rives viennent les **dunes, les ruines de temples ensablés et cinq massifs rocheux solides**. Les rochers bloquent la marche au sol ; utiliser les plateformes et les sommets pour les franchir. La descente Bas + saut ne traverse pas un massif. Le sable forme un **relief irrégulier et non périodique**, avec des dunes atteignant **265 unités de hauteur** par rapport à l’ancien sol. Le héros suit les pentes en continu, sans rebond ni escalier de collisions. Les plateformes sont adaptées au relief ; celles entièrement enfouies ou redondantes sont retirées et leurs cristaux replacés au-dessus du sable. Les pylônes reposent sur de courts paliers à la hauteur locale. Le rayon et les ennemis utilisent également la forme des dunes pour les obstacles et la visibilité. Le désert contient uniquement des scarabées et des vautours : les trois crocodiles restent dans la première zone. Le niveau totalise **dix scarabées, six vautours, 26 supports suspendus et 73 cristaux**. Les plateformes de pierre conservent les cinq tailles du premier niveau.

Deux **pylônes de reprise** se trouvent à **x = 4 800 et 9 600**. Ils utilisent la montée de lumière et le crépitement lent déjà présents. Le dernier pylône atteint devient la reprise ; revenir à un pylône plus ancien ne la déplace pas vers l’arrière. Leur activation, les cristaux collectés et les ennemis éliminés sont conservés après une mort.

Un seul **médaillon de Rê** est placé en hauteur à **x = 12 960**, exactement à 90 % du parcours. Il s’attrape près du sommet d’un saut depuis la plateforme voisine. Une **entrée de temple en ruine** occupe l’extrême bord droit. Son approche est dégagée : le dernier massif et la plateforme qui empiétait sur la porte sont retirés ; les deux cristaux de cette plateforme sont replacés au-dessus du sable, en conservant les 73 collectibles et leur identité dans les sauvegardes. Le héros traverse l’ouverture, s’enfonce progressivement dans l’ombre et disparaît derrière le montant droit avant le bilan. Il faut entrer à la hauteur de la porte ; passer au-dessus ne termine pas le niveau. Le bilan annonce **Niveau 03 · Le Temple** et propose de poursuivre à l’intérieur en conservant vies et médaillons. Recommencer le niveau reste au niveau 02 ; une nouvelle partie, notamment après un Game Over, repart au niveau 01.

Les nouveaux décors utilisent les **trois plans de parallaxe** synchronisés et des atlas préchargés, dont 48 poses pour les reflets de l’eau. Les compteurs des deux niveaux sont préparés dès le démarrage. [Décors et prompts](assets/DESERT-LEVEL-PROMPTS.md) · [Aperçu du niveau](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/desert-level-demo.mp4), régénérable avec `python preview_desert.py --native-check`.

[Entrée du temple en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/temple-exterior.png) · [Animation de l’entrée](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/temple-entry-demo.mp4) · [Asset et prompt imagegen](assets/DESERT-TEMPLE-PROMPT.md). Régénérer la démonstration avec `python preview_temple.py --native-check`.

[Aperçu des transitions entre berges et eau](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/shore-transition-demo.mp4), régénérable avec `python preview_shore.py --native-check`.

[Aperçu du code LV02 et de la marche sur les dunes](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/dunes-lv02-demo.mp4), régénérable avec `python preview_dunes.py --native-check`. Le contrôle mesure la continuité du contact au sol et les transferts de textures pendant le rendu.

`python tools/verify_level_layout.py --level 2` atteint les **37 supports** depuis le départ en simulant les vraies collisions et en rejetant les trajectoires mortelles dans l’eau. Cette vérification géométrique exclut les ennemis et ne garantit pas la difficulté humaine. Rapport : `output/desert-layout-validation.json`.

## Troisième niveau — Le Temple

Un niveau entièrement intérieur de **14 400 unités**, aussi long que le désert : grande salle à colonnes, galeries effondrées et sanctuaire. Les trois plans de parallaxe montrent des colonnes sculptées, des statues et des reliefs éclairés par des ouvertures hautes ; des braseros animent la pénombre. Le sol et le plafond sont solides, les fosses mortelles, et les 34 plateformes reprennent les cinq tailles avec trois rangées de lames. Les flambeaux ont des flammes réalistes translucides, animées sur 48 images en boucle. Leur partie chaude est mortelle : elle coûte une vie et déclenche la vibration de mort ; le halo, la fumée et le support restent sans danger. La collision suit aussi les déplacements rapides et la posture du héros. [Animation et contact](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/temple-fire-demo.mp4) · [Asset et prompt](assets/TEMPLE-FLAMES-V2-PROMPT.md). Régénérer avec `python preview_temple_fire.py --native-check`.

Sept **vases égyptiens en terre cuite** servent d’obstacles : quatre au sol et trois sur des plateformes, répartis aux abscisses 1370, 5800 et 11240. On peut les franchir en sautant ou les briser au rayon solaire : ils éclatent en tessons et poussière, sans explosion, puis libèrent le passage. Leur destruction persiste entre les vies et dans les sauvegardes. [Dessin et prompt](assets/EGYPTIAN-VASE-PROMPT.md) · [Démonstration](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/egyptian-vase-demo.mp4), régénérable avec `python preview_vase.py --native-check`.

Douze scarabées robotiques et cinq **scorpions noirs Exécuteurs** occupent les galeries ; les crocodiles et vautours restent à l’extérieur. Les scorpions marchent lentement, détectent le héros devant eux et orientent leur canon caudal entre l’horizontale et la verticale. Après une charge visible, ils tirent une balle laser mortelle arrêtée par la pierre. Le héros peut esquiver le tir horizontal en s’accroupissant et les détruire au rayon solaire. Leur destruction persiste entre les vies et dans les sauvegardes. Deux obélisques de reprise se trouvent à **4800 et 9600**. Les **79 cristaux** rechargent l’énergie solaire. Un médaillon en hauteur, près de **90 % du niveau**, permet de compléter les trois fragments récoltés au cours de la campagne et d’obtenir la vie supplémentaire.

Le bilan du désert propose **Entrée / Start / A pour continuer**. Les vies et médaillons sont conservés. Dans la porte finale, un escalier de pierre s’enfonce progressivement dans le noir. À son entrée, le héros rejoint le centre, se tourne de dos et monte six marches, puis disparaît dans l’obscurité à mi-escalier. Le bilan du niveau 03 apparaît après sa disparition. La séquence de 4,32 secondes se fige en pause et se sauvegarde. [Animation de fin](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/temple-ending-demo.mp4) · [Assets et prompts du héros](assets/TEMPLE-ENDING-PROMPTS.md) · [Dessin de l’escalier](assets/TEMPLE-SANCTUARY-STAIRS-PROMPT.md). Régénérer avec `python preview_temple_ending.py --native-check`. Le sanctuaire mène au niveau 04, la tour, en conservant vies et médaillons. Le sommet de la tour termine l’étape égyptienne ; continuer mène au monde grec. Les cinq cases de sauvegarde enregistrent aussi la progression du temple.

Pour commencer directement au temple : **LV03** à taper sur l’accueil, ou `python main.py --level 3 --play --windowed`. Le code LV02 reste disponible pour le désert.

Les Exécuteurs disposent de 24 poses de marche, d’une queue articulée, de 49 images précalculées de retournement en volume avec raccords aux pattes de la marche, de la charge, du recul du canon et de la destruction avec flammes, débris et fumée. Les orientations sont précalculées au chargement. [Assets et prompts](assets/SCORPION-EXECUTOR-PROMPTS.md) · [Démonstration animée](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/scorpion-executor-demo.mp4). Régénérer avec `python preview_scorpion.py --native-check`. Le [nouveau retournement](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/scorpion-turn-v3-demo.mp4) dure 0,48 seconde ; son [asset et prompt](assets/SCORPION-TURN-V3-PROMPT.md) remplacent l’ancien écrasement horizontal. Aperçu dédié : `python preview_scorpion.py --native-check --turn-only`. Leur explosion reprend les flammes des scarabées à une échelle de 3,6, avec des fragments de carapace, de queue et de canon, des étincelles et une fumée qui se dissipe sur 1,25 seconde. Les 64 images de destruction sont précalculées et préchargées sur le GPU. [Démonstration de l’explosion](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/scorpion-explosion-demo.mp4), régénérable avec `python preview_scorpion_explosion.py --native-check`.

[Décors et prompts imagegen](assets/TEMPLE-LEVEL-PROMPTS.md) · [Aperçu en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/temple-level-hall.png) · [Vidéo du parcours](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/temple-level-demo.mp4). Régénérer avec `python preview_temple_level.py --native-check`. Le contrôle `python tools/verify_level_layout.py --level 3` atteint les 42 supports praticables avec les vrais sauts ; il n’évalue pas la difficulté des ennemis.

## Niveau 04 · La Tour

L’escalier du sanctuaire conduit à l’ascension finale de l’Égypte. Le niveau fait **une largeur d’écran**, sans scrolling horizontal, et **14 400 unités de haut**. Le parcours comprend 95 plateformes principales, un palier sommital et 21 plateformes secondaires, parfois au même niveau. Les écarts verticaux varient de 116 à 178 unités et les décalages horizontaux sont souvent importants. La disposition aléatoire est reproductible pour garder les mêmes repères entre les vies et les sauvegardes. Les reliefs, les piliers et les murs proches défilent verticalement sur trois plans.

La caméra conserve la **simulation à 120 Hz, l’interpolation commune des positions et la présentation synchronisée au rafraîchissement**. Le plan de jeu reçoit un décalage unique arrondi en pixels Full HD. Les textures et les compteurs sont préparés au démarrage afin d’éviter les chargements pendant l’ascension.

La tour contient **deux obélisques de reprise**, **96 cristaux** répartis aléatoirement à raison de **0, 1 ou 2 par plateforme**, **onze scarabées**, **trois scorpions robots**, **six Gyrosphères**, **neuf vases**, **sept flambeaux mortels** et un médaillon de Rê près du haut. **Quinze plateformes secondaires portent des lames.** Les plateformes conservent leurs collisions solides et la descente Bas + saut. Les sauvegardes gardent l’altitude, la caméra verticale, les reprises, les vases cassés et les ennemis éliminés. Les anciennes sauvegardes de la tour sont replacées sur un support du nouveau parcours à leur altitude. Atteindre le palier sommital termine le niveau.

Une **Gyrosphère** se trouve vers les trois quarts du niveau 02 (x = 10 800). Deux occupent des passages moins peuplés du temple, vers x = 5 050 et 9 470. Les **six Gyrosphères** de la tour sont réparties sur l’ascension ; les trois positions initiales sont conservées. Ces petits robots chromés de 44 pixels natifs poursuivent le héros à 120 unités/s dès qu’ils partagent son écran, quelle que soit leur orientation. Ils contournent les plateformes, ralentissent puis s’immobilisent lorsque le défilement les sort de l’écran, et reprennent la poursuite s’ils redeviennent visibles. La rotation suit la distance et le sens de déplacement, avec 120 poses préchargées dans un atlas. Le contact provoque l’électrocution classique de 1,2 s, avec vibration jusqu’à la résurrection ou au Game Over. Le rayon solaire les détruit avec une explosion et rapporte 200 points ; ils restent détruits entre les vies. Les anciennes sauvegardes ajoutent les nouveaux robots en conservant les Gyrosphères déjà détruites et l’état des autres ennemis. [Dessin et prompts](assets/GYROSPHERE-PREVIEW-PROMPTS.md) · [Vérification GPU](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/gyrosphere-game-validation.json), régénérable avec `python preview_gyrosphere_game.py`.

**LV04** à taper dans le menu, ou `python main.py --level 4 --play --windowed`, permet de commencer directement dans la tour. [Décor et prompt imagegen](assets/TOWER-LEVEL-PROMPT.md) · [Démonstration de l’ascension](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/tower-level-demo.mp4) · [Point de reprise en hauteur](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/tower-checkpoint.png).

`python tools/verify_tower.py` atteint les **96 paliers principaux avec les vrais sauts, sans planage ni téléportation**. `python tools/verify_tower_gameplay.py` vérifie aussi une traversée complète avec ennemis et dangers actifs, énergie finie et sans protection : victoire sans mort avec les six Gyrosphères actives, 81 cristaux ramassés et 20 tirs, dont quatre Gyrosphères détruites. `python preview_tower.py --native-check` régénère la vidéo et les mesures GPU. La vidéo montre des passages sélectionnés avec protection contre les ennemis ; la preuve des combats figure dans `output/tower-gameplay-validation.json`.

## Monde 2 — Les hauteurs d’Hélios · Niveaux 05 à 08

La campagne se poursuit après la tour égyptienne vers la Grèce antique. Les trois plans de parallaxe associent mer Égée, temples doriques, statues et ruines. La terre sèche et les passages irrégulièrement pavés sont intégrés à chaque plan de bâtiments pour défiler ensemble. Les plateformes utilisent cinq largeurs de marbre sculpté ; la physique, les animations, les ennemis, le rayon solaire et le score gardent leurs règles.

![Étude visuelle du monde grec](docs/images/readme/greece-study-athena.png)

| Niveau | Parcours | Longueur |
| --- | --- | ---: |
| 05 · Les Rivages d’Hélios | Côte ouverte, oliviers et ruines, brèches côtières et premiers ennemis. | 12 000 |
| 06 · La Voie des Statues | Portiques, statues monumentales, chemins en hauteur et gardes au sol. | 14 400 |
| 07 · Les Galeries du Marbre | Galeries sous plafond, colonnes fissurées, scorpions et plateformes dangereuses. | 14 400 |
| 08 · L’Acropole du Soleil | Montée extérieure par terrasses, caméra verticale amortie, arrivée devant le Parthénon. | 14 400 |

Chaque niveau propose deux points de reprise et un fragment de Rê facultatif. L’énergie, les vies, l’inventaire et le score passent du 04 au 05 puis jusqu’au 08. Les bonus de fin prolongent le barème existant : 5 000, 6 000, 7 000 et 8 000 points, plus 100 par vie restante. Le bilan du 08 mène au monde bavarois en conservant la partie. Les cinq cases de sauvegarde prennent en charge les niveaux grecs, les ennemis éliminés, les points de reprise et la caméra des terrasses ; les sauvegardes égyptiennes restent lisibles.

Taper **LV05**, **LV06**, **LV07** ou **LV08** à l’accueil, ou lancer `python main.py --level 5 --play --windowed` (remplacer 5 par 6, 7 ou 8). Les nouveaux titres et bilans sont traduits dans les vingt langues existantes.

`python tools/verify_greece.py` vérifie l’accessibilité des supports et médaillons avec la vraie physique, sans planage ni énergie ; ce contrôle de géométrie ne simule pas les ennemis. `python tools/verify_greek_gameplay.py` effectue des traversées bornées avec ennemis actifs et énergie finie. `python preview_greek_world.py --native-check --video` produit quatre captures, le rapport de rendu GPU et la [vidéo du monde 2](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/greece-world-demo.mp4) ; ses prises de vues utilisent une protection contre les ennemis et des préférences/sauvegardes temporaires.

[Niveau 05](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/greece-level05.png) · [Niveau 06](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/greece-level06.png) · [Niveau 07](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/greece-level07.png) · [Niveau 08](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/greece-level08.png) · [Direction et prompts imagegen](assets/GREECE-WORLD-PROMPTS.md). La première étude reste régénérable avec `python preview_greece.py --native-check --video`.

### Gardien de bronze — Hoplite squelette

Les niveaux 05 à 08 accueillent des hoplites squelettes : casque de bronze à crête rouge, bouclier solaire et épée courte. Ils patrouillent lentement (**36 unités/s**), se retournent sur place et observent devant eux. Un héros visible dans un rayon horizontal de **620 unités**, sans obstacle masquant la vue, déclenche une brève réaction puis une **poursuite à 460 unités/s**. Les gardiens restent sur leur segment de sol et ne traversent ni murs ni fosses. S’ils perdent le héros, ils reviennent vers leur zone de patrouille. À courte portée, ils attaquent à l’épée.

Les animations comportent **16 poses de marche, 16 de course, 8 de retournement, 8 de garde/attaque et 12 d’effondrement**, avec leurs miroirs dans un atlas GPU préchargé. La cadence des pas suit le déplacement réel. Le rayon solaire les réduit à un tas d’os et rapporte **100 points**, une seule fois. Leur état et les gardiens détruits sont conservés dans les sauvegardes ; les anciennes cases ajoutent les gardiens en gardant la progression existante.

[Démonstration animée](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hoplite-demo.mp4) · [Patrouille](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hoplite-patrol.png) · [Poursuite](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hoplite-pursuit.png) · [Dessin et prompts](assets/HOPLITE-ANIMATION-PROMPTS.md). Régénérer avec `python preview_hoplite.py --native-check --video` ; les scènes utilisent des données temporaires et isolent ce nouvel ennemi avec sa vraie IA et ses dégâts.

### Mort sous le coup d’épée

Un coup létal du hoplite utilise une animation dédiée : impact au torse, recul, genoux qui cèdent puis effondrement sur le côté. Le squelette finit son geste d’épée ; la physique fait retomber le héros avant de dérouler la fin de la chute au sol. Les 16 poses dessinées sont préparées en 64 images par sens dans un atlas GPU unique. La séquence dure au moins 1,65 seconde, puis la résurrection ou le Game Over prend le relais. Une seule vie est retirée ; pause, sauvegarde et vibration de mort suivent l’état réel de l’animation.

[Démonstration](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-sword-death-demo.mp4) · [Impact](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-sword-impact.png) · [Effondrement](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-sword-collapse.png) · [Source et prompt](assets/HERO-SWORD-DEATH-PROMPT.md). Régénérer avec `python preview_sword_death.py --native-check`.

## Vies et Game Over

Une nouvelle partie commence avec **trois vies**, représentées en haut à gauche par le **faucon doré de la poitrine du héros**, extrait du sprite frontal. Chaque mort par ennemi, chute ou pics retire exactement une vie et conserve la vibration de mort. Chaque entrée dans un nouveau niveau devient immédiatement le point de reprise initial : tant qu’il reste une vie, le héros y réapparaît avec sa protection temporaire, ou au dernier obélisque activé dans ce niveau.

Avant chaque reprise, le **symbole de la vie consommée quitte son emplacement dans le HUD**, rejoint le centre de l’écran et devient géant. Un halo doré accompagne le zoom, puis un flash lumineux masque le retour au point de reprise : le héros apparaît au pic du flash, à **0,94 seconde**, et la lumière se dissipe. La séquence dure **1,28 seconde**. Après une mort par crocodile, elle attend la fin de la dévoration ; à zéro vie, seul le Game Over se déclenche. Les commandes et les collisions restent suspendues pendant la transition, puis attendent le relâchement des touches maintenues. La pause et les sauvegardes conservent la phase de la résurrection. Le zoom utilise une version haute définition fidèle au faucon du HUD et la mise à l’échelle du GPU, sans nouvelle texture pendant le clip. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-resurrection-demo.mp4) · [Emblème et prompt imagegen](assets/RESURRECTION-PROMPT.md). Régénérer avec `python preview_resurrection.py --native-check`.

À zéro vie — donc à la **troisième mort sans bonus** — le monde se fige et un grand **GAME OVER** apparaît sur le décor assombri. La dernière mort déclenche une vibration d’une seconde et un motif sonore descendant de 1,29 seconde, une seule fois, en respectant les options de son et de vibrations. Le bilan affiche le niveau atteint, les éclats ramassés, le temps joué et les morts cumulés sur toute la partie. Ces totaux survivent aux changements de niveau, aux redémarrages du niveau et aux sauvegardes. Les anciennes sauvegardes restent compatibles ; leurs niveaux précédemment terminés n’ayant pas de totaux enregistrés, seuls les compteurs disponibles à la reprise peuvent être comptés.

Après un Game Over, la partie est terminée : **Entrée, Start ou A** démarrent une **nouvelle campagne au niveau 01**, avec trois vies, zéro médaillon et des compteurs remis à zéro. Le retour au menu principal puis « Jouer » démarre une nouvelle campagne au niveau 01. Recommencer le niveau par **R ou View** conserve les vies restantes et les médaillons : cela ne rend pas de vie. Continuer après les niveaux 01 à 19 conserve l’inventaire et cumule le bilan ; après le niveau 20, la même partie recommence au 01 avec le multiplicateur de vitesse du cycle suivant. Les écrans de fin de niveau affichent aussi les éclats, le temps et les morts du niveau terminé. Trois médaillons accordent automatiquement une vie supplémentaire et sont consommés ; les niveaux déjà récompensés restent mémorisés pendant le cycle pour empêcher un double ramassage.

Les symboles et l’écran de Game Over sont préparés avant la partie pour éviter un chargement lors de la troisième mort. Un Game Over interrompt également l’animation de tir du héros ; le rendu accepte un rayon annulé entre la simulation et l’affichage, au sol, en l’air ou accroupi. [Démonstration des trois morts et du redémarrage](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/lives-demo.mp4), régénérable avec `python preview_lives.py --native-check`.

## Médaillon de Rê

Un seul **Fragment de Rê** se trouve à **x = 6 540, y = 185**, vers les deux tiers du niveau. Ce médaillon doré au relief de faucon mesure deux fois la taille d’un éclat solaire. Il faut atteindre le sommet d’un saut depuis la plateforme voisine (x = 6 510, y = 455) pour le ramasser. Son flottement, ses scintillements et ses quatre particules suivent la simulation ; les 48 poses sur 2,4 secondes sont préparées dans un atlas GPU avant la partie.

Le HUD affiche la progression sur **trois médaillons**. Le troisième accorde immédiatement **une vie supplémentaire**, remet le compteur à zéro et affiche **« VIE +1 OBTENUE »** pendant trois secondes. Chaque niveau ne peut fournir son médaillon qu’une seule fois par partie : une mort ou un redémarrage du niveau conserve le compteur et ne fait pas réapparaître le médaillon. Une nouvelle partie ou la fermeture du jeu réinitialise cet inventaire. Ce collectible ne recharge pas l’énergie et ne modifie pas les 52 éclats solaires.

Le ramassage joue une courte mélodie ascendante de quatre notes, qui respecte le réglage du son. [Dessin et prompt](assets/RA-MEDALLION-PROMPT.md) · [Animation avec mélodie](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/ra-medallion-demo.mp4), régénérable avec `python preview_medallion.py --native-check` pour le GPU. Les tests vérifient l’accessibilité avec la physique réelle, le plafond, la conservation, l’unicité du ramassage, le HUD et le son.

## HUD — Bandeau royal

Le HUD est transparent et épuré : vies et score à gauche, titre, jauge et niveau centrés sur l’écran, éclats et médaillons à droite. Les ornements latéraux, les séparateurs et les libellés permanents « Énergie solaire » et « Échap / Start » sont supprimés. Le score se centre selon sa longueur. Les textes, les alertes et la progression de la tour ont un contour sombre et une ombre locale, préparés au chargement. Six emplacements accueillent les symboles de vie ; la résurrection part de leur emplacement. Les traductions gardent des marges et des largeurs limitées par zone. Les avertissements d’énergie apparaissent dans le réservoir. Le placement est vérifié dans les vingt langues et les quatre niveaux, y compris avec de grandes valeurs de compteurs. [Aperçu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/royal-hud-level1-fr.png) · [Exemple cyrillique](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/royal-hud-level3-ru.png) · [Historique graphique](assets/HUD-ROYAL-BANNER-PROMPT.md). Régénérer : `python preview_royal_hud.py`.

## Jauge solaire

Le design **Ailes d’Horus** associe une tête de faucon et des plumes dorées à un réservoir de plasma animé. Les 96 poses, dans leurs variantes dorée et orangée, sont regroupées en deux atlas GPU préchargés ; la fenêtre s’assombrit quand l’énergie est épuisée. L’animation respecte la pause et la baisse fluide existante. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-gauge-horus-demo.mp4) · [Asset et prompt imagegen](assets/SOLAR-GAUGE-HORUS-PROMPT.md). Régénérer : `python preview_solar_gauge.py`.

Les 52 objets à ramasser utilisent le dessin **« Cristal solaire »** : ambre facettée, lumière intérieure, halo et braises discrètes. Les 48 poses sur 1,6 seconde sont préparées dans un atlas GPU unique avant la partie. Chaque cristal flotte et pulse avec une phase différente ; la pause fige l’animation. Le HUD utilise le même cristal. [Sprite et prompt](assets/SOLAR-CRYSTAL-PROMPT.md) · [Aperçu animé et recharge](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-crystal-demo.mp4), régénérable avec `python preview_crystal.py` (`--native-check` pour le GPU).

Le héros démarre avec **60 points d’énergie solaire**, affichés dans la barre dorée en haut de l’écran. Chaque éclat ramassé recharge **10 points**, sans dépasser 100. Il n’y a pas de recharge passive. Le passage au niveau suivant conserve exactement l’énergie restante et l’état d’animation de la barre, y compris lorsque la réserve est vide.

| Action | Énergie |
| --- | --- |
| Vol plané | −4 points par seconde, uniquement pendant le vol plané |
| Rayon solaire, F, RT ou B | −30 points au début du geste |
| Éclat ramassé | +10 points |
| Résurrection ou nouveau départ | Réserve remise à 60 points |
| Passage au niveau suivant | Énergie restante conservée |

Le coût du rayon est prélevé une seule fois, dès le début de sa préparation. Un tir refusé ou un appui pendant le délai entre deux tirs ne consomme rien. En dessous de 30 points, le héros effectue le geste complet de tir, au sol comme en l’air, mais aucun rayon ni lueur ne sort de ses mains et aucun ennemi ne subit de dégâts. Cet essai à vide ne consomme rien, conserve le délai habituel entre deux tirs et affiche « ÉNERGIE INSUFFISANTE ». Ramasser un éclat pendant ce geste ne déclenche pas de tir automatique : il faut un nouvel appui. À zéro, le vol plané s’arrête et la chute normale reprend. Le saut, la course et le freinage aérien restent gratuits.

La réserve de jeu est indépendante de la valeur affichée : la barre suit chaque variation en douceur, avec une baisse très rapide lors d’un tir (environ un dixième de seconde). Sa progression est interpolée entre les pas de simulation, comme le héros et la caméra. Les petits repères indiquent les seuils de 30, 60 et 90 points ; la barre devient orange lorsqu’il reste moins d’un tir. La pause fige la consommation et l’animation de la jauge. Les paramètres sont regroupés dans `energy.py`.

## Animation du héros

Le héros utilise **177 poses actives**, avec leur miroir pour la direction opposée :

| Mouvement | Poses |
| --- | --- |
| Course | 24, contre 4 auparavant |
| Repos / respiration | 4 |
| Retournement au sol | 8 |
| Retournement en l’air | 8 |
| Descente volontaire, main posée puis chute | 12 |
| Rayon solaire au sol | 8 |
| Rayon solaire en saut / chute | 8 |
| Accroupissement / relevé | 8, relues en sens inverse au relevé |
| Rayon solaire accroupi | 8 |
| Repos en tailleur / relevé | 48, relues en sens inverse au réveil |
| Montée du saut / arrivée au sommet | 4 |
| Vol plané / mouvement de la cape | 8, contre une pose fixe auparavant |
| Chute | 1 |
| Réception légère | 8, flexion douce des genoux |
| Réception moyenne | 8, flexion plus marquée |
| Réception lourde | 12, une main et un genou au sol puis redressement |

La course avance selon la **distance réellement parcourue** : un cycle complet tous les 136 unités de niveau, soit 0,4 seconde à vitesse maximale. Ses 24 poses peuvent donc se succéder à 60 poses par seconde à pleine vitesse. La phase de l’animation est interpolée entre les mêmes pas de simulation que la position du héros ; ralentir ralentit aussi la cadence des jambes. Le vol plané possède une boucle indépendante de huit poses à 16 poses par seconde. Le repos utilise une respiration lente en aller-retour.

Toutes les cellules gardent une échelle commune et un ancrage explicite du corps, également respecté après inversion gauche/droite. Les poses sont préparées et préchargées en textures GPU avant de jouer. Il n’y a ni calcul d’image intermédiaire ni chargement de sprite dans la boucle d’affichage. Les réceptions légère et moyenne n’empêchent pas de sauter immédiatement et la pause fige le cycle. Recommencer ou réapparaître remet l’animation à zéro.

Après une chute, le héros amortit le contact avec le sol ou une plateforme en fléchissant naturellement les genoux, puis se redresse en **0,24 seconde pour une petite chute**. Une arrivée en vol plané ne déclenche pas cette réception. La détection conserve le type de descente et la vitesse au moment exact du contact, avant leur remise à zéro par la physique. Courir reste possible pendant les réceptions légère et moyenne et un nouveau saut les interrompt immédiatement. Les huit dessins et leur prompt sont décrits dans [assets/HERO-LANDING-PROMPT.md](assets/HERO-LANDING-PROMPT.md).

Deux niveaux supplémentaires dépendent de la hauteur réellement descendue depuis le sommet du saut ou le dernier passage en vol plané :

| Hauteur de chute (unités du niveau) | Réception | Durée | Commandes |
| --- | --- | --- | --- |
| Moins de 160 | Flexion légère | 0,24 s | Déplacement et saut disponibles |
| De 160 à moins de 280 | Flexion plus profonde | 0,32 s | Déplacement et saut disponibles |
| 280 et plus | Une main et un genou au sol, vue de côté | 0,60 s | Immobilisation et saut suspendu pendant la récupération |

La plus haute plateforme est à 320 unités au-dessus du sol. La mesure s’arrête au support réellement atteint : tomber sur une plateforme intermédiaire réduit donc la réception. Le vol plané remet la mesure à zéro ; se poser en planant ne déclenche aucune flexion. La pause fige aussi la récupération. Les paramètres se trouvent dans `hero_animation.py`, les dessins et prompts dans [assets/HERO-LANDING-LEVELS-PROMPTS.md](assets/HERO-LANDING-LEVELS-PROMPTS.md). Comparaison des trois hauteurs et du vol plané : [aperçu vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-landing-levels-demo.mp4), régénérable avec `python preview_landing_levels.py`.

L’aperçu [réception après chute / arrivée en planant](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-landing-demo.mp4) compare les deux cas sur le sol et sur une plateforme. Pour le régénérer : `python preview_landing.py` (dépendances développeur optionnelles).

Le héros dispose aussi d’un demi-tour rapide d’environ **0,16 seconde**, avec des poses dédiées au sol et en l’air. Une nouvelle inversion de commande fait repartir la rotation en sens inverse, sans saut d’image. Les déplacements, le saut et le vol plané restent immédiatement disponibles. La phase de course continue pendant le pivot, puis reprend à la pose correspondant à la distance parcourue. L’aperçu est `output/hero-turn-demo.mp4` ; le contrôle natif des 16 nouvelles poses et de leur cache GPU est enregistré dans `output/hero-turn-validation.json`.

Un aperçu avant/après à 60 FPS est disponible dans `output/hero-course-compare.mp4`. Le script développeur `python preview_hero.py` permet de le régénérer ; il utilise le paquet optionnel `imageio-ffmpeg`, qui n’est pas nécessaire pour jouer.

Vérification native de la course animée : `python verify_display.py --fullscreen-only --frames 360 --output output/hero-animation-gpu-timing.json`. Sur l’écran principal à 60 Hz : **59,97 FPS, P95 17,92 ms, maximum 18,55 ms et aucun intervalle supérieur à 25 ms sur 360 mesures**, dans la version à 42 poses, toutes présentes et toujours en cache GPU. La préparation CPU médiane était de 1,77 ms ; les dix bascules plein écran ont aussi réussi. Ces chiffres décrivent cet essai, pas une garantie pour toute charge système.

## Accroupissement et tir bas

Maintenir le stick ou la croix vers le bas sur un support fait s’accroupir le héros en **0,24 seconde** ; relâcher le fait se relever avec les mêmes poses en sens inverse. Au clavier : Bas ou S. Le héros reste sur place ; gauche/droite change le côté visé. Cette posture réduit progressivement sa hauteur de collision de 54 à 32 unités. Elle n’est pas disponible en l’air, pendant une descente de plateforme ou une récupération lourde. Bas + saut conserve la descente volontaire depuis une plateforme.

**RT / R2, B ou F** permettent de tirer accroupi : le héros joint ses mains et le rayon horizontal part à 28 unités au-dessus des pieds, contre 54 debout. Le coût reste de 30 points. À énergie insuffisante, le geste s’effectue sans rayon. Un appui au début de l’accroupissement attend la fin de la descente avant de lancer le geste ; relâcher Bas pendant cette préparation l’annule. Une fois le tir lancé, la posture reste basse jusqu’à la fin du geste, même si Bas est relâché. Sauter interrompt le tir accroupi. Le réveil depuis le repos consomme la commande Bas comme les autres commandes, sans accroupissement immédiat.

Les seize nouvelles poses et leurs miroirs sont préchargés. [Dessins et prompts](assets/HERO-CROUCH-PROMPTS.md). [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-crouch-demo.mp4), régénérable avec `python preview_crouch.py` ; ajouter `--native-check` pour le rendu GPU.

## Repos en tailleur

Après **six secondes sans commande**, le héros s’assoit en tailleur, uniquement s’il est immobile sur le sol ou une plateforme, hors saut, tir, descente volontaire et réception. La descente utilise **48 poses sur 0,8 seconde**, puis le héros reste assis jusqu’à une nouvelle commande.

Une touche du clavier, un bouton ou une direction de la manette déclenche un relevé de 0,8 seconde. Une interruption de la descente inverse le geste depuis la pose actuelle. L’appui de réveil sert uniquement au relevé : aucun saut, tir, déplacement ou autre action n’est mis en attente. Les commandes reçues pendant le relevé sont également consommées. Une fois debout, relâcher les commandes puis effectuer un nouvel appui permet de reprendre le jeu. Les commandes maintenues empêchent de se rasseoir, avec une zone morte pour les sticks et une prise en compte des gâchettes au repos. La pause fige le délai et la pose ; la mort et le redémarrage effacent cet état. Les ennemis continuent d’agir pendant le repos.

Les poses et leurs miroirs sont préchargés, avec un ancrage commun et un échantillonnage sur l’horloge de simulation interpolée. Paramètres : `rest.py`. [Dessins et prompts](assets/HERO-REST-PROMPTS.md). [Aperçu vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-rest-demo.mp4), régénérable avec `python preview_rest.py`.

## Rayon solaire

**F au clavier ou RT (R2) / B à la manette** déclenche le rayon solaire. Le héros joint les mains devant lui, prépare son tir pendant 0,15 seconde puis émet un rayon horizontal doré pendant 0,15 seconde. Le geste complet dure 0,40 seconde ; deux départs de tir sont espacés d’au moins 0,64 seconde. Le maintien du bouton ne répète pas l’attaque et un appui pendant la récupération ne met pas de tir en attente.

Le héros peut tirer au sol, pendant la montée du saut ou la chute, avec une animation adaptée. Le tir conserve sa direction de départ et suit la position du héros ; les déplacements et le saut restent disponibles. **Le vol plané interdit le tir et interrompt un tir déjà commencé.** La descente volontaire avec main posée et la récupération d’une grande chute sont également incompatibles avec l’attaque.

Le rayon porte sur 700 unités depuis les mains, s’arrête sur le terrain et les plateformes, et élimine les crocodiles comme les scarabées qui le traversent. Les ennemis derrière le héros ou hors de la hauteur du rayon ne sont pas touchés. Les ennemis éliminés ne causent plus de collision : les scarabées explosent avec des fragments métalliques, tandis que les crocodiles brûlent et laissent des cendres ; les ennemis tués restent éliminés entre les vies. Seul un redémarrage du niveau ou une nouvelle partie les rétablit. La pause fige le geste, le rayon et son délai de récupération.

Le rayon et ses impacts sont calculés à 120 Hz ; le rendu se cale sur la position interpolée du héros. Le style retenu est le **plasma solaire de la proposition 2** : filaments dorés qui s’écoulent depuis les mains, canal lumineux irrégulier, étincelles et halo qui se dissipe après le tir. Les 76 images sont préparées à 120 images/s dans un atlas Full HD ; le jeu charge uniquement deux textures GPU, une par direction. Aucun calcul de turbulence, flou, redimensionnement ou transfert d’image complète n’est nécessaire pendant un tir. Le découpage à l’obstacle conserve la longueur réelle du rayon, sans étirer le plasma. Le halo final reste à la dernière position du tir et ne cause aucun dégât ; le vol plané, la mort ou le redémarrage l’annulent. Le GPU et le rendu logiciel utilisent un atlas RGBA qui conserve les filaments dorés sur le ciel bleu : leur couleur est composée avec sa transparence au lieu de saturer le fond en blanc. Le cœur reste lumineux et chaud. Les seize poses et leurs miroirs sont préchargés comme les autres sprites. Paramètres : `solar.py` et `plasma_fx.py`. [Reconstruction de l’atlas](assets/SOLAR-PLASMA.md). [Comparaison avant/après sur le ciel](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-color-demo.mp4), régénérable avec `python preview_plasma_color.py --native-check`. Dessins et prompts : [assets/HERO-SOLAR-PROMPTS.md](assets/HERO-SOLAR-PROMPTS.md). [Aperçu au sol, en saut et en vol plané](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-ray-demo.mp4), régénérable avec `python preview_solar.py` et les dépendances développeur optionnelles.

## Scarabées robotiques

Les six ennemis volants adoptent la **proposition 2** : titane argenté, mécanique sombre, visière et réacteur cyan. Leur vol possède 16 poses d’ailes et de pattes, un demi-tour en huit poses passant par une vue de face, ainsi qu’une légère inclinaison selon la montée ou la descente. Chaque ennemi utilise une phase d’ailes différente.

Un contact mortel déclenche une **électrocution du héros pendant 1,2 seconde** : éclair cyan relié au scarabée, corps crispé, deux révélations du squelette doré puis effondrement. En plein vol, le héros retombe avec les collisions du sol et des plateformes. La vibration couvre toute la séquence, la pause la suspend et les sauvegardes conservent sa phase. Les 16 poses dessinées deviennent **64 images par sens**, accompagnées d’un atlas d’éclairs orientés ; tout est préparé au chargement. Une seule vie est retirée et le scarabée reste vivant. La résurrection suit la mort, ou le Game Over si c’était la dernière vie ; le corps reste alors dans sa pose finale derrière le bilan. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-beetle-death-demo.mp4) · [Asset et prompt imagegen](assets/HERO-BEETLE-DEATH-PROMPT.md). Reproduire avec `python preview_beetle_death.py --native-check`.

En patrouille, leurs trajectoires restent sinusoïdales. Ils détectent le héros à 460 unités dans un cône avant d’environ 112°, uniquement hors demi-tour et si aucune plateforme ne masque la vue. Un héros derrière eux ne déclenche pas de poursuite. Dès la détection, ils accélèrent vers lui à une vitesse maximale de 300 unités/s et peuvent ensuite le suivre même s’il passe derrière eux. La poursuite n’a aucune limite de temps : ils abandonnent uniquement lorsque le héros s’éloigne à plus de 720 unités, puis regagnent progressivement leur patrouille. La protection de réapparition interrompt également une poursuite. Un délai de 1,5 seconde évite une reprise immédiate de la poursuite. Pendant la poursuite et le retour, ils glissent le long des obstacles au lieu de traverser la pierre. La protection de réapparition empêche la poursuite. Le contact demeure mortel. Le rayon solaire les neutralise immédiatement : la carapace se disloque en huit poses, avec éclat du réacteur, fragments métalliques et étincelles cyan. Une explosion en seize images ajoute des flammes orangées, puis un peu de fumée et des braises. La dislocation conserve sa durée de 0,34 seconde ; la fumée se dissipe sur une durée totale de 0,60 seconde. Les fragments, flammes et fumées sont purement visuels. Le vol, les demi-tours et la destruction suivent l’horloge de simulation et se figent en pause ; les positions sont interpolées pour le rendu.

Les miroirs, les inclinaisons et les poses sont préparés au chargement dans **un seul atlas GPU partagé**. Le jeu ne calcule aucune rotation et ne charge aucun sprite pendant le vol. Les collisions et la neutralisation par le rayon restent celles des ennemis existants. [Dessins et prompts](assets/ROBOT-BEETLE-PROMPTS.md). [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/robot-beetle-demo.mp4), régénérable avec `python preview_robot_beetle.py`. [Explosion à vitesse normale et au ralenti](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/beetle-explosion-demo.mp4), régénérable avec `python preview_beetle_explosion.py`.

## Panneau vers le désert

À la fin du niveau 01, un [panneau de bois ancien](assets/desert-direction-sign-v1.png) pointe vers la droite, en direction du désert, avec l’inscription **𓂧 𓈙 𓂋 𓏏 𓅟 𓈉**. Le décor transparent est préchargé sur le GPU et ne gêne pas le passage du héros. [Prompt et provenance](assets/DESERT-DIRECTION-SIGN-PROMPT.md).

## Score de la partie

En fin de niveau, les symboles des vies restantes rejoignent le score un par un. Le compteur du bilan et le score du HUD augmentent progressivement de **100 points par vie**. L’animation dépend du temps réel et dure au maximum 3,5 secondes, même avec beaucoup de vies. Elle ne consomme aucune vie réelle ; continuer immédiatement conserve le bonus complet. [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/level-life-bonus-demo.mp4), régénérable avec `python preview_level_bonus.py`.

Le score total apparaît dans le HUD, le bilan de chaque niveau et le Game Over. Le bilan sépare clairement « Score total » et « Points du niveau » sur deux lignes, bonus compris. Les points restent acquis après une mort, un changement de niveau ou un redémarrage manuel du niveau ; une nouvelle partie les remet à zéro. Le score est conservé dans les cinq cases de sauvegarde. Les anciennes sauvegardes démarrent à zéro, sans estimation rétroactive.

| Action | Points |
| --- | ---: |
| Éclat solaire | 10 |
| Fragment de Rê | 500 |
| Scarabée détruit | 100 |
| Vautour détruit | 200 |
| Crocodile détruit | 100 |
| Scorpion détruit | 300 |
| Gyrosphère détruite | 200 |
| Vase brisé | 10 |
| Niveau 01 terminé | 1 000 + 100 par vie restante |
| Niveau 02 terminé | 2 000 + 100 par vie restante |
| Niveau 03 terminé | 3 000 + 100 par vie restante |
| Niveau 04 terminé | 4 000 + 100 par vie restante |

Chaque collecte, destruction et bonus de fin est compté une seule fois. Le bonus utilise les vies restantes au franchissement de la sortie, y compris les vies supplémentaires. Les chiffres du HUD sont préchargés : un changement de score ne crée aucune nouvelle texture de texte pendant le jeu. Aperçus : [HUD](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/score-hud.png), [victoire](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/score-victory.png), [Game Over](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/score-game-over.png), régénérables avec `python preview_score.py`.

## Gardien solaire — vautour fauve robotique

Une mort au contact du vautour utilise la même électrocution de **1,2 seconde** que le scarabée : arcs depuis le robot, chute du héros s’il est en l’air, vibration continue, puis résurrection ou Game Over. La séquence respecte la pause et les sauvegardes.

Trois vautours de la **proposition 3** survolent uniquement la seconde moitié du niveau, autour de x = 5 950, 7 520 et 9 000 : titane argenté, ornements égyptiens dorés, collerette mécanique blanche et réacteur cyan.

Ils repèrent le héros devant eux et en contrebas à **650 unités**, si les plateformes ne masquent pas la vue. Une préparation visible de **0,40 seconde** précède le piqué à **780 unités/s**. La visée suit le héros encore visible pendant les 0,28 premières secondes de préparation, puis se verrouille pour les 0,12 dernières secondes et tout le piqué : une esquive tardive reste possible. Le robot freine et remonte, puis rejoint progressivement sa patrouille. Il respecte les obstacles, les contourne lors du retour et attend au moins trois secondes avant une nouvelle acquisition. La protection de réapparition empêche ses attaques.

Le contact avec le corps est mortel, avec une détection continue même pendant le piqué rapide. Le rayon solaire le détruit immédiatement : dislocation métallique, flammes, fumée et débris inoffensifs. Les vautours détruits restent éliminés après une mort du héros ; un redémarrage du niveau ou une nouvelle partie rétablit les trois vautours.

**72 poses dessinées** : vol plané 24, préparation 8, piqué 8, remontée 8, demi-tour 8, destruction 16. Leurs miroirs et six angles de piqué sont préparés au chargement, soit 216 variantes dans un seul atlas GPU. Les positions et animations sont interpolées sur l’horloge de simulation, sans chargement, rotation ni miroir pendant le jeu ; la pause les fige.

[Dessins et prompts](assets/SOLAR-GUARDIAN-PROMPTS.md) · [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-guardian-demo.mp4), régénérable avec `python preview_vulture.py` (`--native-check` pour le rendu GPU).

## Mort par chute dans un trou

Chaque trou possède un dégradé de profondeur : le bord laisse voir le décor éclairé, puis la lumière diminue progressivement jusqu’au noir au fond. Le noir est atteint à 95 unités sous le bord au niveau 01, 85 au niveau 02 et 75 au niveau 03. Les trous du temple sont remplis par une maçonnerie dédiée, issue de la texture de pierre du premier plan : blocs plus petits, joints décalés et parois latérales convergentes suggèrent un puits en retrait. Cette paroi opaque masque entièrement le décor de la salle, puis le dégradé assombrit ensemble les pierres et le héros. La rivière conserve son rendu aquatique. Les masques sont préchargés et suivent les mêmes coordonnées interpolées que le décor. Aperçus : `python preview_pit_lighting.py`.

La chute dans un trou déclenche une séquence rapide de **0,75 seconde** : fondu de 0,10 s depuis la pose aérienne, puis bras qui s’agitent et cape soulevée pendant la disparition vers le bas. Les 64 images par sens et le retour de boucle sont interpolés et préchargés. Le déclenchement intervient dès que le héros passe irréversiblement sous le bord, avant qu’il quitte l’écran ; la caméra ne plonge pas avec lui. Les commandes sont neutralisées et la manette vibre pendant la séquence. Pause et sauvegardes conservent sa progression ; la résurrection ou le Game Over attend la fin du clip. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-pit-death-demo.mp4) · [Dessin et prompts](assets/HERO-PIT-DEATH-PROMPTS.md). Régénérer : `python preview_pit_death.py`.

## Mort par noyade


La mort dans la rivière du niveau 02 possède une séquence de **2,6 secondes** : chute avec élan amorti, immersion et éclaboussures, surgissement de mâchoires de crocodile, dévoration puis disparition sous l’eau. La chute et la noyade passent derrière les poteaux et le devant des passerelles. Aucun avertissement ne révèle la dangerosité de la rivière. Le héros est découpé au niveau de l’eau pendant l’immersion ; les derniers remous se dissipent avant la résurrection ou le Game Over. Les 64 images par sens et les effets d’eau sont préchargés. Vibrations, pause et sauvegardes conservent la progression ; les crocodiles du niveau ne sont pas modifiés par cet effet local. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-water-death-demo.mp4) · [Dessin et prompt](assets/HERO-WATER-DEATH-PROMPT.md). Régénérer : `python preview_water_death.py`.

## Mort par les braseros

Le feu des braseros déclenche une séquence de **1,6 seconde minimum** : retrait au contact, protection du visage, embrasement du costume et de la cape, chute sans planage, effondrement puis extinction. Le costume reste noirci et une fumée grise accompagne les dernières braises. L’animation attend l’atterrissage avant l’effondrement ; la résurrection ou le Game Over commence ensuite. La manette vibre de façon irrégulière pendant la brûlure puis plus légèrement pendant l’extinction. Les 64 poses par sens et les nappes de feu sont préchargées sur le GPU. L’embrasement forme une enveloppe continue sur la tête, les membres, le torse et la cape : le feu suit la silhouette dans chaque pose, ses turbulences sont interpolées et son extinction est continue. Pause et sauvegardes conservent la progression. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-fire-envelope-v2-death-demo.mp4) · [Asset et prompt imagegen](assets/HERO-FIRE-DEATH-PROMPT.md). Régénérer : `python preview_fire_death.py`.

## Mort par le tir des scorpions

Le contact avec le corps du scorpion provoque la même mort électrique que les scarabées et les vautours robots : décharges depuis la carapace, convulsions puis effondrement en **1,2 seconde**. La manette vibre pendant la séquence ; les commandes sont neutralisées, et la résurrection ou le Game Over attend la fin de l’animation. La pause et les sauvegardes conservent le scorpion responsable de la décharge. Ses projectiles gardent la mort par brûlure décrite ci-dessous.

Les projectiles des scorpions déclenchent une mort spécifique du héros : brûlure incandescente au contact, recul selon la trajectoire du tir, chute inerte puis effondrement avec une petite fumée. Les 64 images par sens et les effets sont préchargés sur le GPU. La durée minimale est de **1,4 seconde** ; une chute aérienne attend l’atterrissage et la fin de l’effondrement avant la résurrection ou le Game Over. La vibration est forte à l’impact, puis plus légère pendant la chute. Pause, reprise et sauvegardes sont prises en charge, y compris si le corps tombe dans un trou. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-laser-death-demo.mp4) · [Asset et prompt imagegen](assets/HERO-LASER-DEATH-PROMPT.md). Régénérer : `python preview_laser_death.py`.

## Mort par les lames des plateformes

La mort par les lames des plateformes dispose de sa propre animation de **1,2 seconde** : choc tranchant avec une courte trace de sang, cape soulevée, puis chute inerte et effondrement. Les 16 poses dessinées donnent 64 images préchargées par sens, sans transformation d’image pendant le jeu. Une seule vie est retirée ; la séquence précède la résurrection ou le Game Over. Pause, sauvegardes et vibration pendant toute la séquence sont prises en charge. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-blade-death-demo.mp4) · [Asset et prompt imagegen](assets/HERO-BLADE-DEATH-PROMPT.md). Régénérer : `python preview_blade_death.py --native-check`.

## Crocodile du Nil

Pendant la résurrection après dévoration, le crocodile conserve sa dernière pose jusqu’au flash. L’ancienne attaque et son dernier intervalle de déplacement ne sont pas rejoués par l’interpolation. La caméra reste stable et la remise en patrouille a lieu sous le flash. Vérification GPU reproductible : `python preview_crocodile_resurrection.py`.

Premier ennemi terrestre, dessiné d’après l’illustration fournie : longue queue recourbée, écailles cuirassées et silhouette basse. Il dispose de **16 poses de marche, 8 poses d’attaque/récupération, 8 poses de retournement et 24 poses de combustion**, dans les deux directions, préchargées sur le GPU.

Une mort au contact déclenche désormais une **séquence de dévoration de 1,75 seconde** : prise depuis la position réelle du héros, saisie par les mâchoires, soulèvement puis disparition de la cape. Les 16 poses dessinées sont déclinées en **64 images par sens**, préparées dans deux atlas GPU. Une seule vie est retirée au contact ; la réapparition, ou le Game Over pour la dernière vie, attend la fin du clip. La manette vibre pendant toute la séquence si cette option est activée ; la pause arrête la vibration et la reprise relance uniquement la durée restante. Les commandes restent neutralisées pendant l’animation, qui se fige en pause et peut être sauvegardée puis rechargée. Les anciennes sauvegardes restent compatibles. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-crocodile-death-demo.mp4) · [Asset et prompts imagegen](assets/HERO-CROCODILE-DEATH-PROMPTS.md). Régénérer l’aperçu avec `python preview_crocodile_death.py --native-check`.

Touché par le rayon solaire, le crocodile s’enflamme, s’affaisse et se réduit progressivement en cendres en **1,2 seconde**, sans explosion ni morceaux projetés. Il cesse immédiatement de se déplacer et de blesser le héros. Les flammes et la fumée se dissipent, puis un petit tas de cendres reste au sol jusqu’au redémarrage du niveau ou à une nouvelle partie, y compris après une mort du héros. La pause fige cette animation. [Dessin et prompt](assets/CROCODILE-BURN-PROMPT.md). [Aperçu normal et au ralenti](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/crocodile-burn-demo.mp4), régénérable avec `python preview_crocodile_burn.py`.

Le demi-tour dure environ **0,16 seconde** : le crocodile pivote sur place par une vue de face avant de repartir. Il se déclenche aux limites de patrouille, lorsqu’il doit revenir dans sa zone après une charge et avant de viser un héros situé derrière lui. Le sens de déplacement change à la fin du pivot ; la zone de contact suit le raccourcissement de la silhouette pendant la rotation. Si le héros s’éloigne ou saute hors de portée pendant le demi-tour, l’attaque est annulée. `output/crocodile-turn-demo.mp4` présente la rotation à vitesse normale puis au ralenti ×4.

Le contrôle natif du retournement est enregistré dans `output/crocodile-turn-validation.json` : les huit poses dans chacun des deux sens ont été observées, avec toutes les textures de rotation encore en cache GPU. La cadence de cet essai était variable (47,96 FPS, P95 34,15 ms) ; le résultat de cadence ci-dessous décrit l’essai antérieur de marche/attaque.

Une comparaison contrôlée dans la même fenêtre (`output/crocodile-turn-comparison.json`) a ensuite mesuré 59,70 FPS avec un miroir instantané et 59,13 FPS avec le retournement animé ; le P95 passe de 17,38 à 17,53 ms et la préparation CPU médiane reste autour de 1,3 ms. Les mesures dépendent de la présentation de l’environnement de test.

Trois crocodiles gardent des portions de sol continues. Le premier se trouve avant la première fosse. Ils patrouillent lentement, se tournent vers le héros lorsqu’il s’approche près du sol, se ramassent brièvement et ouvrent la gueule avant une charge fulgurante. La direction de la charge est engagée au départ ; le crocodile ne suit pas le héros en plein mouvement. Il s’arrête avant les fosses et récupère avant de repartir.

| Paramètre | Valeur dans les unités du niveau |
| --- | --- |
| Marche | 28 unités/s |
| Détection | 250 unités du centre du corps, près du sol |
| Préparation de l’attaque | 0,12 s |
| Charge | 1 050 unités/s pendant au plus 0,24 s |
| Récupération | 0,85 s |

Un contact avec le corps ou la charge est mortel et renvoie au dernier point de reprise. La protection temporaire de réapparition reste valable. Sauter assez haut et planer permet de le dépasser. Les collisions sont vérifiées sur le trajet relatif complet du joueur et du crocodile, même si une charge passe entre deux positions affichées. Seuls les crocodiles encore vivants reviennent à leur position initiale après la mort du héros ; les crocodiles tués restent en cendres.

`output/crocodile-demo.mp4` montre une approche mortelle suivie d’un passage réussi par saut et vol plané. Pour la régénérer : `python preview_crocodile.py` (encodeur développeur optionnel `imageio-ffmpeg`). La vérification en plein écran se lance avec `python preview_crocodile.py --native-check` ; les données sont enregistrées dans `output/crocodile-gpu-timing.json`. L’essai sur l’écran principal à 60 Hz a mesuré **59,98 FPS, un P95 de 17,00 ms et aucun intervalle supérieur à 25 ms sur 359 mesures**, avec toutes les textures du crocodile présentes en cache. Les deux scénarios de collision ont également réussi dans cette vérification GPU.

## Fluidité

La simulation fonctionne à **120 Hz**, indépendamment de la fréquence d’affichage. Le rendu interpole les positions du personnage et de la caméra entre les pas de simulation. La caméra anticipe la course, ralentit progressivement et reste à l’intérieur du niveau.

**Trois véritables images indépendantes** composent l’arrière-plan :

| Plan | Contenu | Déplacement par rapport à la caméra |
| --- | --- | --- |
| Lointain | Ciel, pyramides et horizon | 0,08 × |
| Intermédiaire | Sphinx et temple | 0,24 × |
| Proche | Ruines et palmiers | 0,48 × |

Les trois positions proviennent de la même caméra interpolée, au même instant de rendu. Chaque position absolue est arrondie une seule fois au **pixel Full HD** le plus proche : aucune accumulation de petits déplacements susceptible de perdre des fractions de pixel. Les deux plans transparents se répètent sur une largeur entière, sans trou aux raccords. Le terrain jouable utilise sa propre caméra arrondie une seule fois, commune à tous ses objets fixes. Les unités de physique et les proportions du niveau sont conservées ; la projection vers les pixels Full HD se fait directement pour chaque objet.

La boucle utilise une horloge monotone haute précision. **Aucune limite de 240 FPS ne s’ajoute à la VSync.** Sous Windows, le jeu privilégie Direct3D 11, puis le choix automatique SDL, puis l’affichage logiciel si nécessaire. Il demande la VSync et vérifie le drapeau de présentation synchronisée du moteur SDL actif. La fréquence est lue sur le moniteur contenant la fenêtre ; elle est relue lors des déplacements et des bascules plein écran. Sans VSync disponible, une temporisation par échéances absolues suit la fréquence détectée, ou 60 Hz si elle est inconnue, sans rafales de rattrapage après un retard.

**Rendu GPU natif 1 920 × 1 080** : les trois plans, le terrain, les sprites, les formes et les textes sont composés dans une texture cible Full HD sur le GPU. Les textures sont chargées en mémoire graphique et réutilisées. Les formes courbes sont rasterisées une fois puis mises en cache ; les rectangles sont dessinés directement par le moteur. Le jeu ne redessine pas une image 720p sur le CPU pour l’agrandir, et ne transfère pas une image complète du CPU au GPU à chaque rafraîchissement. La présentation effectue une copie GPU de la cible Full HD vers l’écran, puis un seul échange synchronisé. La lecture des pixels vers le CPU est réservée aux captures explicitement demandées. Un rendu CPU Full HD reste disponible si le moteur accéléré ne peut pas être créé.

**Pixel-perfect** : les coordonnées et rectangles de destination sont entiers dans la cible Full HD. Les textes sont rasterisés à la taille Full HD et les poses du héros sont préparées à cette définition à partir de l’atlas original. Sur un écran 1 920 × 1 080, la présentation est exactement **1:1**, sans les anciennes bandes internes du rendu 720p. Sur un écran 3 840 × 2 160, elle est agrandie exactement **×2 par le GPU**, au plus proche. Sur les formats non multiples, l’image reste centrée avec des bandes pour conserver les pixels et les proportions. La taille minimale de fenêtre est 1 920 × 1 080 lorsque SDL permet de la fixer ; une sortie plus petite peut rogner l’image.

F3 indique les FPS mesurés, le 95e percentile des intervalles entre présentations, la fréquence détectée, le moteur, l’état déclaré par SDL de la VSync, la composition GPU ou le repli CPU, ainsi que le nombre de textures en cache. Ce drapeau confirme l’acceptation de la demande par SDL ; il ne mesure pas physiquement le balayage de l’écran. Une cadence parfaite sans aucune image retardée ne peut pas être garantie face à une surcharge, au pilote ou au compositeur Windows, notamment en fenêtre ou sur un autre moniteur. Les pixels des plans lents se déplacent naturellement moins souvent que ceux des plans proches. La perte de focus met automatiquement la partie en pause.

F11 conserve le moteur de rendu existant pendant la bascule. Si le pilote refuse cette opération, le jeu recrée proprement l’affichage et peut utiliser un mode logiciel de secours. Si aucun mode plein écran n’est accepté, il revient en fenêtre.

Avant la première image jouable, le jeu prépare aussi hors écran l’accueil, le HUD, l’aide et la pause, toutes les valeurs du compteur d’éclats, les avertissements de la jauge, les ombres et les formes courantes des particules. Ces préparations ne font pas avancer la simulation, ne présentent aucune image à l’écran et ne lisent pas les pixels GPU. Elles sont réappliquées après une recréation du moteur de rendu. Un ramasse-miettes est exécuté une fois après le chargement ; il reste actif normalement pendant le jeu.

Le panorama et les textures sont préchargés avant la partie. Les textures sont également utilisées une fois dans la cible GPU hors écran pour préparer leur première apparition, sans présentation parasite ni lecture de pixels vers le CPU. Les sons sont synthétisés localement, sans téléchargement. Il n’y a aucune dépendance réseau pendant le jeu.

La descente volontaire est montrée dans [cet aperçu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-drop-demo.mp4), régénérable avec `python preview_drop.py`. Les dessins et leur prompt sont conservés dans [assets/HERO-DROP-PROMPT.md](assets/HERO-DROP-PROMPT.md).

## Vérification

`python -m unittest discover -s tests -v`

Les tests couvrent la physique, la collecte, les ennemis, les reprises, la victoire, les manettes, le plein écran et ses replis, les rapports de parallaxe, l’absence de dérive et de trous de raccord, l’interpolation commune, les coordonnées Full HD, la transparence des plans, l’agrandissement entier et la cadence à 60/75/120/144/165/240/360 Hz sans double limiteur. Ils vérifient aussi la réutilisation et le préchauffage hors écran des textures, l’absence de transfert d’image complète ou de lecture GPU dans la boucle de composition, le cycle complet de 24 poses à 60 Hz, la phase indépendante de la cadence de simulation, les transitions aériennes et les ancrages des sprites. La jauge solaire est vérifiée pour la consommation indépendante de la cadence, le coût unique du tir, les réserves insuffisantes, la recharge, la fluidité de la barre, la pause et les commandes de réveil. Pour les crocodiles : patrouille, déclenchement, charge engagée, limites de sol, récupération, collision continue, saut, protection de réapparition, placements, retournement stationnaire, abandon d’une attaque devenue hors de portée, contact pendant la rotation, combustion biologique, cendres persistantes et 56 poses graphiques.

`python tools/profile_startup.py --output output/startup-profile.json` mesure les toutes premières images, sans retirer une période de chauffe. Le rapport distingue mise à jour, composition, présentation synchronisée, créations de textes, formes et transferts de textures ; il compare le premier parcours à une reprise identique. Les mesures de présentation dépendent aussi du système et ne constituent pas une mesure physique du balayage.

`python verify_display.py` ouvre une vraie fenêtre, mesure le défilement en fenêtre, en plein écran et après retour en fenêtre, puis vérifie dix bascules. Échap permet d’interrompre la vérification. Les mesures sont enregistrées dans `output/fullhd-gpu-timing.json`. Le test rapporte aussi les images dont l’intervalle dépasse 1,5 fois la période de l’écran ; il ne masque pas les retards de présentation.

Un essai distinct du démarrage plein écran sur l’écran principal à 60 Hz, avec F3 activé, est enregistré dans `output/fullhd-fullscreen-timing.json` : **59,97 FPS, médiane 16,71 ms, P95 17,72 ms et aucune image au-delà de 25 ms sur 359 intervalles mesurés**. La préparation CPU médiane est de 2,67 ms. Ces chiffres décrivent cette séquence, et ne garantissent pas la même cadence pour tous les moniteurs ou toutes les charges système. La recréation du moteur GPU et le repli après refus du moteur accéléré ont aussi été vérifiés dans une vraie fenêtre.

Pour une capture sans fenêtre : `python main.py --headless --play --frames 10 --screenshot capture.png`.

## Assets et références

La musique **JumpingJack – The Lone Flyer**, créée avec Suno et fournie pour le projet, commence pendant le chargement avec un fondu de 1,2 seconde et accompagne les menus et la pause. Elle se poursuit entre les pages, s'efface sur 2 secondes au lancement du jeu et reprend à la même position au retour. Dans la configuration, **Effets sonores** et **Musique des menus** ont chacun un volume mémorisé de 0 à 100 %, réglable avec gauche/droite ; Entrée/A coupe ou rétablit le son. La source reste intacte ; l'adaptation et sa reconstruction sont documentées dans [assets/audio/README.md](assets/audio/README.md).

Les vidéos et illustrations de référence fournies restent locales et ne sont pas distribuées dans le dépôt. Elles ne sont pas nécessaires au lancement. Les images du jeu et leurs sources générées sont enregistrées dans `assets/`. Les prompts et leur provenance figurent dans [assets/PROMPTS.md](assets/PROMPTS.md), [assets/PARALLAX-PROMPTS.md](assets/PARALLAX-PROMPTS.md), [assets/HERO-ANIMATION-PROMPTS.md](assets/HERO-ANIMATION-PROMPTS.md), [assets/CROCODILE-PROMPTS.md](assets/CROCODILE-PROMPTS.md) et [assets/HERO-TURN-PROMPTS.md](assets/HERO-TURN-PROMPTS.md).

Références techniques : [Pygame — affichage et VSync](https://www.pygame.org/docs/ref/display.html), [Pygame 2.6.1 — textures et cibles du moteur SDL2](https://github.com/pygame/pygame/blob/2.6.1/src_c/cython/pygame/_sdl2/video.pyx), [SDL — indicateurs du moteur de rendu](https://wiki.libsdl.org/SDL2/SDL_RendererFlags), [SDL — fréquence du moniteur](https://wiki.libsdl.org/SDL2/SDL_GetCurrentDisplayMode).

Les scarabées utilisent désormais les animations robotiques décrites ci-dessus. Le parcours sert de base pour régler ensemble le ressenti des sauts, la vitesse et la caméra avant de développer d’autres niveaux.

Les 21 tests des Exécuteurs couvrent les angles de tir, la visibilité, les collisions continues, les obstacles, la posture accroupie, la perte de vie avec vibration, la pause, les sauvegardes et la conservation des ennemis détruits. La galerie native est vérifiée sous Direct3D 11, avec 24 poses de marche, les orientations de 0 à 90 degrés, le retournement et aucun nouveau transfert de texture pendant le rendu.

Les sauvegardes sont vérifiées sur les cinq cases, sur les douze niveaux, pendant une chute de plateforme, un tir et la pose assise ; les tests couvrent aussi les ennemis éliminés, les fichiers invalides, l’échec du remplacement atomique, l’annulation d’un écrasement et la consommation de la validation au chargement.
