# Mécaniques de jeu, héros et ennemis

## Vies et Game Over

Une nouvelle partie commence avec **trois vies**, représentées en haut à gauche par le **faucon doré de la poitrine du héros**, extrait du sprite frontal. Chaque mort par ennemi, chute ou pics retire exactement une vie et conserve la vibration de mort. Chaque entrée dans un nouveau niveau devient immédiatement le point de reprise initial : tant qu’il reste une vie, le héros y réapparaît avec sa protection temporaire, ou au dernier obélisque activé dans ce niveau.

Avant chaque reprise, le **symbole de la vie consommée quitte son emplacement dans le HUD**, rejoint le centre de l’écran et devient géant. Un halo doré accompagne le zoom, puis un flash lumineux masque le retour au point de reprise : le héros apparaît au pic du flash, à **0,94 seconde**, et la lumière se dissipe. La séquence dure **1,28 seconde**. Après une mort par crocodile, elle attend la fin de la dévoration ; à zéro vie, seul le Game Over se déclenche. Les commandes et les collisions restent suspendues pendant la transition, puis attendent le relâchement des touches maintenues. La pause et les sauvegardes conservent la phase de la résurrection. Le zoom utilise une version haute définition fidèle au faucon du HUD et la mise à l’échelle du GPU, sans nouvelle texture pendant le clip. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-resurrection-demo.mp4) · [Emblème et prompt imagegen](../assets/RESURRECTION-PROMPT.md). Régénérer avec `python tools/preview_resurrection.py --native-check`.

À zéro vie — donc à la **troisième mort sans bonus** — le monde se fige et un grand **GAME OVER** apparaît sur le décor assombri. La dernière mort déclenche une vibration d’une seconde et un motif sonore descendant de 1,29 seconde, une seule fois, en respectant les options de son et de vibrations. Le bilan affiche le niveau atteint, les éclats ramassés, le temps joué et les morts cumulés sur toute la partie. Ces totaux survivent aux changements de niveau, aux redémarrages du niveau et aux sauvegardes. Les anciennes sauvegardes restent compatibles ; leurs niveaux précédemment terminés n’ayant pas de totaux enregistrés, seuls les compteurs disponibles à la reprise peuvent être comptés.

Après un Game Over, la partie est terminée : **Entrée, Start ou A** démarrent une **nouvelle campagne au niveau 01**, avec trois vies, zéro médaillon et des compteurs remis à zéro. Le retour au menu principal puis « Jouer » démarre une nouvelle campagne au niveau 01. Recommencer le niveau par **R ou View** conserve les vies restantes et les médaillons : cela ne rend pas de vie. Continuer après les niveaux 01 à 19 conserve l’inventaire et cumule le bilan ; après le niveau 20, la même partie recommence au 01 avec le multiplicateur de vitesse du cycle suivant. Les écrans de fin de niveau affichent aussi les éclats, le temps et les morts du niveau terminé. Trois médaillons accordent automatiquement une vie supplémentaire et sont consommés ; les niveaux déjà récompensés restent mémorisés pendant le cycle pour empêcher un double ramassage.

Les symboles et l’écran de Game Over sont préparés avant la partie pour éviter un chargement lors de la troisième mort. Un Game Over interrompt également l’animation de tir du héros ; le rendu accepte un rayon annulé entre la simulation et l’affichage, au sol, en l’air ou accroupi. [Démonstration des trois morts et du redémarrage](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/lives-demo.mp4), régénérable avec `python tools/preview_lives.py --native-check`.

## Médaillon de Rê

Un seul **Fragment de Rê** se trouve à **x = 6 540, y = 185**, vers les deux tiers du niveau. Ce médaillon doré au relief de faucon mesure deux fois la taille d’un éclat solaire. Il faut atteindre le sommet d’un saut depuis la plateforme voisine (x = 6 510, y = 455) pour le ramasser. Son flottement, ses scintillements et ses quatre particules suivent la simulation ; les 48 poses sur 2,4 secondes sont préparées dans un atlas GPU avant la partie.

