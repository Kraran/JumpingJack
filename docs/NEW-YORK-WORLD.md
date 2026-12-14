# Monde 4 — Les Hauts de Manhattan

## Les égouts de l’East River

Chuter vivant dans la dernière fosse du 13 mène au puits des quais. Le sommet
du puits reprend le décor exact du quai et le premier appui se trouve à plus
de 600 unités sous l’ouverture. Le premier puits se quitte en bas à droite.
Le collecteur et la station des pompes se
traversent vers la droite. Le puits du monte-charge mène au départ du 14.

Les deux puits mesurent 7 200 unités. Chaque étape se reprend à son départ et
dispose d’un bilan sauvegardable. Les quatre étapes contiennent 21 crocodiles,
huit gyrosphères, quatre scorpions robots et 67 éclats. Chaque puits abrite un
crocodile au sol et deux scorpions robots sur les passerelles.
Dans chacun des deux niveaux horizontaux, trois crocodiles patrouillent en hauteur.
Des lames sous certaines plateformes restent évitables sur la route principale.
Trois guerriers squelettes défendent le coffre
de la station des pompes et ses trois médaillons. SP08 et SP09 disposent
respectivement de 25 et 30 éclats.
Les codes secrets SP07 à SP10 lancent les étapes 1 à 4 avec la protection
habituelle des codes SP contre les ennemis. Les lames restent dangereuses.

## Grand Hall du niveau 15

La direction approuvée **Le Grand Hall de Manhattan** remplace les grands motifs dorés répétés par le vestibule solaire, les ascenseurs en bronze, la galerie à horloge, les baies et l'accès de service. Colonnes sur un pavement commun, corniche continue, soubassements bas et pierre commune aux faces du sol et des fosses. Architecture et meneaux restent à 0,08 ; Manhattan conserve son défilement indépendant à 0,025 derrière les vitres transparentes. Parcours, plateformes, collisions, ennemis et progression conservés. Ressources et contrôles : `assets/new-york-hall-15/README.md`.

## Variations des quais du 13

Le sol suit la direction approuvée **Le Quai de granit** : esplanade pavée commune, semelles et seuils bas sous les structures, transitions douces entre les plans et margelle jouable unique. Le parement frontal et les bords de fosses partagent la même matière, préparée au chargement. Les fosses, collisions et coordonnées jouables restent inchangées ; l'eau reste visible au pied du pont. Ressources et captures : `assets/new-york-quays-13/README.md`.

Le même entrepôt ne boucle plus : entrepôt d'origine, halle à toiture en sheds, grue de manutention puis hangar métallique forment des zones reconnaissables. Cargaison et réservoir apparaissent chacun une seule fois. La rivière et le pont restent visibles entre les bâtiments ; fondations, palettes et structures partagent les mêmes matériaux portuaires. Vitesses de parallaxe 0,08 / 0,24 / 0,48, animations de l'eau et du drapeau, sol jouable et géométrie conservés. Ressources et contrôles : `assets/new-york-quays-13/README.md`.

## Bornes de presse cassables

Huit bornes de presse Art déco équipent chacun des niveaux 13 à 16, soit 32 obstacles. Leur boîtier bleu pétrole et laiton se disloque au rayon solaire, en projetant des éclats de verre et des feuilles de journaux. Atlas précompilé, bruitage positionnel et état indépendant par joueur dans les sauvegardes. Les audits de parcours incluent les bornes intactes. [Ressources, fonctionnement et vérifications](../assets/NEW-YORK-PRESS-BOX.md).

## Bezel Empire Art déco — 30 novembre 2026

La proposition A est intégrée sans retouche dans `assets/bezels/new-york-v1.png`. Elle est disponible dans Configuration → Cadre d'écran sous le nom « Empire Art déco » et équipe automatiquement les niveaux 13 à 16. Le choix manuel est conservé dans les préférences et reste utilisable sur tous les niveaux. Les cinq textures de bezel sont préchargées ; les huit lignes du menu, Retour compris, restent visibles. Les 56 tests ciblés réussissent. Le contrôle Direct3D 11 couvre cinq résolutions et six modes : pixels du jeu inchangés, aucun transfert supplémentaire de texture et coordonnées souris correctes. Rapports : `output/bezel-new-york-tests.log` et `output/bezel-new-york-validation.json`. Captures : `output/bezel-new-york-3840.png` et `output/bezel-new-york-selection-menu.png`. Les propositions et leurs prompts sont conservés dans `output/concepts/bezel-new-york-v1/`.

