# Monde 5 — Hollywood, l'envers du rêve

## Malibu Beach

Sortir par la gauche au début du niveau 17 ouvre un détour vers Malibu Beach.
Jack entre par la droite et traverse la corniche, la jetée puis la plage.
Un seul panorama couvre le littoral, avec la route et les pilotis ancrés dans le même paysage.
Au premier plan, le trottoir du niveau 17 se prolonge puis se fond dans le grès.
Trois médaillons s’échelonnent sur 2 460 unités à l’approche de la sortie.
Les deux sorties ramènent au point de départ du niveau 17. Le passage reste ouvert. Chaque décor retrouve ses objets ramassés, ses ennemis et ses obstacles dans l’état où Jack les a laissés.

Les passerelles passent du bois peint de la corniche aux madriers de la jetée, puis au bois blanchi de la crique. Le dessus suit les volumes de collision. Les pieux et contreventements défilent avec les tabliers et leurs pieds rejoignent la berge. La planche de textures a été générée avec ImageGen à partir d’une consigne de trois finitions de bois vieilli vues de face, dans la lumière de la côte californienne. [Planche de textures](../assets/malibu/bois-passerelles-v1.jpg)

Les deux ressources ont été générées avec ImageGen. La consigne du panorama était de peindre un littoral californien d’un seul tenant, avec un horizon unique, une crique rocheuse à gauche, une jetée sur pilotis au centre et un café des années 1930 sur la corniche à droite, sous la même lumière. La consigne du grès était de peindre une coupe de talus vue de profil, avec un sommet sableux plat et des strates horizontales raccordables. [Panorama](../assets/malibu/littoral-v2.jpg) · [Grès](../assets/malibu/gres-v2.jpg)

## Oiseaux dans le ciel

Les niveaux 17, 18 et 20 réutilisent les petites silhouettes animées du niveau 10, sur un plan à 0,12 entre les panoramas à 0,08 et les décors proches. Au 17, passages isolés puis duo dans les dégagements du boulevard ; au 18, oiseau haut puis duo au-dessus des toits de studios ; au 20, duo sur l’approche et oiseau plus haut vers le belvédère. Les positions, altitudes, sens et phases diffèrent selon le parcours. Les façades, les palmiers et le panneau Hollywood masquent les oiseaux lorsqu’ils passent devant eux. Pause et Rewind suivent le temps du niveau ; aucun effet sur le gameplay.

## Studios des niveaux 18 et 19 — 10 décembre 2026

Le 18 alterne saloon unique, shérif et banque, façade méditerranéenne fleurie, porte cochère, revers des façades et atelier. Le 19 conserve un palais unique, puis présente un croiseur spatial de tournage et une ville miniature sur tréteaux, avant les chariots de service. Les décors ne bouclent plus sur les mêmes grandes façades.

Cour en béton continu au 18, plancher de studio commun aux deux profondeurs au 19, raccords fondus et supports complets. Le paysage conserve sa parallaxe à 0,08 derrière l'arche et les portes ; paroi et cadre de studio à 0,24, décors et leurs châssis à 0,48. Parcours, collisions, objets, ennemis et sauvegardes conservés. [Ressources, prompts et contrôles](../assets/hollywood-studios/README.md).

## Boss final — Pyroclaste

Le belvédère du niveau 20 mène au Titan des braises avant le bonus de fin de niveau. 15 PV, avant-bras écailleux en gardes haute/basse, souffle de feu annoncé par le torse lumineux et visé par la tête, scorpions robots invoqués. La défaite en grand brasier conclut le cycle avant le retour au niveau 01. Les PV restent acquis entre les vies et indépendants en hot seat. **BOS5** ouvre directement l'arène. [Description et vérifications](../assets/PYROCLASTE-BOSS.md).

## Poubelles métalliques cassables

32 poubelles de tôle galvanisée sont réparties dans les niveaux 17 à 20, huit par niveau. Le rayon solaire détache le couvercle puis disperse la tôle et quelques petits papiers, avec un bruitage métallique positionnel. L’animation est préparée à l’avance, les destructions restent indépendantes par joueur et suivent les sauvegardes actuelles. Les audits incluent toutes les poubelles intactes ; le belvédère final du 20 reste dégagé. [Ressources, fonctionnement et vérifications](../assets/HOLLYWOOD-METAL-BIN.md).

## Bezel Âge d'or — 30 novembre 2026

