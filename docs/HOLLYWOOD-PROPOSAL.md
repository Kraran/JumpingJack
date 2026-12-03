# Monde 5 — Hollywood : proposition à valider

Proposition validée par l'utilisateur le 29 novembre 2026. L'intégration et les vérifications sont documentées dans `HOLLYWOOD-WORLD.md` ; le texte ci-dessous conserve la proposition initiale.

État au 29 novembre 2026. **Direction proposée, aucune intégration des niveaux 17–20.** Les noms, lieux et longueurs ci-dessous sont discutables. Aucun fichier de jeu ni aucune ressource existante n'est remplacé.

Planches générées avec `image_gen` intégré :

- [Quatre ambiances 17–20](https://github.com/Kraran/JumpingJack/releases/tag/demos-v0.9.0).
- [Trois familles de plateformes](https://github.com/Kraran/JumpingJack/releases/tag/demos-v0.9.0).
- [Prompts exacts et références](https://github.com/Kraran/JumpingJack/releases/tag/demos-v0.9.0).

Ces fichiers sont conservés localement dans le dossier de concepts couvert par les exclusions Git existantes. Les images montrent les matières et intentions ; elles ne fixent pas les hauteurs des appuis, les proportions des ennemis ou les collisions. Les lames illustrées ne remplacent pas les ressources actuelles.

## État constaté

Dépôt `D:\JumpingJack`, branche `main`, origine `Kraran/JumpingJack`. Nombreuses modifications et ressources locales, dont les mondes 3 et 4 : conservées. Aucun `AGENTS.md` trouvé dans le dépôt ni à sa racine parente `D:\`. Aucune publication ni opération Git de nettoyage.

`campaign.py` fixe `LAST_LEVEL=16`, expose les configurations et les tours 4/12/16. Le 16 reste donc la fin provisoire. `balance.py` contient les profils 01–16 et une cible réservée au 20. `BALANCING.md` distingue déjà géométrie vérifiée et combats encore à éprouver ; ses anciens rapports ne constituent pas une nouvelle validation.

Sources examinées : `new_york_levels.py`, `new_york_tower.py`, `new_york_art.py`, `NEW-YORK-WORLD.md`, exemples bavarois, physique `Hero.update` dans `main.py`, `tools/audit_balance.py`, `tools/verify_new_york.py`, prévisualisations New York et Atlas, tests New York/équilibrage/codes/Atlas, bornes des sauvegardes et du hot seat. Références visuelles : captures existantes `output/new-york-railway.png` et `output/new-york-hall.png`. Elles servent de référence de style ; leur inspection n'est pas un nouveau contrôle GPU.

L'Atlas possède déjà Hollywood (34,10167 ; −118,32667), son illustration dans la cinquième cellule utile et les quatre trajets, dont New York → Hollywood. `main.py` déclenche les voyages aux multiples de quatre seulement avant le dernier niveau jouable. Le trajet est donc préparé graphiquement, mais le 16 ne lance pas encore le 17.

## Identité : Hollywood, l'envers du rêve

Traverser le cinéma depuis sa façade publique jusqu'aux structures qui fabriquent l'illusion, puis déboucher sur un vrai paysage. Un Hollywood condensé et fictif, sans prétendre raccorder métriquement des lieux réels.

Réalisme illustré détaillé du jeu : stuc ivoire, laiton champagne, émail turquoise patiné, bois de plateau usé, acier bleu pétrole, grès ocre et végétation sèche. Après-midi doré au boulevard, lumière chaude sur les décors, clair-obscur tungstène dans le studio, puis coucher de soleil violet et ville lumineuse au final. Les éclats dorés, le héros et les signaux d'attaque conservent leur contraste.

Le cinéma apparaît par les marquises, les fausses façades et leurs étais, les praticables, les projecteurs, les passerelles et les collines. Les accessoires restent secondaires : pas de tapis de bobines ou de clap géant à chaque écran. L'enseigne apparaît loin au 17, se laisse deviner par les ouvertures du 18, puis devient le repère d'arrivée du 20.

## Quatre niveaux proposés

| Niveau / nom de travail | Lieux et composition | Rythme de jeu et rencontres | Raccord |
| --- | --- | --- | --- |
| **17 — Le Boulevard des Premières** | Cinéma à marquise, façades basses de stuc, étoiles en terrazzo, palmiers espacés ; collines visibles entre les îlots. | Courses au sol entrecoupées de sauts sur marquises ; petits groupes d'appuis à hauteur égale, puis descente vers une large réception. Automates bas, rapaces mécaniques, une ligne de tir lisible après un replat. Les enseignes décoratives ne sont pas des appuis. | Portail des studios, dans la même lumière. |
| **18 — L'Envers des Décors** | Backlot : rue western, puis décor méditerranéen ; revers des façades sur étais, hangars et châssis de tournage. Deux familles de décors, pas un défilé de tous les mondes précédents. | Longs praticables, ruptures courtes, une séquence haute facultative revenant en arrière vers la récompense ; changements de hauteur irréguliers. Gardes cascadeurs et sentinelles de tir alternent, aérien ponctuel en espace ouvert. | Grande porte de plateau, entrée au 19. |
| **19 — Sous les Projecteurs** | Intérieur d'un grand studio, décors incomplets sur tréteaux, cintres et passerelles. Baies et porte ouverte sur les collines, sans skyline new-yorkaise. | Route horizontale à deux registres : coursives hautes discontinues, sol technique et réceptions basses. Montées courtes suivies de traversées et de descentes préparées ; pas d'alternance gauche/droite de tour. Gyrosphères dans des volumes dégagés, gardes et canons dans des séquences distinctes avant une combinaison finale. | Sortie de service vers la colline. |
| **20 — Le Dernier Plan** | Chemin technique dans les collines, charpentes arrière de l'enseigne, belvédère sur Los Angeles. Panorama qui s'ouvre progressivement. | Finale horizontale en trois actes : terrain et sauts, traversée technique sous pression, dernière combinaison puis arrivée dégagée. Montées par replats, sans puits vertical ni volées répétées. | Terrasse rocheuse sûre, enseigne et ville visibles ; conclusion de campagne. |

Longueurs de travail : environ 12 800 / 14 400 / 13 600 / 14 400 unités. Ce sont des enveloppes à ajuster, pas des plans validés. Deux checkpoints et un médaillon facultatif par niveau. Les repos suivent la fin d'une séquence, pas un espacement mécanique identique partout.

### Format recommandé pour le niveau 20

Un **parcours final horizontal en trois actes**, compatible avec le scrolling horizontal et les terrains en terrasses existants :

1. **La montée des collines** : roches, petits ravins et appuis techniques ; premier acte ouvert, difficulté au-dessus du 19 mais lisible. Premier checkpoint après la première synthèse.
2. **Derrière les lettres** : service de l'enseigne, fondations, passerelles fixes ; les grandes lettres et leurs supports sont en arrière du jeu, jamais présentés comme des plateformes. Alternance de tirs télégraphiés et de franchissements, avec zones pour observer et préparer son saut. Second checkpoint après ce passage.
3. **Le dernier plan** : séquence finale compacte réunissant les comportements connus, une réception large, puis quelques pas jusqu'au belvédère sans menace. Victoire seulement quand le héros atteint au sol la zone finale sûre. Pas de porte à franchir ni de saut aveugle dans le vide.

La hauteur du terrain progresse par paliers dans la fenêtre actuelle ; une caméra à deux axes n'est pas nécessaire à cette direction. Le grand panorama donne l'échelle de la conclusion. L'enseigne et les appareils d'éclairage ne deviennent pas des dangers mobiles. La victoire conserve le bonus de fin de niveau compté une seule fois, puis propose un bilan des cinq mondes, score, temps et médaillons, avec les règles de High Scores et de hot seat actuelles. Le déroulé du bilan final reste à concevoir après validation artistique.

Alternative discutable : conclure le 20 dans un immense plateau ouvert, par une dernière scène de tournage et une sortie vers les collines. Cela renforcerait le cinéma, mais donnerait moins de place au paysage et à l'enseigne ; la traversée extérieure est recommandée.

## Plateformes : trois familles propres à Hollywood

- **A — Marquise** : bord de terrazzo clair, laiton champagne et panneau turquoise ; petites ampoules dans la face. Boulevard, puis quelques traces au portail des studios.
- **B — Praticable** : bois sombre usé, dessus plus clair, ferrures noires aux extrémités. Backlot et plateaux, sans grosses consoles créant de faux appuis.
- **C — Passerelle** : acier bleu pétrole ajouré, bord supérieur argenté et repères ambrés ponctuels. Cintres et services de l'enseigne.

Cinq longueurs natives 120/180/240/300/360, chacune dessinée séparément, épaisseur de collision 32. Les parties visuellement ajourées ne sont pas des trous traversables : dessus continu. Les garde-corps et consoles décoratifs ne doivent pas brouiller la silhouette de collision. Raccords par embouts et modules compatibles, pas par étirement d'une seule poutre.

Les lames existantes se fixent sous la face porteuse, centrées selon les largeurs natives et leurs masques préparés, jamais sous une boîte englobante trompeuse. Leur dessus reste praticable. Les sections à plafond bas et à lames gardent une route explicitement sûre, avec possibilité d'anticipation.

## Ennemis et dangers

| Habillage Hollywood | Comportement conservé | Lecture indispensable |
| --- | --- | --- |
| Automate de manutention bas, roues et carter de studio | Scarabée | Orientation, poursuite et volume bas inchangés |
| Rapace mécanique de trucage | Vautour | Préparation du piqué, cri, silhouette des ailes |
| Projecteur sentinelle sur châssis bas | Scorpion | Canon visible, charge lumineuse puis projectile ; aucun rayon lumineux décoratif confondu avec son tir |
| Automate cascadeur avec bouclier de protection et lame courte | Hoplite | Même mêlée, course, rotation, alerte et animations de destruction |
| Drone caméra sphérique | Gyrosphère | Poursuite limitée à l'écran du héros, 120 unités/s |

Dangers : fosses techniques, ravins et lames sous les plateformes. Les câbles, grues, décors et projecteurs ne créent pas de nouvelles collisions dangereuses implicites. Les mécanismes existants suffisent ; les mouvements de caméra de cinéma ou d'accessoires restent décoratifs. Aucun nouveau comportement de boss n'est nécessaire au format proposé.

## Difficulté : hypothèse de réglage, à éprouver

La physique réelle reste celle de `Hero.update` : course 340 unités/s, impulsion −790, gravité 1 550 hors planage, pas fixe du jeu, accélération et collisions actuelles. Un calcul balistique ne suffit pas à prouver un saut ; les plafonds, lames, inertie et réceptions doivent entrer dans la simulation.

Interpolation proposée vers la cible 20 déjà réservée :

| Niveau | Poursuite automate | Alerte aérienne | Charge / recharge sentinelle | Course / alerte garde |
| --- | ---: | ---: | ---: | ---: |
| 16, actuel | 340 | 0,32 s | 0,62 / 1,10 s | 520 / 0,22 s |
| 17, proposé | 344 | 0,31 s | 0,60 / 1,06 s | 528 / 0,21 s |
| 18, proposé | 348 | 0,30 s | 0,585 / 1,025 s | 535 / 0,20 s |
| 19, proposé | 351 | 0,29 s | 0,565 / 0,99 s | 543 / 0,19 s |
| 20, cible réservée | 355 | 0,28 s | 0,55 / 0,95 s | 550 / 0,18 s |

Ces valeurs ne sont pas appliquées. Interpoler aussi les autres paramètres du profil jusqu'à la cible complète existante. Si une combinaison devient injuste, revoir placement, visibilité ou chevauchement des attaques plutôt que forcer les seuls chiffres de fin de monde. Pas de tir déclenché depuis hors champ pendant un saut engagé, ni de reprise dans une attaque immédiate.

La progression porte sur la combinaison et le placement, pas sur l'augmentation automatique du nombre d'ennemis ou de fosses. Conserver des zones de préparation et des alternatives d'esquive. Les éclats se répartissent avant/après les séquences de combat ; aucun saut principal ne dépend d'une réserve de planage. Le médaillon reste facultatif et accessible au saut normal ; sa prise et le retour à la route doivent être vérifiés. Le rayon conserve son coût et ses impacts actuels.

## Plans, supports et préparation graphique

Point de départ : plans existants 0,08 / 0,24 / 0,48 ; terrain et surfaces jouables à 1,00. Un objet et son socle restent sur le même plan. Les collines et la ville lointaines n'emportent aucun mur proche. Les façades de boulevard et de backlot sont espacées, avec des vues ouvertes sur les fonds. Le premier plan reste parcimonieux.

Les bandes basses suivent le terrain, particulièrement aux ravins et aux changements de hauteur. Aucun bandeau horizontal opaque ajouté pour masquer un raccord. Toute grande façade possède un socle sur ses deux extrémités ; fausses façades avec étais et semelles visibles. Les murs se terminent par corniche, couvertine ou charpente achevée, sans montants isolés qui continuent dans le ciel.

Prévoir au moins trois variantes de chaque grande famille : façades de cinéma, revers de décors, travées de studio et structures de service. Préparer aussi les extrémités gauche/droite et les fermetures hautes. L'enseigne finale est unique. Les panoramas et panneaux doivent couvrir toute la course de caméra sans répéter ce repère.

Au 19, vues extérieures à travers baies et porte : collines à hauteur cohérente, masques d'ouverture fixes au bâtiment, paysage sur son propre plan lent. Contrôler les limites de masque et le déplacement depuis les deux extrémités du niveau. L'éclairage animé ne crée pas d'obstacle ou de danger supplémentaire.

Découpes, transformations, masques, textes, animations et atlas GPU préparés au chargement. Le rendu n'alloue, ne transforme et ne charge aucune ressource. Mesurer le coût de démarrage et le cache résident avant de choisir la quantité finale de variantes.

## Intégration prévue après accord

1. Créer les configurations et l'art Hollywood ; inscrire 17–20 dans `campaign.py` et relever `LAST_LEVEL` à 20. Garder le 20 hors de `TOWERS`, adapter le terrain en terrasses aux besoins réels.
2. Contrôler 16 → Atlas 3→4 → 17 et 17→18→19→20 : joueur actif, vies, énergie exacte, score et statistiques comptabilisés une seule fois. Pas de voyage au-delà de Hollywood.
3. Compléter titres, HUD, bilans et traductions, ligne de commande et sélection directe. La table `draw_victory` a seize entrées explicites : relever la borne ne suffit pas.
4. Étendre les codes LV17–LV20 et IN17–IN20 via les bornes partagées ; conserver INVI, signal HUD, exclusion des High Scores, persistance et indépendance des joueurs.
5. Vérifier sauvegarde/restauration de chaque niveau, états d'ennemis, objets collectés, checkpoints et codes. Respecter le format actuel ; aucune migration d'anciens tracés de développement.
6. Vérifier mort avec vies restantes, reprise au checkpoint ou au début du niveau courant, Game Over définitif, fin individuelle en hot seat et fin de campagne au 20. Le bonus ne doit être attribué qu'une fois, y compris après sauvegarde et changement de joueur.
7. Préserver contrôles, vibrations, sons stéréo positionnels, impacts solaires, réglages audio, bezels, F12, animations et attract mode limité aux menus de démarrage.

## Validation prévue et limites de cette étape

Les deux planches sont des **illustrations de direction artistique** ; elles ne sont ni des sprites de production, ni une géométrie validée, ni des captures Hollywood du moteur. Les positions d'appuis représentées restent à redessiner selon la physique.

Réutiliser `tools/audit_balance.py` et `audit_balconies` pour les fosses, toutes les plateformes, médaillons, lames et reprises, avec `Hero.update`, sans énergie ni protection contre les chutes. Examiner les fenêtres d'impulsion, pas seulement l'existence d'un essai réussi. Vérifier également les retours des branches et les transitions de terrain.

Adapter la prévisualisation contrôlée existante à des captures GPU aux débuts, milieux, checkpoints, bords, raccords et fins des quatre niveaux. Tester scrolling lent/rapide, panoramas, supports, fenêtres, jonctions et finale ; vérifier l'absence de nouveaux transferts après préchargement. Ces passages protégés valident le rendu et la géométrie observée, pas les combats.

Faire séparément les essais avec ennemis actifs, vies et énergie finies, sans INVI. Consigner morts, blocages et reprises ; un pilote automatique incomplet n'établit pas à lui seul la difficulté humaine. Une passe clavier/manette complète reste nécessaire pour juger le ressenti et la justice des situations.

Étendre les tests existants des mondes, codes, sauvegardes, hot seat, bonus, High Scores, Atlas, préchargement et victoire ; réviser ceux qui attendent explicitement une fin au 16 ou le rejet des codes 17–20. Les vérifications historiques de New York restent distinctes de celles d'Hollywood.

Contrôle exécuté pour cette proposition : `python -m unittest tests.test_world_journey.JourneyGeometryTests tests.test_new_york.NewYorkGeometryTests.test_profiles_reach_world_four_target_with_hollywood_headroom -q` : **4 tests réussis**. Ils contrôlent la géographie et le temps de l'Atlas ainsi que la marge de réglage existante ; ils ne valident ni le raccord jouable 16→17, ni des tracés ou combats Hollywood encore inexistants. Aucune nouvelle capture Hollywood en jeu ni mesure GPU n'est possible avant son intégration.