Depuis l'intégration d'Hollywood, le bilan du 16 mène à l'Atlas New York → Hollywood puis au 17. La fin de campagne est maintenant au 20 ; les mentions de fin provisoire ci-dessous décrivent l'état historique de cette réalisation. Voir `HOLLYWOOD-WORLD.md` pour les nouveaux niveaux et leurs vérifications.

Le sommet du 16 ouvre désormais le combat contre **M-16 — le Colosse de fer**.
Le bonus et le trajet Atlas vers Hollywood ne sont attribués qu’après sa défaite.
Son arène fixe reprend les trois plateformes de gauche et le sol continu devant
l’estrade : défense haute/basse, double laser oculaire rouge et synthèse de
gyrosphères, avec électrocution au contact. Accès direct : **BOS4** au menu.
Ressources, réglages et vérifications : `assets/M16-BOSS.md`.

## Statut

Direction artistique validée par l’utilisateur le 29 novembre 2026, puis intégrée au jeu. Les niveaux 13–16 sont jouables, le bilan du 12 déclenche l’Atlas vers New York et le 16 est la nouvelle fin provisoire. Hollywood reste prévu pour 17–20. Les ressources et modifications locales antérieures ont été conservées ; aucune publication GitHub.

La planche `output/concepts/new-york/planche-niveaux-13-16-v1.png` est une illustration de direction artistique, pas une capture du moteur ni une géométrie validée. Les proportions et supports seront contrôlés dans le jeu lors de l'intégration.

La planche complémentaire `output/concepts/new-york/plateformes-new-york-v1.png` présente les trois familles A/B/C et cinq longueurs visuelles par famille. Elle est opaque et comporte des titres : ce n'est pas un atlas consommable directement par le moteur. Produire des ressources transparentes séparées après validation. Les consoles seront contenues dans l'épaisseur visible choisie pour ne pas brouiller la lecture des collisions. Les prompts exacts des deux images, générées avec image_gen intégré, sont conservés dans `output/concepts/new-york/PROMPTS.md`. Ces fichiers sous output sont conservés localement et restent couverts par les règles d'exclusion existantes de Git.

## Identité et continuité

Un New York de brique, de pierre et d'acier, traité avec le réalisme illustré actuel. Bleu ardoise et acier patiné, brique rousse, calcaire ivoire et bronze vieilli. Matin sur l'eau, après-midi dans les rues, éclairage ambré du hall puis heure bleue au sommet. Les éclats solaires et le héros restent immédiatement reconnaissables.

Le parcours est une traversée urbaine condensée, pas une reconstitution métrique : quais de l'East River, rues sous un métro aérien, entrée d'une tour Art déco fictive de Manhattan, ascension du même bâtiment. Le métro aérien évoque le patrimoine urbain new-yorkais ; il ne prétend pas reproduire une ligne actuelle de Manhattan.

Une tour à retraits successifs, nervures de bronze et couronne pointue est visible au loin au 14. Sa façade et son portail deviennent accessibles au 15. Les motifs du hall réapparaissent au pied du 16. La statue de la Liberté reste un éventuel détail lointain et le repère de l'Atlas, sans multiplier les monuments dans chaque écran.

## Les quatre parcours proposés