La proposition A est intégrée sans retouche dans `assets/bezels/hollywood-v1.png`. Elle figure dans Configuration → Cadre d'écran sous le nom « Âge d’or » et équipe automatiquement les niveaux 17 à 20. Le choix manuel reste possible sur tous les niveaux et se conserve dans les préférences. Les six textures de bezel sont préchargées ; les neuf lignes du menu, Retour compris, restent visibles. Les 56 tests ciblés réussissent. Le contrôle Direct3D 11 couvre cinq résolutions et sept modes, avec pixels du jeu inchangés, aucun transfert supplémentaire de texture et coordonnées souris correctes. Les menus de démarrage et l'Atlas conservent le cadre solaire en mode automatique. Rapports : `output/bezel-hollywood-tests.log` et `output/bezel-hollywood-validation.json`. Captures : `output/bezel-hollywood-3840.png` et `output/bezel-hollywood-selection-menu.png`. Les trois propositions et leurs prompts restent dans `output/concepts/bezel-hollywood-v1/`.

## Campagne en cycles successifs

Le 20 clôt désormais un cycle, puis Continuer ramène au 01 en conservant la partie. Les ennemis et leurs tirs passent à ×2 au cycle 2, ×3 au cycle 3, etc. Le HUD, les sauvegardes et les parcours indépendants en hot seat portent ce numéro ; le Game Over reste définitif. Les règles et vérifications sont détaillées dans `CAMPAIGN-CYCLES.md`. Les paragraphes historiques sur une fin de campagne définitive après le 20 précèdent cette demande.

## Renforts de gyrosphères — 30 novembre 2026

Ajouts demandés : +1 au 17, +2 au 18, +3 au 19 et +4 au 20. Les totaux deviennent 1/2/7/6 gyrosphères et 13/16/19/22 ennemis. Nouvelles positions : 17 `(6780,260)` ; 18 `(3500,255)`, `(9150,245)` ; 19 `(1570,250)`, `(5170,295)`, `(9210,235)` ; 20 `(1420,300)`, `(4690,210)`, `(7160,160)`, `(11080,70)`. Les positions initiales restent dans des espaces libres, hors des départs/checkpoints ; le dernier belvédère reste dégagé. La gyrosphère préexistante du 20 à x=12620 passe de y=155 à y=125 pour sortir de la plateforme à y=160. Vitesse, comportement, ressources et géométrie restent inchangés ; aucune migration de sauvegarde n'est ajoutée.

Contrôles : 24 tests Hollywood/gyrosphères réussis (`output/hollywood-extra-gyrospheres-tests.log`), dont effectifs, dégagement des apparitions, poursuite, reprise et sauvegarde. L'audit physique vérifie les 25 franchissements et 116 passerelles. Le pilote adaptatif avec ennemis actifs termine le 18 avec une mort, mais épuise ses trois vies aux 17, 19 et 20 ; il ne valide donc pas l'équilibrage humain. Au 19, une des morts est causée par une gyrosphère ; aux 17 et 20, les morts du pilote viennent des autres ennemis. Rapports : `output/hollywood-extra-gyrospheres-audit.log`, `output/hollywood-layout-validation.json`, `output/hollywood-adaptive-gameplay-validation.json`.

## Grande enseigne du niveau 20 — finition gauche

La coupe verticale de la base rocheuse est remplacée par une épaule inclinée de grès, rochers et maquis. Le nouvel élément est assemblé avec l'enseigne au chargement, avec un raccord fondu dans la roche et un pivot conservant la position des lettres. L'ensemble suit la même parallaxe 0,24. Les 13 tests Hollywood passent et trois vues GPU (360 images) ne produisent aucun transfert de texture supplémentaire. Ressource, prompt et captures : `assets/HOLLYWOOD-SIGN-LEFT-EDGE.md`.

## Animation de mort des gardiens — 30 novembre 2026

À la demande de l'utilisateur, les quatre dernières poses sont ensuite descendues de **3 pixels natifs** par rapport à cet ancrage. Ce léger enfoncement rapproche les mains et les bottes de la surface malgré la silhouette arrondie de l'armure et la pointe plus basse de l'épée. Le décalage est préparé dans l'atlas, identique dans les deux orientations ; les poses debout restent inchangées. Captures actualisées : `output/hollywood-guardian-settled-1.png` et `output/hollywood-guardian-settled--1.png`.