Le HUD affiche la progression sur **trois médaillons**. Le troisième accorde immédiatement **une vie supplémentaire**, remet le compteur à zéro et affiche **« VIE +1 OBTENUE »** pendant trois secondes. Chaque niveau ne peut fournir son médaillon qu’une seule fois par partie : une mort ou un redémarrage du niveau conserve le compteur et ne fait pas réapparaître le médaillon. Une nouvelle partie ou la fermeture du jeu réinitialise cet inventaire. Ce collectible ne recharge pas l’énergie et ne modifie pas les 52 éclats solaires.

Le ramassage joue une courte mélodie ascendante de quatre notes, qui respecte le réglage du son. [Dessin et prompt](../assets/RA-MEDALLION-PROMPT.md) · [Animation avec mélodie](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/ra-medallion-demo.mp4), régénérable avec `python tools/preview_medallion.py --native-check` pour le GPU. Les tests vérifient l’accessibilité avec la physique réelle, le plafond, la conservation, l’unicité du ramassage, le HUD et le son.

## HUD — Bandeau royal

Le HUD est transparent et épuré : vies et score à gauche, titre, jauge et niveau centrés sur l’écran, éclats et médaillons à droite. Les ornements latéraux, les séparateurs et les libellés permanents « Énergie solaire » et « Échap / Start » sont supprimés. Le score se centre selon sa longueur. Les textes, les alertes et la progression de la tour ont un contour sombre et une ombre locale, préparés au chargement. Six emplacements accueillent les symboles de vie ; la résurrection part de leur emplacement. Les traductions gardent des marges et des largeurs limitées par zone. Les avertissements d’énergie apparaissent dans le réservoir. Le placement est vérifié dans les vingt langues et les quatre niveaux, y compris avec de grandes valeurs de compteurs. [Aperçu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/royal-hud-level1-fr.png) · [Exemple cyrillique](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/royal-hud-level3-ru.png) · [Historique graphique](../assets/HUD-ROYAL-BANNER-PROMPT.md). Régénérer : `python tools/preview_royal_hud.py`.

## Jauge solaire

Le design **Ailes d’Horus** associe une tête de faucon et des plumes dorées à un réservoir de plasma animé. Les 96 poses, dans leurs variantes dorée et orangée, sont regroupées en deux atlas GPU préchargés ; la fenêtre s’assombrit quand l’énergie est épuisée. L’animation respecte la pause et la baisse fluide existante. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-gauge-horus-demo.mp4) · [Asset et prompt imagegen](../assets/SOLAR-GAUGE-HORUS-PROMPT.md). Régénérer : `python tools/preview_solar_gauge.py`.

Les 52 objets à ramasser utilisent le dessin **« Cristal solaire »** : ambre facettée, lumière intérieure, halo et braises discrètes. Les 48 poses sur 1,6 seconde sont préparées dans un atlas GPU unique avant la partie. Chaque cristal flotte et pulse avec une phase différente ; la pause fige l’animation. Le HUD utilise le même cristal. [Sprite et prompt](../assets/SOLAR-CRYSTAL-PROMPT.md) · [Aperçu animé et recharge](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-crystal-demo.mp4), régénérable avec `python tools/preview_crystal.py` (`--native-check` pour le GPU).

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

Après une chute, le héros amortit le contact avec le sol ou une plateforme en fléchissant naturellement les genoux, puis se redresse en **0,24 seconde pour une petite chute**. Une arrivée en vol plané ne déclenche pas cette réception. La détection conserve le type de descente et la vitesse au moment exact du contact, avant leur remise à zéro par la physique. Courir reste possible pendant les réceptions légère et moyenne et un nouveau saut les interrompt immédiatement. Les huit dessins et leur prompt sont décrits dans [assets/HERO-LANDING-PROMPT.md](../assets/HERO-LANDING-PROMPT.md).

Deux niveaux supplémentaires dépendent de la hauteur réellement descendue depuis le sommet du saut ou le dernier passage en vol plané :