| Niveau | Traversée et rythme | Dangers et rencontres | Arrivée |
| --- | --- | --- | --- |
| 13 — Les Quais de l'East River | Quais ouverts, entrepôts, travées près du pont de Brooklyn, plateformes de manutention. Alternance de courses lisibles et de passages surélevés. Environ 12 800 unités. | Fosses entre sections de quai ; automates rampants et pigeons mécaniques plongeurs. Première sentinelle de tir après une zone de repos, sans tir imposé pendant un franchissement aveugle. | Rue au pied des premiers immeubles. |
| 14 — Sous les Rails de Manhattan | Briques, escaliers de secours, piliers du métro aérien, section de maintenance et toits bas. Rue horizontale, détours hauts facultatifs ; le métro reste un décor. Environ 14 400 unités. | Excavations, dessous de plateformes à lames clairement signalés ; gardes poursuivants, tirs sur secteurs plats et quelques attaques aériennes isolées. | Entrée animée dans la porte Art déco de l’immeuble, avant le bilan. |
| 15 — Les Portes du Ciel | Départ directement dans le vestibule, puis grand hall, mezzanines et galeries de service. Parcours entièrement intérieur d’environ 14 400 unités. | Alternance de poursuites et de lignes de tir, plafonds lisibles, fosses techniques ; Gyrosphères dans les volumes ouverts. | Palier de maintenance à l'intérieur, sous le même atrium qui ouvre le 16. |
| 16 — La Couronne de Manhattan | Ascension verticale intérieure de largeur logique 1 280. Soubassement technique, étages à fenêtres, charpente de couronnement puis plateforme sommitale. Hauteur de travail 14 400 unités. | Ledges alternés, branches facultatives à récompense, tirs depuis alcôves et Gyrosphères espacées. Paliers sûrs vers un tiers et deux tiers ; dernière séquence plus exposée sans nouveau système de vent. | Toit et couronne de la tour, ville en contrebas ; fin provisoire du monde 4. |

Les longueurs intégrées sont 12 800 unités au 13, 14 400 aux 14–15, puis une ascension de largeur 1 280 et hauteur 14 400 au 16. Une seule nouvelle situation à la fois au début du 13 ; combinaisons plus riches au 14–15 ; synthèse verticale au 16. Deux checkpoints par niveau, sur supports larges et hors des lignes d'attaque immédiates. Un médaillon facultatif par niveau, accessible avec la physique actuelle.

La porte de l’immeuble termine le 14 : le héros rejoint son centre, se tourne et avance dans le passage avant le bilan. Le 15 commence directement dans le hall, sans section de rue ni raccord de façade en milieu de niveau. La jonction 15→16 reprend la même palette, le même palier et les mêmes montants.

## Plateformes et ennemis

Trois familles de plateformes, toutes avec dessus horizontal net et épaisseur de collision actuelle de 32 unités :

- Acier de quai : poutre rivetée bleu ardoise, bord supérieur clair, attaches et renforts en dessous ; niveaux 13–14.
- Pierre et bronze Art déco : dalle de calcaire, bande géométrique en bronze et petites consoles ; niveau 15 et paliers du 16.
- Acier de maintenance : poutre sombre, boulons et consoles angulaires ; majorité de l'ascension 16.

Préparer les cinq longueurs natives 120/180/240/300/360, sans étirer un motif unique. La surface visible remplit exactement la collision ; les grandes consoles décoratives ne suggèrent pas une zone d'appui supplémentaire. Les lames existantes restent sous les dalles dangereuses, avec contraste suffisant sur le fond.

| Habillage proposé | Comportement existant | Signal à conserver |
| --- | --- | --- |
| Automate d'entretien bas, acier et cuivre | Scarabée | Orientation, poursuite, destruction et hitbox |
| Pigeon mécanique, ailes d'acier et petits accents bronze | Vautour | Préparation lisible et cri avant le piqué |
| Sentinelle de maintenance sur châssis bas | Scorpion | Charge lumineuse, tir et recharge |
| Gardien industriel à bouclier et lame mécanique | Hoplite | Alerte, course, rotation, attaque et effondrement |
| Drone d'inspection sphérique | Gyrosphère | Poursuite limitée à l'écran du héros, vitesse conservée |

Les poses, durées et hitboxes doivent être conservées pour chaque remplacement. Le bouclier et la lame restent visibles : aucune conversion de l'attaque de mêlée en tir. Pas de trains mortels, d'ascenseurs jouables, de plateformes mobiles ou de vent physique dans cette proposition.

## Équilibrage proposé

Les profils intégrés interpolent entre le niveau 12 et la cible 16 déjà réservée dans `balance.py`. Ils sont appliqués à la création, au chargement et à la reprise, sans être sérialisés. Les chiffres ne remplacent pas un essai humain des combats.

