# Monde 3 — Les Cimes du Roi

## Les cryptes du château

Pendant le combat contre Lohengrin, continuer à droite au sol derrière
l’estrade pour rejoindre le caveau. La sortie à gauche ramène Jack à droite
du chevalier. La garde, les PV et les invocations reprennent au même instant.

La galerie mesure 2 240 unités. Les trois chevaliers, trois éclats et trois
médaillons du coffre ne se renouvellent pas entre les visites. Le médaillon
central se prend en sautant. Les trois médaillons suivent la règle habituelle
de la vie supplémentaire. Chaque joueur conserve son propre inventaire.

Le panorama `assets/bavaria-swan-crypt.png` réunit sur un même plan les
gisants, les piliers et le dallage. Les sept groupes de bougies utilisent des
halos préparés au chargement. Au-dessus du coffre, les rayons bleutés du
vitrail oscillent sur huit secondes avec de fines poussières en suspension.

## Oiseaux lointains

Le niveau 09 reprend les oiseaux décoratifs du niveau 10, avec son propre duo au-dessus de la clairière du pont et un oiseau plus haut vers le balcon rocheux. Plan indépendant à 0,12, derrière les arbres ; battements d’ailes et vol plané suivent le temps du niveau, la pause et le Rewind. Les placements et le rendu du niveau 10 sont conservés.

## Forêt du niveau 09 — 10 décembre 2026

La direction « Les Sentiers du Roi » introduit un sous-bois de hêtres et de sapins, un vieux chêne, une clairière autour du pont et un balcon rocheux avec sapin et souche. Les grands groupes apparaissent une seule fois. Un terrain continu de calcaire, terre et mousse porte chaque plan ; une surface de feuilles et de terre rejoint doucement le bord jouable. Appuis à 0,24 et 0,48, panorama conservé à 0,08.

Le couloir du torrent est dégagé selon les coordonnées réelles du pont, sans faire glisser la découpe avec les arbres. Eau animée, pont et culées conservés ; parcours, fosses, tonnelets et collisions inchangés. [Ressources, raccords et contrôles](../assets/bavaria-forest-09/README.md).

## Tonnelets royaux cassables

Les niveaux 09 à 12 accueillent 33 tonnelets en chêne sculpté (8 / 8 / 9 / 8), avec cerclages bleu nuit et blason au cygne. Ils se brisent au rayon solaire en douelles, fragments de cerclage et sciure, avec un craquement de bois positionnel. Animation et textures préparées hors rendu ; état conservé entre les vies, les sauvegardes et séparément en hot seat. Les audits incluent tous les tonnelets intacts. [Ressources, placement et vérifications](../assets/BAVARIA-ROYAL-BARREL.md).

## Bezel Pierre et chêne — 30 novembre 2026

La proposition A est intégrée sans retouche dans `assets/bezels/bavaria-v1.png`. Elle figure dans Configuration → Cadre d'écran sous le nom « Pierre et chêne » et équipe automatiquement les niveaux 09 à 12. Le choix manuel reste possible sur tous les niveaux et se conserve dans les préférences. Les quatre textures de bezel sont préchargées ; les sept lignes du menu, Retour compris, restent visibles. Les 56 tests ciblés et les contrôles Direct3D 11 sur cinq résolutions passent, sans modification des pixels du jeu ni transfert de texture supplémentaire. Voir `assets/bezels/README.txt` et `output/bezel-bavaria-validation.json`.

## Campagne

| Niveau | Parcours | Dimensions |
| --- | --- | --- |
| 09 — Les Sentiers de Bavière | Forêt, clairières, rochers et pont sur le torrent ; Neuschwanstein visible au loin dès le départ. Franchissements et rapaces mécaniques. | 12 000 unités |
| 10 — La Route des Hautes Portes | Terrasses ascendantes, remparts et chevaliers ; entrée par la porterie à la fin. | 14 400 unités, sol de 620 à 440 |
| 11 — Les Salles du Roi | Fresques, arcades et galeries de bois ; tirs accroupis, descentes et détours hauts facultatifs. | 14 400 unités |
| 12 — La Tour des Cimes | Ascension intérieure, fenêtres sur les Alpes, pierre puis bois dans les hauteurs. Deux larges paliers de checkpoint. | Largeur 1 280, hauteur 14 400, 96 étapes |