| Hauteur de chute (unités du niveau) | Réception | Durée | Commandes |
| --- | --- | --- | --- |
| Moins de 160 | Flexion légère | 0,24 s | Déplacement et saut disponibles |
| De 160 à moins de 280 | Flexion plus profonde | 0,32 s | Déplacement et saut disponibles |
| 280 et plus | Une main et un genou au sol, vue de côté | 0,60 s | Immobilisation et saut suspendu pendant la récupération |

La plus haute plateforme est à 320 unités au-dessus du sol. La mesure s’arrête au support réellement atteint : tomber sur une plateforme intermédiaire réduit donc la réception. Le vol plané remet la mesure à zéro ; se poser en planant ne déclenche aucune flexion. La pause fige aussi la récupération. Les paramètres se trouvent dans `hero_animation.py`, les dessins et prompts dans [assets/HERO-LANDING-LEVELS-PROMPTS.md](../assets/HERO-LANDING-LEVELS-PROMPTS.md). Comparaison des trois hauteurs et du vol plané : [aperçu vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-landing-levels-demo.mp4), régénérable avec `python tools/preview_landing_levels.py`.

L’aperçu [réception après chute / arrivée en planant](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-landing-demo.mp4) compare les deux cas sur le sol et sur une plateforme. Pour le régénérer : `python tools/preview_landing.py` (dépendances développeur optionnelles).

Le héros dispose aussi d’un demi-tour rapide d’environ **0,16 seconde**, avec des poses dédiées au sol et en l’air. Une nouvelle inversion de commande fait repartir la rotation en sens inverse, sans saut d’image. Les déplacements, le saut et le vol plané restent immédiatement disponibles. La phase de course continue pendant le pivot, puis reprend à la pose correspondant à la distance parcourue. L’aperçu est `output/hero-turn-demo.mp4` ; le contrôle natif des 16 nouvelles poses et de leur cache GPU est enregistré dans `output/hero-turn-validation.json`.

Un aperçu avant/après à 60 FPS est disponible dans `output/hero-course-compare.mp4`. Le script développeur `python tools/preview_hero.py` permet de le régénérer ; il utilise le paquet optionnel `imageio-ffmpeg`, qui n’est pas nécessaire pour jouer.

Vérification native de la course animée : `python tools/verify_display.py --fullscreen-only --frames 360 --output output/hero-animation-gpu-timing.json`. Sur l’écran principal à 60 Hz : **59,97 FPS, P95 17,92 ms, maximum 18,55 ms et aucun intervalle supérieur à 25 ms sur 360 mesures**, dans la version à 42 poses, toutes présentes et toujours en cache GPU. La préparation CPU médiane était de 1,77 ms ; les dix bascules plein écran ont aussi réussi. Ces chiffres décrivent cet essai, pas une garantie pour toute charge système.

## Accroupissement et tir bas

Maintenir le stick ou la croix vers le bas sur un support fait s’accroupir le héros en **0,24 seconde** ; relâcher le fait se relever avec les mêmes poses en sens inverse. Au clavier : Bas ou S. Le héros reste sur place ; gauche/droite change le côté visé. Cette posture réduit progressivement sa hauteur de collision de 54 à 32 unités. Elle n’est pas disponible en l’air, pendant une descente de plateforme ou une récupération lourde. Bas + saut conserve la descente volontaire depuis une plateforme.

**RT / R2, B ou F** permettent de tirer accroupi : le héros joint ses mains et le rayon horizontal part à 28 unités au-dessus des pieds, contre 54 debout. Le coût reste de 30 points. À énergie insuffisante, le geste s’effectue sans rayon. Un appui au début de l’accroupissement attend la fin de la descente avant de lancer le geste ; relâcher Bas pendant cette préparation l’annule. Une fois le tir lancé, la posture reste basse jusqu’à la fin du geste, même si Bas est relâché. Sauter interrompt le tir accroupi. Le réveil depuis le repos consomme la commande Bas comme les autres commandes, sans accroupissement immédiat.