| Niveau | Poursuite scarabée | Alerte aérienne | Charge / recharge sentinelle | Course / alerte gardien |
| --- | ---: | ---: | ---: | ---: |
| 12 actuel | 325 | 0,36 s | 0,70 / 1,30 s | 490 / 0,26 s |
| 13 | 329 | 0,35 s | 0,68 / 1,25 s | 498 / 0,25 s |
| 14 | 333 | 0,34 s | 0,66 / 1,20 s | 505 / 0,24 s |
| 15 | 336 | 0,33 s | 0,64 / 1,15 s | 512 / 0,23 s |
| 16 | 340 | 0,32 s | 0,62 / 1,10 s | 520 / 0,22 s |
| 20 réservé | 355 | 0,28 s | 0,55 / 0,95 s | 550 / 0,18 s |

La vitesse seule ne définit pas la difficulté : espacer les engagements autour des fosses et des reprises, réserver les combinaisons denses aux sections préparées. Ne pas augmenter simultanément cadence, effectifs et longueur des sauts. Garder les franchissements obligatoires possibles sans énergie ni planage ; placer les éclats avant les choix tactiques sans rendre une collecte parfaite obligatoire. Quantités finales d'ennemis et d'éclats à déterminer après audit, plutôt que copier les effectifs bavarois.

## Découpage graphique et rendu

- Horizon / silhouette : rapport de scrolling proposé 0,08, contraste et détails atténués ; panorama assez large pour toute la course de caméra. Un seul pont principal et une seule tour destination.
- Plan urbain intermédiaire : 0,24, au moins quatre variantes de façades et de travées. Chaque bâtiment emporte sa fondation et sa bande de sol dans ce même plan.
- Proximité : 0,48, au moins trois variantes de piliers, escaliers et accessoires. Placer les grandes colonnes derrière la route, sans cacher les attaques.
- Sol jouable, rebords de fosse, porte et plateformes : 1,00. La bande basse visible reste attachée au terrain jouable ; pas de bande flottante qui suit le fond lent.
- Vertical 16 : structure porteuse dans le repère de l'ascension. Vues de ville masquées par les fenêtres, textures préparées ; aucun glissement de la ville sur les encadrements. Trois zones de mur au minimum et variantes de travées ; raccords haut/bas dans des bandes structurelles continues. Les poteaux de la charpente prolongent les fondations du bâtiment hors champ.

Les bordures gauche/droite, fondations et lèvres des fosses sont préparées avant le jeu. Les matières répétables se raccordent sur des bandes sans motifs coupés ; les monuments uniques ne sont pas bouclés. Les variantes de la tour sont recouvertes sur une bande de 160 pixels, avant le chargement GPU.

Images originales conservées, variantes et tailles préparées au chargement, atlas GPU exposés par le module d’art et préchargés avant l’entrée en jeu. Pas de chargement ou transformation des nouvelles ressources dans les méthodes de dessin. Les mesures ont montré que la limite de 4 096 textures provoquait des rechargements : le contrôle initial atteignait 4 267 transferts et rechargeait des textures en revenant aux mondes précédents. La capacité passe à 6 144 ; le cache de textes passe de 2 560 à 4 096 entrées pour conserver les compteurs préparés des seize niveaux.

## Points relevés avant intégration

Cette section conserve l’audit de départ. Les raccordements qu’elle décrit sont maintenant réalisés dans les modules indiqués ci-dessous.

Aucun `AGENTS.md` trouvé dans les chemins D:\\, racine du dépôt, assets, output et tools examinés. L'état Git contient de nombreux fichiers modifiés et non suivis, à conserver intégralement.