Le toit du niveau 12 ouvre maintenant le combat contre **Lohengrin — le Cygne déchu**. Le bilan est attribué après sa défaite, puis mène à l’Atlas vers New York, niveau 13. Le boss garde les parades haute/basse, mais n’utilise aucun projectile : il invoque les chevaliers bavarois et les vautours robots. Voir `assets/LOHENGRIN-BOSS.md`. Les vingt niveaux et le retour cyclique au 01 restent en place.

Le bilan du 08 mène à la transition de l'Atlas Athènes → Neuschwanstein. Le joueur actif, ses vies, son énergie exacte, son score et ses médaillons sont conservés ; le bilan est comptabilisé une seule fois. Les transitions 09 → 10 → 11 → 12 sont directes. L'introduction de Gizeh et le trajet 04 → 05 restent en place.

## Jouer et prévisualiser

```powershell
python -m jumpingjack --windowed --play --level 9
python -m jumpingjack --windowed --play --level 12
```

Les codes de menu LV09, LV10, LV11 et LV12 fonctionnent, y compris les numéros à deux chiffres.

```powershell
python tools/preview_bavaria_world.py --native-check --video
```

La prévisualisation emploie des réglages, sauvegardes et scores temporaires. Échap ou la fermeture de la fenêtre l'interrompt. Elle exporte `output/bavaria-world-demo.mp4`, dix captures et `output/bavaria-world-render-validation.json`. Les scènes utilisent la physique réelle et une protection contre les ennemis ; elles ne prouvent pas une traversée complète avec combats.

## Organisation

- `campaign.py` rassemble les bornes des niveaux jouables, les configurations, les tours et les niveaux en terrasses. Les bornes des sauvegardes, du hot seat, des High Scores, des codes et de la ligne de commande s'y réfèrent.
- `bavaria_levels.py` décrit les parcours 09–11 ; `bavaria_tower.py` définit les volées et galeries de l’ascension. Seule la distribution des éclats emploie un germe déterministe ; le tracé est dessiné explicitement.
- `bavaria_art.py` prépare les panoramas, variantes, matières et plateformes. Les panoramas extérieurs couvrent la course entière de la caméra sans boucler ni découvrir le bord droit. Le château est un repère unique.
- `bavaria_catalog.py` traduit le titre du monde, les quatre niveaux et leurs bilans dans les vingt langues prises en charge.
- `assets/BAVARIA-WORLD-PROMPTS.md` conserve les prompts des ressources générées avec l'outil intégré image_gen. Les PNG originaux sont conservés dans `assets`.

## Décor et rendu

Le bas du niveau 09 utilise désormais un sentier de gravier clair sur une coupe de calcaire gris-brun plus lisible. La même matière raccorde le sol, les bords de fosses et les culées du pont. Les bandes de terrain des plans proches sont abaissées et fondues pour ne plus ressembler à un second sol. Voir `assets/BAVARIA-ALPINE-GROUND.md` pour la ressource, son prompt et le contrôle GPU des raccords.

L'eau sous les arches du pont 09 est animée : reflets déformés, petites crêtes et écume en mouvement, avec un masque qui conserve les pierres, les rives et les culées fixes. Un atlas de 64 images est préparé au chargement ; le mélange des images successives adoucit le mouvement. Le temps interpolé du niveau commande l'animation, qui se fige en pause et retrouve sa phase au chargement d'une sauvegarde. Le courant reste ancré au pont à la vitesse du sol. `python tools/preview_bridge_water.py --video` produit un aperçu rapproché et un rapport GPU dans `output/bavaria-bridge-water-*`.

Les plateformes suspendues utilisent la combinaison en chêne sculpté validée : **A — charpente alpine** au 09–10, **B — chêne royal au cygne** au 11, **C — feuilles et glands** au 12. Les cinq largeurs conservent leur épaisseur de 32 unités et leurs collisions. [Ressources, prompts et prévisualisation](../assets/BAVARIA-OAK-PLATFORMS.md).