L'ancrage des quatre dernières poses utilise le bord opaque de l'image effectivement redimensionnée. Arrondir uniquement la coordonnée source laissait notamment le corps Hollywood quelques pixels au-dessus du sol. Le premier correctif alignait ce bord au pivot du sol ; le test d'atlas vérifie maintenant les 3 pixels d'enfoncement ajoutés ci-dessus, pour les quatre habillages et leurs deux orientations. Captures du premier ancrage : `output/hollywood-guardian-grounded-1.png` et `output/hollywood-guardian-grounded--1.png`.

Contrôle de cet ancrage : 30 tests réussis (`output/guardian-ground-contact-tests.log`) ; 240 images GPU dans les deux orientations, décalage mesuré nul sur toutes les poses au sol et aucun transfert de texture supplémentaire (`output/guardian-ground-contact-gpu.json`).

Le découpage à hauteur égale des trois rangées des planches de mort importait quelques pixels des pieds de la pose précédente au-dessus du corps au sol. `hoplite.death_sheet_rows` recherche désormais une ligne transparente près de chaque séparation, au chargement de l'atlas. Les poses restent complètes, avec leur échelle de clip et leur ancrage au sol. Le correctif couvre les quatre habillages du gardien (Grèce, Bavière, New York et Hollywood), sans retoucher les PNG ni créer de texture pendant le rendu. Un test reproduit les débordements de deux rangées ; les captures GPU dédiées sont `output/hollywood-guardian-death-fixed-1.png` et `output/hollywood-guardian-death-fixed--1.png`.

Vérification : 30 tests gardien et Hollywood réussis (`output/guardian-death-gutter-tests.log`), puis 240 images GPU couvrant l'effondrement et le corps immobile dans les deux orientations, sans transfert de texture supplémentaire (`output/guardian-death-gutter-gpu.json`).

## Niveau 17 — Âge d'or, direction A retenue le 30 novembre 2026

Les sept emplacements de bâtiments du deuxième plan ont désormais sept façades différentes. Les trois originaux restent à leur première apparition ; leurs quatre répétitions sont remplacées par un magasin de musique, un cinéma Streamline à tour arrondie, un atelier de costumes et les bureaux de studio à horloge. La cour du portail, les supports, la parallaxe et les gabarits des emplacements sont conservés. Ressources et prompts : `assets/HOLLYWOOD-BUILDING-VARIANTS.md`.

Le boulevard utilise maintenant quatre compositions de palmiers distinctes : le duo initial, un palmier éventail, un dattier bas à couronne large et un groupe de trois troncs fins. Une composition différente équipe chacun des quatre panneaux du plan 0,48 ; leur cycle dépasse la portion visible du parcours, évitant une répétition du même modèle. Les jardinières ivoire/turquoise restent ancrées sur le socle continu, avec des largeurs et hauteurs adaptées à chaque silhouette. Les nouvelles ressources et les prompts exacts sont documentés dans `assets/HOLLYWOOD-PALM-VARIANTS.md`.

Le niveau 17 adopte la proposition `output/concepts/hollywood/level17-harmonies-v1/A-age-d-or-v1.png`. Un panorama propre au 17, au rapport 0,08, réunit un ciel bleu plus calme, des nuages pêche, des collines sauge et dorées, de petites villas et une enseigne Hollywood lointaine posée sur la colline. Le panorama précédent reste utilisé par le 18.

Le plan 0,48 comporte trois façades séparées : grand cinéma Art déco ivoire et turquoise, cinéma de style Spanish Colonial et cinéma Art déco plus bas. Leurs hauteurs de travail sont 880/740/660 pixels natifs ; trois compositions alternent leur ordre et leurs espacements, puis une quatrième dégage une cour devant le portail des studios. Les palmiers sont plus élancés, dans une jardinière fleurie. Le kiosque d'entrée et le portail final reprennent les mêmes matières et les stores bordeaux, sur le plan du terrain.

Les sept ressources `assets/hollywood-golden-*-v1.png` sont créées avec `image_gen` intégré depuis la proposition A. Les PNG antérieurs sont conservés. Fondations, silhouettes complètes et préchargement sont maintenus ; plateformes, ennemis, physique et tracé ne changent pas. Les niveaux 18–20 conservent leurs décors.

Vérifications : **13 tests ciblés réussis** (`output/hollywood-golden-age-tests.log`) ; **18 scènes GPU / 2 160 images**, dont les fosses et les retours sur les vingt niveaux, sans nouveau transfert après préchauffage (`output/hollywood-golden-age-gpu.log`). Les prompts exacts sont dans `assets/HOLLYWOOD-WORLD-PROMPTS.md`. La capture dédiée `output/hollywood-golden-age-in-game.png` permet de comparer le résultat réel à la maquette A.