- `campaign.py` fixe `LAST_LEVEL=12`, rassemble `CONFIGS`, `TOWERS` (04 et 12), et `TERRACED` (08 et 10). Ajouter les nouvelles configurations, la tour 16 et passer la borne à 16 lors de l'intégration.
- `main.py:level` distribue explicitement les constructeurs par monde. `background` et `platform` envoient actuellement tout niveau >=9 vers BavariaArt : il faut les borner ou distribuer par configuration avant d'activer le 13.
- `main.py:draw_tower` sélectionne explicitement l'art bavarois pour le seul 12, sinon l'art égyptien. La tour 16 doit disposer de sa propre distribution de fond, structures et plateformes.
- `main.py:continue_or_restart` sait déjà déclencher l'Atlas après chaque quatrième niveau, à condition de ne pas être au dernier niveau jouable. En passant la borne à 16, 12→13 utilisera le trajet source 2 / cible 3 ; tester la conservation des statistiques et leur comptabilisation unique.
- `world_journey.py` contient New York (40,7128 ; −74,006), et les trajets voisins sont déjà calculables. `assets/world-map/README.md` décrit l'illustration New York dans l'atlas. Aucun nouveau repère géographique n'est nécessaire.
- `savegame.py`, `hotseat.py`, `high_scores.py` et `menu.py` importent la borne commune, mais leurs validations et tests doivent couvrir les niveaux ajoutés, les nouveaux objets et la version indépendante du tracé 16. Conserver les identifiants et géométries 01–12.
- Compléter labels HUD, préchargement des textes, catalogue de traductions et bilans. Garder LV13–LV16 dans le mécanisme existant des codes, avec état sauvegardé par joueur et exclusion des High Scores.
- Les tests bavarois comprennent des attentes de fin au 12 et de rejet du niveau 13. Les adapter à la nouvelle fin sans retirer la couverture de sauvegarde des anciens niveaux.

## Critères de réalisation

1. Produire les panoramas, matériaux, plateformes, accessoires et animations de remplacement depuis les planches validées ; conserver leurs prompts et originaux.
2. Construire des géométries indépendantes et déterministes : routes 13–15, ascension 16 avec version de tracé propre. Vérifier le seuil de fin du 14, les supports de départ et de reprise, les médaillons et chaque étape verticale avec `Hero.update`.
3. Étendre `tools/audit_balance.py` et les outils de vérification aux quatre niveaux. Distinguer validation géométrique et traversées de combat ; ne pas présenter les captures protégées comme des parcours terminés.
4. Intégrer l'Atlas 12→13, les bilans 13→14→15→16 et la nouvelle fin provisoire, en laissant Hollywood prévu mais non jouable.
5. Tester anciennes sauvegardes, reprises au niveau de la mort, Game Over définitif, hot seat indépendant, INVI vulnérable aux chutes, codes au HUD et exclusion des scores. Vérifier clavier, manette, vibration, audio positionnel, bezel, F12 et attract limité aux menus de démarrage.
6. Captures et vidéo avec paramètres/scores/sauvegardes isolés, mesures GPU sans nouveaux transferts pendant les scènes contrôlées, contrôle des raccords horizontaux et verticaux, puis suite de régression appropriée.

Les ajustements récents des mondes précédents doivent rester en place, notamment la porte animée du 10, le chêne et l'eau bavarois, le sable et les collisions du 02, les variantes de tour 04, les bruitages utilisateur et le démarrage optimisé.

## Réalisation intégrée

Le bas du niveau 13 a été clarifié après la première intégration : margelle claire unique, grands blocs plus sombres et fondations décoratives atténuées et descendues. Voir `assets/NEW-YORK-QUAY.md` pour la ressource, les vues avant/après et le contrôle GPU. La géométrie reste identique.

Le bas du 14 utilise un trottoir clair et un soubassement de béton plus sobre, partagé avec les bords de fosses. Les fondations des bâtiments et du métro sont atténuées et ancrées au sol ; le panorama rejoint leur bande sans vide entre les plans. Voir `assets/NEW-YORK-STREET-GROUND.md` pour les comparaisons, le prompt de la matière et le contrôle GPU.

Les grandes baies du 15 ont une vue de Manhattan en parallaxe à 0,025 derrière le hall à 0,08. Les décors techniques superposés ont été retirés ; le mouvement extérieur reste limité aux vitrages, avec les montants attachés au mur. Voir `assets/HALL-WINDOWS.md` pour les coordonnées des carreaux, les comparaisons et la vidéo.