Les seize nouvelles poses et leurs miroirs sont préchargés. [Dessins et prompts](../assets/HERO-CROUCH-PROMPTS.md). [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-crouch-demo.mp4), régénérable avec `python tools/preview_crouch.py` ; ajouter `--native-check` pour le rendu GPU.

## Repos en tailleur

Après **six secondes sans commande**, le héros s’assoit en tailleur, uniquement s’il est immobile sur le sol ou une plateforme, hors saut, tir, descente volontaire et réception. La descente utilise **48 poses sur 0,8 seconde**, puis le héros reste assis jusqu’à une nouvelle commande.

Une touche du clavier, un bouton ou une direction de la manette déclenche un relevé de 0,8 seconde. Une interruption de la descente inverse le geste depuis la pose actuelle. L’appui de réveil sert uniquement au relevé : aucun saut, tir, déplacement ou autre action n’est mis en attente. Les commandes reçues pendant le relevé sont également consommées. Une fois debout, relâcher les commandes puis effectuer un nouvel appui permet de reprendre le jeu. Les commandes maintenues empêchent de se rasseoir, avec une zone morte pour les sticks et une prise en compte des gâchettes au repos. La pause fige le délai et la pose ; la mort et le redémarrage effacent cet état. Les ennemis continuent d’agir pendant le repos.

Les poses et leurs miroirs sont préchargés, avec un ancrage commun et un échantillonnage sur l’horloge de simulation interpolée. Paramètres : `rest.py`. [Dessins et prompts](../assets/HERO-REST-PROMPTS.md). [Aperçu vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-rest-demo.mp4), régénérable avec `python tools/preview_rest.py`.

## Rayon solaire

**F au clavier ou RT (R2) / B à la manette** déclenche le rayon solaire. Le héros joint les mains devant lui, prépare son tir pendant 0,15 seconde puis émet un rayon horizontal doré pendant 0,15 seconde. Le geste complet dure 0,40 seconde ; deux départs de tir sont espacés d’au moins 0,64 seconde. Le maintien du bouton ne répète pas l’attaque et un appui pendant la récupération ne met pas de tir en attente.

Le héros peut tirer au sol, pendant la montée du saut ou la chute, avec une animation adaptée. Le tir conserve sa direction de départ et suit la position du héros ; les déplacements et le saut restent disponibles. **Le vol plané interdit le tir et interrompt un tir déjà commencé.** La descente volontaire avec main posée et la récupération d’une grande chute sont également incompatibles avec l’attaque.

Le rayon porte sur 700 unités depuis les mains, s’arrête sur le terrain et les plateformes, et élimine les crocodiles comme les scarabées qui le traversent. Les ennemis derrière le héros ou hors de la hauteur du rayon ne sont pas touchés. Les ennemis éliminés ne causent plus de collision : les scarabées explosent avec des fragments métalliques, tandis que les crocodiles brûlent et laissent des cendres ; les ennemis tués restent éliminés entre les vies. Seul un redémarrage du niveau ou une nouvelle partie les rétablit. La pause fige le geste, le rayon et son délai de récupération.

Le rayon et ses impacts sont calculés à 120 Hz ; le rendu se cale sur la position interpolée du héros. Le style retenu est le **plasma solaire de la proposition 2** : filaments dorés qui s’écoulent depuis les mains, canal lumineux irrégulier, étincelles et halo qui se dissipe après le tir. Les 76 images sont préparées à 120 images/s dans un atlas Full HD ; le jeu charge uniquement deux textures GPU, une par direction. Aucun calcul de turbulence, flou, redimensionnement ou transfert d’image complète n’est nécessaire pendant un tir. Le découpage à l’obstacle conserve la longueur réelle du rayon, sans étirer le plasma. Le halo final reste à la dernière position du tir et ne cause aucun dégât ; le vol plané, la mort ou le redémarrage l’annulent. Le GPU et le rendu logiciel utilisent un atlas RGBA qui conserve les filaments dorés sur le ciel bleu : leur couleur est composée avec sa transparence au lieu de saturer le fond en blanc. Le cœur reste lumineux et chaud. Les seize poses et leurs miroirs sont préchargés comme les autres sprites. Paramètres : `solar.py` et `plasma_fx.py`. [Reconstruction de l’atlas](../assets/SOLAR-PLASMA.md). [Comparaison avant/après sur le ciel](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-color-demo.mp4), régénérable avec `python tools/preview_plasma_color.py --native-check`. Dessins et prompts : [assets/HERO-SOLAR-PROMPTS.md](../assets/HERO-SOLAR-PROMPTS.md). [Aperçu au sol, en saut et en vol plané](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-ray-demo.mp4), régénérable avec `python tools/preview_solar.py` et les dépendances développeur optionnelles.