Le panorama garde ses proportions 3:1 lors de sa préparation : les villas ne sont pas élargies et la largeur couvre tout le parcours. Un contrôle final du cadrage devant le grand cinéma et du portail (`output/hollywood-golden-age-final-shots.log`) confirme le rendu GPU sans transfert supplémentaire, avec captures réelles dédiées ; le test de préchargement aux deux extrémités repasse également (`output/hollywood-golden-age-final-art-test.log`).

### Socle continu du boulevard — 30 novembre 2026

À la demande de l'utilisateur, les quatre panneaux du deuxième plan du 17 partagent désormais une terrasse continue à la hauteur des pieds des bâtiments (930 pixels natifs), prolongée entre les façades par un muret bas à y=866, derrière les jardinières et les entrées. Une pierre ivoire prélevée sur le cinéma remplace leurs anciennes fondations sombres ; assises décalées, corniche commune, pilastres et grilles bronze alternent sans changer la hauteur des entrées. Les joints et la corniche continuent entre les panneaux, y compris dans la cour du portail. Cette continuité concerne uniquement le boulevard, au rapport de parallaxe 0,48 ; les supports séparés des autres niveaux sont conservés.

Pour compenser le paysage masqué par ce socle, le panorama est préparé en 3 900 × 1 300 puis recadré à partir de y=220 sur 1 080 pixels de haut. Les collines et l'enseigne remontent légèrement, sans déformation ni bord inférieur découvert. Le socle et ses détails sont entièrement assemblés au chargement.

Vérifications : 13 tests Hollywood réussis (`output/hollywood-continuous-plinth-tests.log`), puis nouvelle exécution du test de préchargement après l'ajout du muret (`output/hollywood-continuous-plinth-preload.log`). Quatre vues GPU réelles, dont deux raccords de panneaux et la cour du portail, totalisent 480 images sans nouveau transfert de texture (`output/hollywood-continuous-plinth-gpu.json`). Captures : `output/hollywood-continuous-plinth-*.png`. Ces vues protégées vérifient le rendu et ne constituent pas des essais d'équilibrage des combats.

## Correction des supports — 30 novembre 2026

Les socles contenus dans les images s'arrêtaient à la hauteur de la rue ; les fosses révélaient donc du ciel sous les bâtiments et les étais. `supported_sprite` prolonge maintenant les contacts opaques des pieds par des fondations texturées jusqu'au-dessous du champ. Les façades, jardinières, portails, pylônes et tréteaux conservent leurs points d'appui ; les vides entre leurs piliers restent ouverts. Les rochers et l'enseigne finale possèdent une masse rocheuse continue sous leur silhouette. Le petit repère Hollywood est intégré au paysage lointain, à la hauteur de sa colline.

Ces supports sont assemblés au chargement, dans la même image et avec la même parallaxe que chaque décor. Leur ajout conserve la hauteur d'origine du bâtiment et ne crée pas de bande opaque entre deux objets. Les parcours et collisions sont conservés.

Contrôle correctif : **13 tests ciblés réussis**, dont les appuis séparés et la continuité des rochers, et **18 scènes Direct3D 11 / 2 160 images sans nouveau transfert de texture**, avec six vues dédiées aux fosses des quatre niveaux. Les retours vers les vingt niveaux restent sans transfert supplémentaire. Rapports : `output/hollywood-foundation-tests.log`, `output/hollywood-foundations-gpu-final.log` et `output/hollywood-world-render-validation.json`. Captures de détail : `output/hollywood-foundation-*.png`. La régression de 869 tests décrite plus bas précède cette correction visuelle.

## État

Direction validée le 29 novembre 2026, intégration poursuivie le 30 novembre. Les niveaux 17–20 sont jouables localement ; le 16 mène à l'Atlas New York → Hollywood et le 20 termine la campagne. Les ressources et modifications locales antérieures sont conservées. Aucun commit ni publication GitHub.

La proposition d'origine et ses deux planches restent dans `HOLLYWOOD-PROPOSAL.md` et `output/concepts/hollywood/`. Le moteur utilise des ressources séparées issues de ces planches, pas leurs captures aplaties. Les prompts exacts, les premières versions et les corrections de transparence sont conservés dans `assets/HOLLYWOOD-WORLD-PROMPTS.md`.

## Parcours