Les bords gauche et droit du 16 utilisent de longs montants d’acier gris-bleu, avec trois variantes, un liseré bronze et une ombre intérieure. Ils remplacent les bandes de marbre répétées et suivent exactement les murs physiques, à la vitesse du premier plan. Voir `assets/NEW-YORK-TOWER-EDGES.md` pour la planche, les jonctions et les contrôles de scrolling.

L’eau du 13 est animée par un atlas préchargé : ondulations des reflets et fines crêtes lumineuses, avec rive et pile du pont fixes. Elle suit le panorama à 0,08 et le temps de niveau sauvegardé ; la pause la fige. Voir `assets/EAST-RIVER-WATER.md` pour les masques, la vidéo et les contrôles.

Le drapeau américain au sommet du pont flotte lui aussi : plis du tissu et ombrage discret, attache et mât fixes. Son atlas est préparé au chargement et suit la même horloge et la même parallaxe que le panorama. Voir `assets/BRIDGE-FLAG.md`.

- `new_york_levels.py` décrit les trois parcours horizontaux indépendants. La porte termine le 14 à x=14 200 sur le dernier sol continu ; l’approche commence à x=14 110. Le 15 utilise le décor du hall et les plateformes en pierre dès x=0, avec une vue extérieure distincte derrière les vitrages.
- `new_york_tower.py` définit le 16 avec un germe propre, une version de tracé indépendante, 96 étapes, deux paliers de checkpoint et des branches facultatives. Les Gyrosphères sont espacées des rangs de scarabées ; la skyline finale apparaît au-dessus d’une hauteur fixe du bâtiment.
- `new_york_art.py` prépare trois familles de plateformes, les panoramas sans boucle, les variantes urbaines et les six registres de paroi. Les plans extérieurs sont à 0,08 / 0,24 / 0,48, les supports jouables à 1,00. Le 15 utilise le hall à 0,08 et la vue derrière les baies à 0,025. Dans la tour 16, la paroi verticale et ses fenêtres intégrées restent à 0,24. Le cadrage du quai permet de découvrir le pylône du pont dans la dernière partie du 13.
- Au 14, la skyline ne contient pas de façades proches : les maisons et la voie ferrée ont leurs propres vitesses. Les commerces, l’atelier du métro, les cours et le parvis Art déco se succèdent dans un ordre fixe, avec pavement continu et assises liées à chaque plan. Le viaduc reste continu et le train n’est placé qu’une fois. Les quatre sources de fumée suivent les cheminées de l’atelier et de l’annexe finale, sans retour périodique. Voir [les ressources et contrôles du niveau 14](../assets/new-york-street-14/README.md).
- Les nouveaux gardiens industriels utilisent 60 poses et leurs miroirs dans un atlas résident. Les autres familles conservent les robots et animations existants. Le cri utilisateur des rapaces et les sons des robots restent utilisés.
- `campaign.py`, le constructeur de niveaux, les distributions du rendu, les libellés, bilans et vingt langues couvrent les seize niveaux. Le mode automatique de bezel conserve l’Éclipse solaire pour New York ; les choix manuels restent disponibles.
- `savegame.py`, `hotseat.py`, les codes et les High Scores continuent de passer par la borne commune. Aucun changement du format de sauvegarde v1, ni des géométries/identifiants des niveaux 01–12. Les codes LV13–LV16 suivent le mécanisme existant : HUD, sauvegarde par joueur et exclusion des High Scores.

Les ressources finales et leurs prompts sont décrits dans `assets/NEW-YORK-WORLD-PROMPTS.md`. Les versions générées précédentes restent conservées ; seules les versions à transparence corrigée sont consommées.

## Jouer et reproduire les contrôles

### Nouveaux parcours New York

Les quatre niveaux ont été réagencés pour abandonner la répétition des petits escaliers bas/haut/bas des mondes précédents, sans ajouter de mécanique.