## Scarabées robotiques

Les six ennemis volants adoptent la **proposition 2** : titane argenté, mécanique sombre, visière et réacteur cyan. Leur vol possède 16 poses d’ailes et de pattes, un demi-tour en huit poses passant par une vue de face, ainsi qu’une légère inclinaison selon la montée ou la descente. Chaque ennemi utilise une phase d’ailes différente.

Un contact mortel déclenche une **électrocution du héros pendant 1,2 seconde** : éclair cyan relié au scarabée, corps crispé, deux révélations du squelette doré puis effondrement. En plein vol, le héros retombe avec les collisions du sol et des plateformes. La vibration couvre toute la séquence, la pause la suspend et les sauvegardes conservent sa phase. Les 16 poses dessinées deviennent **64 images par sens**, accompagnées d’un atlas d’éclairs orientés ; tout est préparé au chargement. Une seule vie est retirée et le scarabée reste vivant. La résurrection suit la mort, ou le Game Over si c’était la dernière vie ; le corps reste alors dans sa pose finale derrière le bilan. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-beetle-death-demo.mp4) · [Asset et prompt imagegen](../assets/HERO-BEETLE-DEATH-PROMPT.md). Reproduire avec `python tools/preview_beetle_death.py --native-check`.

En patrouille, leurs trajectoires restent sinusoïdales. Ils détectent le héros à 460 unités dans un cône avant d’environ 112°, uniquement hors demi-tour et si aucune plateforme ne masque la vue. Un héros derrière eux ne déclenche pas de poursuite. Dès la détection, ils accélèrent vers lui à une vitesse maximale de 300 unités/s et peuvent ensuite le suivre même s’il passe derrière eux. La poursuite n’a aucune limite de temps : ils abandonnent uniquement lorsque le héros s’éloigne à plus de 720 unités, puis regagnent progressivement leur patrouille. La protection de réapparition interrompt également une poursuite. Un délai de 1,5 seconde évite une reprise immédiate de la poursuite. Pendant la poursuite et le retour, ils glissent le long des obstacles au lieu de traverser la pierre. La protection de réapparition empêche la poursuite. Le contact demeure mortel. Le rayon solaire les neutralise immédiatement : la carapace se disloque en huit poses, avec éclat du réacteur, fragments métalliques et étincelles cyan. Une explosion en seize images ajoute des flammes orangées, puis un peu de fumée et des braises. La dislocation conserve sa durée de 0,34 seconde ; la fumée se dissipe sur une durée totale de 0,60 seconde. Les fragments, flammes et fumées sont purement visuels. Le vol, les demi-tours et la destruction suivent l’horloge de simulation et se figent en pause ; les positions sont interpolées pour le rendu.

Les miroirs, les inclinaisons et les poses sont préparés au chargement dans **un seul atlas GPU partagé**. Le jeu ne calcule aucune rotation et ne charge aucun sprite pendant le vol. Les collisions et la neutralisation par le rayon restent celles des ennemis existants. [Dessins et prompts](../assets/ROBOT-BEETLE-PROMPTS.md). [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/robot-beetle-demo.mp4), régénérable avec `python tools/preview_robot_beetle.py`. [Explosion à vitesse normale et au ralenti](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/beetle-explosion-demo.mp4), régénérable avec `python tools/preview_beetle_explosion.py`.