Chaque famille de chêne comporte cinq longueurs dessinées séparément et préparées dans un atlas GPU. Les nouveaux agencements utilisent ces ressources existantes, avec une épaisseur de collision de 32 unités. Voir `assets/BAVARIA-OAK-PLATFORMS.md` pour les ressources et prompts.

Calcaire ivoire, ardoise bleutée, sapins et hêtres, roche et mousse ; à l'intérieur, fresques, bleu royal, or discret et bois sculpté. Trois variantes déterministes par plan évitent une succession identique d'arbres, de remparts et de galeries. Chaque grand accessoire emporte sa fondation ou son socle dans le même plan, avec le même déplacement et le même arrondi.

Les trois plans conservent les rapports 0,08 / 0,24 / 0,48. Les sols et plateformes jouables suivent la caméra à 1,00. Le seuil final du niveau 10 appartient à ce plan jouable ; il suit exactement sa terrasse. Les fenêtres de la tour et leur vue extérieure appartiennent à la même texture de mur, afin d'éviter des ouvertures qui glissent l'une derrière l'autre. Des piliers latéraux séparés donnent la profondeur sans miniature architecturale.

Les ressources sont préparées et mises à l’échelle avant le jeu. Le cache GPU partagé par la campagne actuelle peut conserver 6 144 textures. Les nouveaux agencements utilisent les atlas existants et leur contrôle Direct3D 11 ne crée aucun nouveau transfert pendant les scènes vérifiées. Ce résultat ne garantit pas une cadence parfaite sur tout matériel.

Les chevaliers ont 60 poses et leurs miroirs dans un atlas résident : marche 16, course 16, rotation 8, attaque 8, effondrement 12. Les comportements, hitboxes, avertissements et durées de l'hoplite restent utilisés. Les rapaces, automates rampants, sentinelles de tir et Gyrosphères reprennent les animations et signaux existants. Les Gyrosphères gardent 120 unités/s et 200 points.

## Conservation des parties

Au niveau 10, le seuil situé après le dernier garde déclenche une entrée de 2,77 secondes : le héros rejoint le centre de la porte, se tourne puis avance dans l'ombre avant le bilan. Le portail et la destination partagent la même coordonnée. Les poses sont préchargées dans un atlas GPU ; la pause fige la séquence et les sauvegardes peuvent la reprendre. Le champ de sauvegarde historique `temple_exit` est conservé, avec un contrôleur distinct pour le château. Aperçu isolé : `python tools/preview_castle_exit.py`.

Le format de sauvegarde reste en version 1. Les références de plateformes, ennemis éliminés, éclats pris, médaillons et checkpoints passent par la validation habituelle. Les nouvelles parties utilisent directement les géométries réagencées des niveaux 08–12. Aucune copie des anciens parcours ni couche de compatibilité n’est ajoutée, conformément au choix de l’utilisateur pendant cette phase de test. La tour 12 conserve sa propre version de tracé, distincte de la tour 04.

Tant qu'il reste des vies, le héros réapparaît au checkpoint courant ou au départ du niveau où il est mort. Une mort ne renvoie pas au niveau 01. Le Game Over clôt la partie ; une nouvelle partie repart avec l'introduction de Gizeh. En hot seat, les deux parcours restent indépendants, et une vie perdue passe la main selon les règles existantes.

Clavier, manettes, vibrations, animations de mort, audio stéréo positionnel, réglages audio, F12 et captures continuent d'utiliser les systèmes existants. Les choix manuels de bezel sont conservés ; le mode automatique emploie le cadre Éclipse solaire pour les niveaux bavarois. L'attract mode reste limité aux menus de démarrage et conserve son répertoire de démonstrations existant.

## Réagencement des niveaux 08–12