- **13 — Quais :** travées de chargement horizontales, balcons décalés, deux montées vers des plateformes hautes et une approche du pont en trois marches. Les fosses alternent de 200 à 380 unités ; le second checkpoint est reculé sur un quai sûr.
- **14 — Rails :** passages bas sous les rails, longues travées de maintenance, escaliers courts, balcons doubles et changements de hauteur. Une fosse de 500 unités demande une passerelle intermédiaire ; les gardiens conservent leur sol et leur aire de patrouille.
- **15 — Immeuble :** vestibule dégagé, mezzanines longues, galeries superposées et détour facultatif vers la gauche au-dessus de la galerie technique. Les plafonds bas laissent passer les gardiens ; les lames restent identifiables sous les balcons.
- **16 — Ascension :** route dessinée à la main dans un puits central, courses obliques, retours et six paliers horizontaux de 720 unités en deux sections. Les espacements verticaux varient ; les checkpoints restent aux étapes 31 et 63, avec les mêmes hauteurs de départ et d’arrivée.

Les ennemis gardent leurs profils et effectifs. Les ressources sont de 77 / 81 / 84 / 123 éclats ; les branches dangereuses restent à 1 / 2 / 3 / 14. La dernière passerelle du 14 a été retirée pour dégager la porte ; le médaillon reste sur son accès antérieur. Le vérificateur contrôle l’accès aux 90 passerelles horizontales, dans les deux directions, depuis la route au sol.

À la demande de l’utilisateur, les cinq sauvegardes de développement ont été supprimées et la compatibilité des anciens tracés New York retirée. Chaque niveau possède une seule géométrie ; le démarrage, le rendu et les sauvegardes utilisent directement cette définition. Aucun fichier de tracé historique, sélecteur de version ni préchargement doublé n’est conservé pour New York.

### Entrée de l’immeuble à la fin du 14

`city_exit.py` règle l’approche et le centre de la porte sur le dernier sol du 14. Le contrôleur de marche en profondeur et l’atlas d’animation déjà utilisés au château sont partagés, sans nouvelle texture ni nouvelle mécanique. Le héros doit être posé au sol ; le bord droit est bloqué même en planant. Les contrôles, tirs et attaques sont suspendus pendant l’entrée, puis le bilan est attribué une seule fois après la disparition du héros. Les vies, le score et l’énergie sont conservés au passage vers le 15.

La pause fige la séquence ; une sauvegarde actuelle la reprend à la même phase, également dans les deux parcours indépendants du hot seat. Les sauvegardes des tirs des sentinelles sont désormais validées à partir des ennemis réellement présents, ce qui inclut les niveaux New York.

`python tools/preview_city_exit.py` produit `output/city-entry-demo.mp4` : approche, entrée, bilan puis début du 15 en intérieur, en 7 secondes à 60 images/s. Le contrôle Direct3D 11 de 420 images ne constate aucun nouveau transfert pendant l’entrée ni pendant le démarrage du hall. Les sept tests de `tests/test_city_exit.py` couvrent le seuil, le centrage, les contrôles, le bilan, la pause, la sauvegarde, le planage, le hot seat et le décor intérieur dès le départ.

```powershell
python -m jumpingjack --windowed --play --level 13
python -m jumpingjack --windowed --play --level 16
python tools/verify_new_york.py
python tools/verify_new_york.py --combat
python tools/audit_balance.py output/new-york-campaign-balance-validation.json
python tools/preview_new_york_world.py --native-check --video
python -m unittest discover -s tests -v
```

Les codes de démarrage `LV13`, `LV14`, `LV15`, `LV16` fonctionnent aussi. La prévisualisation utilise des réglages, scores et sauvegardes temporaires ; elle ne touche pas les parties du joueur. Échap ou la fermeture interrompt la fenêtre. La vidéo `output/new-york-world-demo.mp4` présente des scènes contrôlées et non une traversée complète.

## Vérifications et limites

Les trois cheminées de la façade industrielle du 14 émettent une fumée légère
et animée, calée sur leur plan de parallaxe (0,48), avec des phases différentes
et un atlas préchargé. Les réapparitions de la façade sont également animées.
Détails : `assets/CHIMNEY-SMOKE.md`.