## Panneau vers le désert

À la fin du niveau 01, un [panneau de bois ancien](../assets/desert-direction-sign-v1.png) pointe vers la droite, en direction du désert, avec l’inscription **𓂧 𓈙 𓂋 𓏏 𓅟 𓈉**. Le décor transparent est préchargé sur le GPU et ne gêne pas le passage du héros. [Prompt et provenance](../assets/DESERT-DIRECTION-SIGN-PROMPT.md).

## Score de la partie

En fin de niveau, les symboles des vies restantes rejoignent le score un par un. Le compteur du bilan et le score du HUD augmentent progressivement de **100 points par vie**. L’animation dépend du temps réel et dure au maximum 3,5 secondes, même avec beaucoup de vies. Elle ne consomme aucune vie réelle ; continuer immédiatement conserve le bonus complet. [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/level-life-bonus-demo.mp4), régénérable avec `python tools/preview_level_bonus.py`.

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

Chaque collecte, destruction et bonus de fin est compté une seule fois. Le bonus utilise les vies restantes au franchissement de la sortie, y compris les vies supplémentaires. Les chiffres du HUD sont préchargés : un changement de score ne crée aucune nouvelle texture de texte pendant le jeu. Aperçus : [HUD](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/score-hud.png), [victoire](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/score-victory.png), [Game Over](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/score-game-over.png), régénérables avec `python tools/preview_score.py`.

## Gardien solaire — vautour fauve robotique

Une mort au contact du vautour utilise la même électrocution de **1,2 seconde** que le scarabée : arcs depuis le robot, chute du héros s’il est en l’air, vibration continue, puis résurrection ou Game Over. La séquence respecte la pause et les sauvegardes.

Trois vautours de la **proposition 3** survolent uniquement la seconde moitié du niveau, autour de x = 5 950, 7 520 et 9 000 : titane argenté, ornements égyptiens dorés, collerette mécanique blanche et réacteur cyan.

Ils repèrent le héros devant eux et en contrebas à **650 unités**, si les plateformes ne masquent pas la vue. Une préparation visible de **0,40 seconde** précède le piqué à **780 unités/s**. La visée suit le héros encore visible pendant les 0,28 premières secondes de préparation, puis se verrouille pour les 0,12 dernières secondes et tout le piqué : une esquive tardive reste possible. Le robot freine et remonte, puis rejoint progressivement sa patrouille. Il respecte les obstacles, les contourne lors du retour et attend au moins trois secondes avant une nouvelle acquisition. La protection de réapparition empêche ses attaques.

Le contact avec le corps est mortel, avec une détection continue même pendant le piqué rapide. Le rayon solaire le détruit immédiatement : dislocation métallique, flammes, fumée et débris inoffensifs. Les vautours détruits restent éliminés après une mort du héros ; un redémarrage du niveau ou une nouvelle partie rétablit les trois vautours.

**72 poses dessinées** : vol plané 24, préparation 8, piqué 8, remontée 8, demi-tour 8, destruction 16. Leurs miroirs et six angles de piqué sont préparés au chargement, soit 216 variantes dans un seul atlas GPU. Les positions et animations sont interpolées sur l’horloge de simulation, sans chargement, rotation ni miroir pendant le jeu ; la pause les fige.

[Dessins et prompts](../assets/SOLAR-GUARDIAN-PROMPTS.md) · [Aperçu animé](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/solar-guardian-demo.mp4), régénérable avec `python tools/preview_vulture.py` (`--native-check` pour le rendu GPU).

## Mort par chute dans un trou

Chaque trou possède un dégradé de profondeur : le bord laisse voir le décor éclairé, puis la lumière diminue progressivement jusqu’au noir au fond. Le noir est atteint à 95 unités sous le bord au niveau 01, 85 au niveau 02 et 75 au niveau 03. Les trous du temple sont remplis par une maçonnerie dédiée, issue de la texture de pierre du premier plan : blocs plus petits, joints décalés et parois latérales convergentes suggèrent un puits en retrait. Cette paroi opaque masque entièrement le décor de la salle, puis le dégradé assombrit ensemble les pierres et le héros. La rivière conserve son rendu aquatique. Les masques sont préchargés et suivent les mêmes coordonnées interpolées que le décor. Aperçus : `python tools/preview_pit_lighting.py`.