| Niveau | Construction du parcours | Progression |
| --- | --- | --- |
| 08 — Acropole | Portiques, longs stylobates, terrasses superposées et balcons hauts | Aboutissement du monde grec ; les gardiens passent sous les plateformes, les Gyrosphères démarrent dans des espaces dégagés |
| 09 — Sentiers | Larges traverses de chêne, marches rocheuses et passages au-dessus du torrent | Introduction bavaroise lisible ; coupures de 220 à 300 unités et une seule plateforme à lames |
| 10 — Hautes Portes | Balcons en escalier, coursives doubles et passages entre terrasses montantes | Davantage de combats et changements de hauteur ; approche finale de la porte dégagée |
| 11 — Salles du Roi | Tribunes, galeries superposées, traversée de fosse sur deux sections et détour facultatif vers la gauche | Coupures de 300 à 360 unités, quatre plateformes à lames et trajectoires contraintes par le plafond |
| 12 — Tour | Volées d’escaliers dessinées séparément, quatre galeries horizontales de 600 unités et charpente supérieure | Hauteur moyenne des sauts croissante entre les tiers de l’ascension ; deux checkpoints et 96 étapes vérifiées |

Les profils de combat et les effectifs sont conservés : 9 / 16 / 17 / 18 ennemis du 09 au 12. Les ressources sont de 69 / 84 / 94 / 108 éclats, soit des plafonds théoriques de 25 / 30 / 33 / 38 rayons. Le niveau 08 conserve 84 éclats et 19 ennemis. Le pont 09 garde ses coordonnées et son eau animée ; l’entrée centrée et le blocage du bord droit au 10 restent en place. Les largeurs de plateformes appartiennent aux cinq tailles déjà préchargées.

Le contrôle des passerelles facultatives est partagé avec New York dans `tools/audit_balance.py` : il recherche les sauts et descentes à droite et à gauche depuis les sols dont les franchissements sont vérifiés. Il exclut les plafonds et parois des supports de départ.

## Vérifications et limites

```powershell
python -m unittest discover -s tests -v
python tools/verify_bavaria.py
python tools/audit_balance.py output/bavaria-campaign-balance-validation.json
```

L’audit étendu valide 27 franchissements horizontaux des niveaux 08–11 sans énergie, 122 passerelles accessibles, cinq médaillons, les départs/checkpoints sur support et les 96 étapes du 12 sans planage ni téléportation. Les simulations d’ascension ne touchent aucune des lames latérales. L’audit complet retrouve 87 franchissements et les seize médaillons sur la campagne actuelle. Les tests couvrent aussi la première seconde après chaque reprise avec ennemis actifs, les sauvegardes actuelles, le Game Over, la transition 08 → 09, les scores et le hot seat.

La régression complète passe 805 tests sans échec ni erreur. Les modules ont été répartis entre trois processus isolés ; synthèse : `output/bavaria-routes-regression-validation.json`, journal : `output/bavaria-routes-regression-full-tests.log`. Les deux nouveaux tests contrôlent l’accès à toutes les passerelles et la hausse de la hauteur moyenne des sauts entre les trois tiers de la tour.

`python tools/preview_bavaria_world.py --native-check --video` couvre les cinq niveaux réagencés : 2 340 images contrôlées sous Direct3D 11, sans mort ni nouveau transfert de texture, avec 4 156 textures résidentes. La vidéo `output/bavaria-world-demo.mp4` dure 39 secondes en 1 920×1 080 à 60 images/s. Ces scènes utilisent une protection contre les ennemis ; elles ne prouvent pas une traversée de combat.

Les tests antérieurs de démarrage direct ont été adaptés à l'introduction Atlas déjà présente dans le dépôt. Les tests de fin de campagne ont été étendus du 08 au 12, sans changer les règles de calcul des points.

`python tools/verify_bavaria.py --combat` ajoute un essai borné sur les cinq niveaux réagencés. Le pilote termine le 09 sans mort, avec trois vies et énergie finie. Il épuise ses vies aux 08, 10 et 11 ; l’essai du 12 s’arrête à la première mort, à l’étape 41. Sa stratégie existante n’a pas été adaptée aux nouvelles galeries. Ces résultats ne prouvent pas l’impossibilité d’une traversée humaine et ne remplacent pas un essai manette en main. Les rapports sont dans `output/bavaria-gameplay-validation.json` ; la commande `--combat` renvoie un code d’échec. La géométrie complète, les reprises et le rendu sont vérifiés séparément ; les cibles de combat restent celles du monde 3, avec une marge pour les mondes 4 et 5.