Les lames des passerelles 13–16 sont fixées au dessous réel de leur poutre,
en prolongeant uniquement leur attache supérieure. Chaque rangée compte une
lame de moins, centrée avec des marges égales, et les collisions suivent ce
placement. Les collisions suivent désormais le contour opaque réel de l'image,
y compris près des pointes et des fixations. La densité atteint 5, 7, 9 et 18
passerelles piégées, en préservant les balcons à canons et l'itinéraire principal
de la tour. Les fragments parasites au bord
de la grande plateforme en pierre sont exclus du recadrage. Le composite est préchargé,
commun au défilement horizontal et vertical : `assets/NEW-YORK-SPIKE-MOUNTS.md`.

Le sommet du 16 est désormais un toit-terrasse avec corniche et charpente,
parapet, local technique, jardinières et ventilation. Le palier final est élargi
en conservant l'accès par le puits à droite et l'arrivée à x=640, y=261.
Ressource, ancrage et prompt : `assets/NEW-YORK-TERRACE.md` ; capture et trois
derniers sauts : `tools/preview_tower_terrace.py`.

Les fenêtres du 16 disposent d'un panorama extérieur commun avec parallaxe
verticale : ville à 0,06, paroi à 0,24, montants conservés. Les trois types de
baies et les panneaux inversés sont couverts, sans toucher aux raccords ni à
l'ouverture du toit. Détails : `assets/TOWER-WINDOWS.md`. Les tests et la
prévisualisation GPU sont dans `tests/test_tower_windows.py` et
`tools/preview_tower_windows.py`.

La régression complète de l’entrée animée 14→15 a validé **812 tests, sans échec ni erreur**. Les modules ont été répartis entre trois processus isolés ; synthèse : `output/city-entry-regression-validation.json`, journal : `output/city-entry-regression-full-tests.log`. La retouche ultérieure des baies passe 23 tests ciblés (baies, monde New York et entrée de l’immeuble), avec un contrôle GPU de 360 images sans nouveau transfert : `output/hall-windows-regression.log` et `output/hall-windows-validation.json`.

L’audit de géométrie (`output/new-york-layout-validation.json`) valide les 20 franchissements des niveaux 13–15, les quatre médaillons, les départs/checkpoints sur support et les 96 étapes du 16, sans planage, énergie ni téléportation. Aucun contact avec les lames latérales pendant cette ascension simulée. L’audit de campagne retrouve 87 franchissements vérifiés sur les seize niveaux et les seize médaillons accessibles.

Les tests spécifiques du monde 4 vérifient les sauvegardes des niveaux 01–16, la première seconde après chaque reprise, la mort sans changement de niveau, le Game Over définitif, le hot seat indépendant, les codes/HUD/High Scores, INVI vulnérable aux chutes et l’Atlas 12→13 sans double comptabilisation.

Le contrôle GPU d’ensemble, antérieur au déplacement de la porte (`output/new-york-world-render-validation.json`), utilise Direct3D 11 : 1 650 images contrôlées, sans mort ni nouveau transfert pendant les scènes. Il vérifie aussi les passages par les seize niveaux puis les retours 16→01→13→16→01, pour détecter les évictions qui affecteraient notamment le hot seat. Le raccord actuel 14→15 est vérifié séparément sur 420 images dans `output/city-entry-validation.json`. La capture fixe du sommet place le héros sur sa plateforme à des fins d’inspection ; elle ne prouve pas une traversée de combat.

Le contrôle de résidence conserve 3 962 textures et couvre les seize niveaux et les retours dans la campagne, sous la capacité de 6 144 textures. Aucun nouveau transfert dans les scènes ni les vingt contrôles de retour. Il ne constitue pas une garantie de cadence sur tout matériel. La vidéo finale dure 27,5 secondes, en 1 920×1 080 à 60 images/s, sans piste audio.

Le rapport de combat conservé, antérieur au déplacement de la porte, termine le 15 sans mort, avec trois vies et 70 unités d’énergie, épuise ses trois vies aux 13 et 14 et ne termine pas le 16. Sa stratégie n’avait pas été adaptée aux nouveaux itinéraires ; les profils et effectifs ennemis restent conservés. `output/new-york-gameplay-validation.json` détaille ces résultats. La validation complète de géométrie, des sauvegardes, de l’entrée actuelle et du rendu est distincte de ce contrôle de combat. Le réglage fin des rencontres et le ressenti manette restent à éprouver en jeu.