La chute dans un trou déclenche une séquence rapide de **0,75 seconde** : fondu de 0,10 s depuis la pose aérienne, puis bras qui s’agitent et cape soulevée pendant la disparition vers le bas. Les 64 images par sens et le retour de boucle sont interpolés et préchargés. Le déclenchement intervient dès que le héros passe irréversiblement sous le bord, avant qu’il quitte l’écran ; la caméra ne plonge pas avec lui. Les commandes sont neutralisées et la manette vibre pendant la séquence. Pause et sauvegardes conservent sa progression ; la résurrection ou le Game Over attend la fin du clip. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-pit-death-demo.mp4) · [Dessin et prompts](../assets/HERO-PIT-DEATH-PROMPTS.md). Régénérer : `python tools/preview_pit_death.py`.

## Mort par noyade


La mort dans la rivière du niveau 02 possède une séquence de **2,6 secondes** : chute avec élan amorti, immersion et éclaboussures, surgissement de mâchoires de crocodile, dévoration puis disparition sous l’eau. La chute et la noyade passent derrière les poteaux et le devant des passerelles. Aucun avertissement ne révèle la dangerosité de la rivière. Le héros est découpé au niveau de l’eau pendant l’immersion ; les derniers remous se dissipent avant la résurrection ou le Game Over. Les 64 images par sens et les effets d’eau sont préchargés. Vibrations, pause et sauvegardes conservent la progression ; les crocodiles du niveau ne sont pas modifiés par cet effet local. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-water-death-demo.mp4) · [Dessin et prompt](../assets/HERO-WATER-DEATH-PROMPT.md). Régénérer : `python tools/preview_water_death.py`.

## Mort par les braseros

Le feu des braseros déclenche une séquence de **1,6 seconde minimum** : retrait au contact, protection du visage, embrasement du costume et de la cape, chute sans planage, effondrement puis extinction. Le costume reste noirci et une fumée grise accompagne les dernières braises. L’animation attend l’atterrissage avant l’effondrement ; la résurrection ou le Game Over commence ensuite. La manette vibre de façon irrégulière pendant la brûlure puis plus légèrement pendant l’extinction. Les 64 poses par sens et les nappes de feu sont préchargées sur le GPU. L’embrasement forme une enveloppe continue sur la tête, les membres, le torse et la cape : le feu suit la silhouette dans chaque pose, ses turbulences sont interpolées et son extinction est continue. Pause et sauvegardes conservent la progression. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-fire-envelope-v2-death-demo.mp4) · [Asset et prompt imagegen](../assets/HERO-FIRE-DEATH-PROMPT.md). Régénérer : `python tools/preview_fire_death.py`.

## Mort par le tir des scorpions

Le contact avec le corps du scorpion provoque la même mort électrique que les scarabées et les vautours robots : décharges depuis la carapace, convulsions puis effondrement en **1,2 seconde**. La manette vibre pendant la séquence ; les commandes sont neutralisées, et la résurrection ou le Game Over attend la fin de l’animation. La pause et les sauvegardes conservent le scorpion responsable de la décharge. Ses projectiles gardent la mort par brûlure décrite ci-dessous.

Les projectiles des scorpions déclenchent une mort spécifique du héros : brûlure incandescente au contact, recul selon la trajectoire du tir, chute inerte puis effondrement avec une petite fumée. Les 64 images par sens et les effets sont préchargés sur le GPU. La durée minimale est de **1,4 seconde** ; une chute aérienne attend l’atterrissage et la fin de l’effondrement avant la résurrection ou le Game Over. La vibration est forte à l’impact, puis plus légère pendant la chute. Pause, reprise et sauvegardes sont prises en charge, y compris si le corps tombe dans un trou. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-laser-death-demo.mp4) · [Asset et prompt imagegen](../assets/HERO-LASER-DEATH-PROMPT.md). Régénérer : `python tools/preview_laser_death.py`.