| Niveau | Parcours | Longueur | Rencontres |
| --- | --- | ---: | ---: |
| 17 — Le Boulevard des Premières | Cinémas ivoire, marquises turquoise et laiton, palmiers, terrazzo étoilé ; vue sur les collines. | 12 800 | 13 |
| 18 — L'Envers des Décors | Rue western, façades méditerranéennes et studios ; étais et fondations apparents. | 14 400 | 16 |
| 19 — Sous les Projecteurs | Plateau intérieur, décors sur tréteaux, coursives et ouvertures sur les collines au couchant. | 13 600 | 19 |
| 20 — Le Dernier Plan | Montée des collines, accès techniques à l'enseigne, puis belvédère sur Los Angeles. | 14 400 | 22 |

Le 20 est horizontal, avec des sols montant de 620 à 420 et la caméra de terrasses existante. Les trois actes comportent sept franchissements et deux checkpoints. Une arrivée au sol dans les 160 dernières unités déclenche la victoire ; le dernier secteur est dégagé. L'enseigne et ses charpentes restent du décor. Le bilan final présente le voyage accompli, les médaillons, les éclats, le temps, les morts et le score cumulés. Le bonus n'est attribué qu'une fois.

Les rythmes diffèrent : longues marquises à hauteur constante au 17 ; praticables étendus et branches hautes au 18 ; registres hauts/bas au 19 ; courts changements de sol et passerelles de lancement au 20. Les grands vides disposent d'appuis d'approche, avec des fenêtres de départ échantillonnées d'au moins 32 unités. Deux checkpoints soutenus et un médaillon facultatif par niveau.

## Graphisme et rendu

Trois familles de plateformes en cinq longueurs natives : marquises laiton/turquoise, praticables en bois renforcé, passerelles ajourées bleu pétrole. Même épaisseur de collision de 32 unités. Les lames existantes sont attachées à la face porteuse et leurs collisions proviennent du composite opaque préparé au chargement. `CityPlatforms` est partagé avec New York via un paramètre de styles ; ses styles par défaut et son rendu antérieur sont conservés.

Panoramas à 0,08 ; parois de plateau à 0,24 ; façades et décors sur supports à 0,48 ; sols et structures proches du 20 à 1,00. Les grands objets et leurs fondations restent dans la même image et sur le même plan. Aucun bandeau opaque supplémentaire n'est ajouté au bas du décor. Les ouvertures du 19 sont découpées dans les panneaux de paroi ; le panorama lent reste derrière, à son propre rapport de parallaxe.

Les feuilles générées ont six objets d'emprises inégales : le chargement extrait les six grandes silhouettes complètes avant leur classement, plutôt que couper les façades en cellules égales. Cela préserve corniches, extrémités, étais et semelles. Les parois du plateau ont un raccord de 96 pixels précalculé. L'enseigne finale est unique ; son rocher continue derrière le terrain pour éviter une silhouette flottante. Le boulevard et les studios en montrent une petite version lointaine.

L'enseigne finale utilise `assets/hollywood-sign-v1.png`, une ressource autonome de 1 774 × 887 pixels, afin de conserver sa netteté au belvédère. Les groupes rocheux intermédiaires continuent eux aussi derrière le sol, plutôt que terminer leur silhouette au-dessus de la ville. Les médaillons des 18–19 sont placés sous la zone occupée par le HUD, sur leurs branches facultatives vérifiées.

Les gardes cascadeurs disposent de cinq feuilles Hollywood : marche/course 16 poses chacune, rotation/attaque 8 chacune, destruction 12. Armure bleu pétrole, bronze, bouclier évoquant les perforations d'une pellicule, lame de mêlée conservée. Les autres automates robotiques réutilisent leurs graphismes et leurs comportements actuels ; le scarabée reste volant, pas un véhicule à roues. Gyrosphères à 120 unités/s, poursuite limitée à l'écran du héros.

Les transformations, découpes, masques de lames, raccords, textes statiques, silhouettes et atlas sont préparés avant le jeu. Le chargement préchauffe les ressources Hollywood et le quatrième atlas de gardes. Le bezel automatique conserve le thème solaire pour les mondes 3–5.

## Campagne et parties

`campaign.py` expose vingt niveaux, en conservant les tours 4/12/16 ; le 20 est ajouté aux terrains en terrasses. Les profils 17–20 interpolent depuis New York jusqu'à la cible finale de `balance.py`, sans changer la physique, le coût du rayon ou celui du planage.

La transition du 16 utilise le trajet et le repère Hollywood déjà préparés. Joueur actif, codes, vies, score, énergie exacte et statistiques sont préservés. Les statistiques sont comptabilisées une seule fois à l'arrivée. Les quatre nouveaux noms, les annonces et la conclusion disposent de traductions dans les vingt langues.