Les modifications locales antérieures ont été conservées. Une archive des sources et tests avant ce travail figure dans `output/backups/before-world3-20261128-015020.zip`. Aucune publication GitHub n'a été effectuée.

## Bords latéraux du 12

Le sommet est désormais un toit de château à créneaux, ouvert sur les Alpes,
sans porte. La dernière plateforme s'étend de x=64 à x=880 avec un accès par
le côté droit ; y poser le héros déclenche directement la victoire. Le décor
encadré du sommet est retiré. Documentation : `assets/BAVARIA-TOWER-ROOF.md`.

Les fenêtres de la tour possèdent désormais une vue extérieure indépendante :
Alpes à vitesse 0,025, mur à 0,08 et montants latéraux à 1. Le toit à ciel ouvert
du sommet partage le même panorama. Les encadrements restent fixes dans leur
plan et les textures sont préparées au chargement. Voir
`assets/BAVARIA-TOWER-WINDOWS.md`.

Les murs latéraux utilisent trois variantes de montants en calcaire assorties
au fond, avec raccords verticaux fondus et ombre intérieure douce. Les anciens
morceaux de décors de hall coupés sur les côtés sont retirés. Les textures des
montants suivent désormais la hauteur du monde à vitesse 1 ; le fond conserve
sa parallaxe à 0,08. Documentation et prompt : `assets/BAVARIA-TOWER-EDGES.md`.

## Plans inférieurs du 11 — pierre sculptée

Le 11 suit la direction approuvée **La Grande Galerie royale** : calcaire et dallage harmonisés, fresques du chevalier, du roi et du cygne, orgue et balcons intégrés aux murs. Les grands modules détachés ne masquent plus les salles. Les fenêtres révèlent un panorama alpin indépendant à 0,025 ; leurs meneaux et le mur restent à 0,08. Les plans 0,24 et 0,48 portent seulement le grain discret du dallage aux bords fondus. Géométrie et parcours conservés. Ressources, prompts et contrôles : `assets/bavaria-halls-11/README.md`.

La première direction A utilisait de grandes pierres claires et rosaces espacées au
premier plan, panneaux de soubassement sobres et supports continus sous les
trois variantes d'arcades. Les plans conservent leurs vitesses de parallaxe,
avec un contraste atténué dans le lointain. Les fosses et toute la géométrie
jouable restent identiques. Ressources et prompts : `assets/ROYAL-HALL-STONE.md`.

## Plans inférieurs du 10 — roche et végétation

La progression actuelle enchaîne quatre séquences uniques : soutènements, jardins en terrasse, écurie et atelier, puis courtine attachée à la grande porterie. Le château lointain est un repère unique à 0,08. Terrains continus aux plans 0,24 et 0,48, transition douce des feuilles et de la terre vers les pavés ; constructions et fondations solidaires de leur propre plan. Courtine et entrée partagent les deux axes de caméra à vitesse 1. Le sol jouable, les fosses, les plateformes et l'animation d'entrée sont conservés. Ressources et prompts : `assets/bavaria-approach-10/README.md`.

La première amélioration de la route des Hautes Portes (niveau 10) utilisait la direction A,
roche et végétation : sol calcaire à rebord clair, talus irréguliers et
fondations rocheuses sous les arbres et les tours, liés à leurs plans de
parallaxe respectifs. Les ressources, prompts et contrôles sont décrits dans
`assets/CASTLE-APPROACH.md`. Les 32 tests ciblés passent et six vues GPU
contrôlées (360 images) ne produisent aucun nouveau transfert de texture.

## Pont du 09 — pierre et chêne sculpté

La direction C est intégrée : arches de pierre patinée, bandeau de chêne à
feuilles et losanges, trois variantes jointes sur leurs piles, et rivière
turquoise continue avec reflets dorés et remous localisés. Le masque de l'eau
est extrait de la structure pour garder les piles et les culées fixes. Le
passage reste à la hauteur et aux coordonnées précédentes. La ressource et
les prompts sont documentés dans `assets/BAVARIA-STONE-OAK-BRIDGE.md`.
Les 25 tests ciblés couvrent le pont, la Bavière et les bords de fosses.