## Mort par les lames des plateformes

La mort par les lames des plateformes dispose de sa propre animation de **1,2 seconde** : choc tranchant avec une courte trace de sang, cape soulevée, puis chute inerte et effondrement. Les 16 poses dessinées donnent 64 images préchargées par sens, sans transformation d’image pendant le jeu. Une seule vie est retirée ; la séquence précède la résurrection ou le Game Over. Pause, sauvegardes et vibration pendant toute la séquence sont prises en charge. [Vidéo](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-blade-death-demo.mp4) · [Asset et prompt imagegen](../assets/HERO-BLADE-DEATH-PROMPT.md). Régénérer : `python tools/preview_blade_death.py --native-check`.

## Crocodile du Nil

Pendant la résurrection après dévoration, le crocodile conserve sa dernière pose jusqu’au flash. L’ancienne attaque et son dernier intervalle de déplacement ne sont pas rejoués par l’interpolation. La caméra reste stable et la remise en patrouille a lieu sous le flash. Vérification GPU reproductible : `python tools/preview_crocodile_resurrection.py`.

Premier ennemi terrestre, dessiné d’après l’illustration fournie : longue queue recourbée, écailles cuirassées et silhouette basse. Il dispose de **16 poses de marche, 8 poses d’attaque/récupération, 8 poses de retournement et 24 poses de combustion**, dans les deux directions, préchargées sur le GPU.

Une mort au contact déclenche désormais une **séquence de dévoration de 1,75 seconde** : prise depuis la position réelle du héros, saisie par les mâchoires, soulèvement puis disparition de la cape. Les 16 poses dessinées sont déclinées en **64 images par sens**, préparées dans deux atlas GPU. Une seule vie est retirée au contact ; la réapparition, ou le Game Over pour la dernière vie, attend la fin du clip. La manette vibre pendant toute la séquence si cette option est activée ; la pause arrête la vibration et la reprise relance uniquement la durée restante. Les commandes restent neutralisées pendant l’animation, qui se fige en pause et peut être sauvegardée puis rechargée. Les anciennes sauvegardes restent compatibles. [Vidéo en jeu](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/hero-crocodile-death-demo.mp4) · [Asset et prompts imagegen](../assets/HERO-CROCODILE-DEATH-PROMPTS.md). Régénérer l’aperçu avec `python tools/preview_crocodile_death.py --native-check`.

Touché par le rayon solaire, le crocodile s’enflamme, s’affaisse et se réduit progressivement en cendres en **1,2 seconde**, sans explosion ni morceaux projetés. Il cesse immédiatement de se déplacer et de blesser le héros. Les flammes et la fumée se dissipent, puis un petit tas de cendres reste au sol jusqu’au redémarrage du niveau ou à une nouvelle partie, y compris après une mort du héros. La pause fige cette animation. [Dessin et prompt](../assets/CROCODILE-BURN-PROMPT.md). [Aperçu normal et au ralenti](https://github.com/Kraran/JumpingJack/releases/download/demos-v0.9.0/crocodile-burn-demo.mp4), régénérable avec `python tools/preview_crocodile_burn.py`.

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

`output/crocodile-demo.mp4` montre une approche mortelle suivie d’un passage réussi par saut et vol plané. Pour la régénérer : `python tools/preview_crocodile.py` (encodeur développeur optionnel `imageio-ffmpeg`). La vérification en plein écran se lance avec `python tools/preview_crocodile.py --native-check` ; les données sont enregistrées dans `output/crocodile-gpu-timing.json`. L’essai sur l’écran principal à 60 Hz a mesuré **59,98 FPS, un P95 de 17,00 ms et aucun intervalle supérieur à 25 ms sur 359 mesures**, avec toutes les textures du crocodile présentes en cache. Les deux scénarios de collision ont également réussi dans cette vérification GPU.