Les bornes partagées étendent démarrage direct, LV/IN jusqu'à 20, sauvegardes et High Scores. L'indicateur de code reste au HUD, exclut la partie des High Scores et se conserve séparément pour chaque joueur. Mort et reprise restent au niveau courant et à son checkpoint ; le Game Over reste définitif. Le 20 cède la main à l'autre joueur s'il reste en course. Aucun nouveau format ni migration de tracés n'est ajouté.

Attract mode, contrôles, vibrations, sons positionnels, impacts solaires, réglages, bezels et F12 restent sur leurs systèmes existants. La sélection historique de démonstration 01–08 n'est pas élargie arbitrairement ; elle reste limitée aux menus de démarrage.

## Vérifications

```powershell
python -m jumpingjack --windowed --play --level 17
python -m jumpingjack --windowed --play --level 20
python tools/verify_hollywood.py
python tools/audit_balance.py output/hollywood-campaign-balance-validation.json
python tools/preview_hollywood_world.py --native-check
python tools/verify_hollywood.py --combat
python -m unittest discover -s tests -q
```

`tools/verify_hollywood.py` réutilise `audit_level`, `audit_balconies` et `Hero.update` au pas fixe : **25 franchissements, 116 plateformes, quatre médaillons et les supports de départ/reprise vérifiés sans planage ni énergie**. Le rapport est `output/hollywood-layout-validation.json`. Les 11 tests spécifiques couvrent la campagne, les profils, les codes, les traductions, les sauvegardes sur les vingt niveaux, la caméra du 20, les checkpoints, les morts, le hot seat et la conclusion.

`preview_hollywood_world.py` capture douze scènes en jeu, la conclusion et trois étapes du vrai trajet Atlas. Les scènes contrôlées utilisent une protection contre les ennemis, sans protection contre les chutes. Le rapport `output/hollywood-world-render-validation.json` sépare les mesures GPU des essais de combat. Les captures sont sous `output/hollywood-*.png`. Les retours de campagne réexercent tous les niveaux après préchargement.

Le premier pilote de combat borné, ennemis actifs et ressources finies, termine le **17 avec une mort** ; il épuise ses trois vies aux **18, 19 et 20**. Voir `output/hollywood-gameplay-validation.json` pour positions, ressources et causes. Il ne constitue ni une preuve d'impossibilité ni une validation d'équilibrage humain. Les parcours géométriques et les vues protégées ne remplacent pas ces combats. Le ressenti complet clavier/manette et le réglage fin des combinaisons restent à éprouver humainement.

Un second essai réutilise sans modification les commandes du pilote d'attract mode, notamment sa visée sur les collisions du rayon : `python tools/verify_hollywood.py --adaptive-combat`. Il termine le **18 avec une mort**, échoue au 17 et ne termine pas les 19–20. Le rapport séparé `output/hollywood-adaptive-gameplay-validation.json` conserve ces résultats ; aucun des deux essais n'utilise INVI, protection initiale ou ressources infinies. Les deux politiques montrent ainsi des réussites différentes, sans établir une progression humaine de difficulté.

La passe Direct3D 11 finale vérifie **1 440 images, douze scènes sans mort, zéro nouveau transfert de texture après préchauffage**, puis des retours vers les vingt niveaux. Le cache résident observé contient 4 798 textures, sous la limite actuelle de 6 144. Le contrôle du démarrage conserve le bezel solaire sur toutes les présentations et l'état de menu initial intact ; sa mesure temporelle a été prise pendant des tests concurrents et ne sert pas de comparaison de performance.

Régression finale : **869 tests réussis** (`output/hollywood-regression-final.log`). Les attentes d'ancienne fin au 16, de niveau 17 invalide et d'ancien atlas des fosses ont été actualisées. Les 54 tests ciblés de campagne et les 25 tests des corrections repassent également. L'audit courant des médaillons et plateformes est dans `output/hollywood-layout-validation.json`.

Mesure finale du démarrage, après la fin des tests concurrents : **35,65 s**, Direct3D 11, menu intact et exclusivement bezel solaire (`output/hollywood-startup-final.json`). Le profil isolé de la préparation graphique Hollywood prend environ **1,78 s** dans son contexte CPU (`output/hollywood-art-profile.log`) ; les étapes ne chargent et ne transforment rien pendant le jeu. Le rapport historique de 24 s appartient à un état antérieur du dépôt et ne sert pas de comparaison isolant ce changement.
