# Sobek — boss de Gizeh, niveau 04

## Version actuelle : vrai bouclier et plateformes à gauche

Les trois éclats apparaissent ensemble à un emplacement choisi uniformément au hasard parmi quatre sites : sol, plateforme basse, plateforme médiane et plateforme haute. Le choix est fait dès l'entrée dans l'arène, puis deux secondes après collecte complète du groupe précédent ; un même site peut être tiré plusieurs fois de suite. Le groupe reste fixe jusqu'à sa collecte. Chaque éclat rend 10 énergie sans score. Les positions restent à gauche, accessibles sans énergie ni planage. Les IDs déjà enregistrés pour le sol et le haut, les états de collecte et le générateur sauvegardé sont préservés, sans migration ni modification des fichiers de sauvegarde existants. Rendu et collecte utilisent les mêmes sites. Les anciennes règles d'alternance décrites plus bas sont historiques.

Contrôle de cette révision : 33 tests Sobek réussis, avec 48 groupes récupérés depuis zéro énergie, les quatre sites, le délai de 2 s et la séquence aléatoire identique après sauvegarde. Captures réelles contrôlées `output/sobek-shield/energy-site-0.png` à `energy-site-3.png` ; positions basse et médiane inspectées. Direct3D 11 : 720 images, zéro transfert de texture supplémentaire. Rapports : `output/sobek-random-shards-tests.log` et `output/sobek-random-shards-gpu.log`. Ce contrôle ne valide pas l'équilibrage humain du combat.

L'estrade dispose désormais d'une ressource dédiée : corniche retournée, extrémités chanfreinées et montants sculptés, frise du Nil et assises fermées. Voir [SOBEK-DAIS.md](SOBEK-DAIS.md) pour le prompt et la vérification GPU. Le gabarit et les collisions restent identiques.

Le contact mortel avec le corps de Sobek et ses boules de feu jouent l'animation existante de mort dans les flammes (chute, effondrement et extinction), avec le son `fire_death` et la séquence de reprise normale. Le crocodile conserve sa propre animation. Les protections temporaires et INVI restent applicables au contact du boss et à ses tirs.

Les boules de feu disposent de huit images illustrées orange/ambre, cœur incandescent et flammes tournoyantes, lues à 16 images/s. La ressource `sobek-fireballs-v1.png` est découpée et mise à l'échelle au chargement ; l'atlas résident est préchargé sur GPU. Aucun traitement d'image dans le dessin. Trajectoires, vitesses, cadence, collision balayée de rayon 5 et blocage par les plateformes restent inchangés. Le halo visuel est décoratif. Le type de données interne et la sauvegarde des projectiles restent identiques. Prompt : [SOBEK-FIREBALLS.md](SOBEK-FIREBALLS.md).

Chaque impact sur le héros ou une surface solide (sol, murs, dessus, dessous et côtés des plateformes, dalle de l'estrade) déclenche une explosion de feu de 0,5 s, en 12 images à 24 images/s. Le projectile disparaît à l'impact, y compris sur un héros protégé ; INVI et l'invulnérabilité empêchent toujours la perte de vie. L'effet continue pendant la mort et se fige en pause. Aucun dégât de zone ni changement des surfaces solides. L'expiration d'un projectile en plein vol ne produit pas de fausse explosion. Les effets sont transitoires, exclus des sauvegardes et recréés vides lors d'une restauration ou d'une reprise, sans fuite entre joueurs. Voir [SOBEK-FIRE-IMPACTS.md](SOBEK-FIRE-IMPACTS.md).

Le socle de l'estrade reste un décor en retrait, traversable au sol par le héros et le crocodile. Son dessus est maintenant une dalle normale de 32 unités à y=550, de x=680 à 1200 : on peut y atterrir, y sauter et en descendre avec Bas + Saut. La dalle laisse 68 unités libres jusqu'au sol y=650 ; le corps debout du héros (54 unités) et la charge du crocodile (62 unités) passent dessous. Les faces verticales et le dessous se comportent comme les autres plateformes. Le corps de Sobek en hauteur reste mortel au contact et ne peut toujours pas être blessé depuis le sol. Le crocodile patrouille entre x=124 et 1156, avec ses dimensions et sa charge normales, de sorte que son corps reste dans les bords intérieurs x=16 et 1264. Sa zone de patrouille n'est plus limitée à la gauche de l'estrade ; sa sauvegarde accepte les positions de droite.

Une vie perdue ne régénère plus Sobek : ses PV et sa phase sont conservés, indépendamment pour chaque joueur, y compris si la mort est sauvegardée avant la résurrection. La reprise réinitialise les tirs, le crocodile invoqué et les éclats, rétablit l'énergie du héros à 60 et garde le délai sûr d'introduction. Le boss déjà vaincu reste vaincu. Un redémarrage explicite du niveau ou une nouvelle partie crée un nouveau combat, à 12 PV.

Contrôle de ces deux corrections : 87 tests ciblés réussis, avec traversée du sol devant toute l'estrade dans les deux sens, patrouille complète et limites du crocodile, reprise d'une mort sauvegardée sans soin du boss, phase conservée et séparation hot seat. Les captures `frontage.png` et `after-respawn.png` sous `output/sobek-shield/` montrent le passage devant le socle et une reprise avec 4 PV restants. Vérification Direct3D 11 : 720 images sans transfert de texture supplémentaire. Rapports : `output/sobek-frontage-tests.log`, `output/sobek-frontage-gpu.log` et `output/sobek-frontage-geometry.log`.

La hitbox de contact suit désormais les pixels opaques de chaque pose et de chaque image de déplacement du bouclier, avec les espaces entre membres préservés. Les trois grands rectangles de tête/torse/queue ont été retirés. Les franges très transparentes et les petits pixels isolés sont ignorés ; un balayage du déplacement du héros empêche de traverser le boss entre deux pas de simulation. Le rayon se termine aussi sur la silhouette réellement rencontrée ; le contact le plus proche décide entre corps et bouclier, y compris depuis l'autre côté. Les deux bandes de tir, le point de dégât par rayon et les PV persistants entre vies restent inchangés.

La descente à travers l'estrade utilise la commande et l'état de plateforme ignorée existants ; les sauvegardes peuvent reprendre cette descente sans bloquer le héros ni soigner Sobek. Les captures `dais-top.png`, `dais-drop-start.png`, `dais-drop-finished.png` vérifient le rendu réel. Les images `contact-mask-guard_low.png` et `contact-mask-guard_high.png` sont des diagnostics superposés : rouge = contact mortel opaque, bleu = métal de parade. Ces couleurs ne figurent pas dans le jeu.

Vérification de la hitbox et de la dalle : 122 tests ciblés réussis, puis les 30 tests Sobek réexécutés après l'ajustement final des contours, tous réussis. Ils couvrent les zones transparentes près de la tête et au-delà de la queue, le balayage d'une chute rapide, la priorité corps/bouclier pour un tir venant de l'arrière, le saut réel du sol vers la dalle, un nouveau saut depuis celle-ci, la descente jusqu'au sol et la reprise d'une descente sauvegardée. L'audit physique confirme les trois plateformes de gauche et le dessus de l'estrade ; le contrôle Direct3D 11 reste à 720 images sans transfert de texture supplémentaire. Rapports : `output/sobek-hitbox-regression.log`, `output/sobek-hitbox-final-tests.log`, `output/sobek-hitbox-geometry.log`, `output/sobek-hitbox-gpu.log`.

Les trois plateformes sont maintenant accolées au mur gauche à x=16 (face intérieure de la collision du mur), de largeurs 360 / 300 / 240 du bas vers le haut, aux hauteurs y=525 / 385 / 245. Leur retrait de 60 unités sur le bord droit laisse le passage du héros pour les sauts successifs ; l'audit utilise la physique réelle et inclut le bref délai de direction nécessaire pour franchir un surplomb. Les éclats supérieurs sont recentrés à x=76 / 136 / 196 sur la troisième plateforme. Les positions des éclats au sol restent identiques. Aucun accès à droite n'est ajouté.

La croix de visée et les repères ajoutés aux tirs ont été supprimés ; le combat conserve ses poses et sa simulation. Le champ doré circulaire a été entièrement retiré. La protection est le bouclier métallique tenu par Sobek : six poses de combat combinent garde basse/haute et repos/tir/invocation. Huit images montrent son bras levant le bouclier ; leur lecture inverse donne l'abaissement. Les sources corrigées v3 ont exactement deux bras par pose : bouclier et sceptre. Les essais présentant un troisième bras ne sont pas utilisés.

Les collisions de parade et la terminaison du rayon utilisent les mêmes contours opaques du métal, préparés par image, que les poses dessinées. Le bouclier ne bloque pas un tir qui passe au-dessus de lui. Pendant le bref changement de garde, la protection se déplace avec le bouclier réel ; il n'existe plus de rectangle magique conservé à son ancien emplacement. Le déplacement dure environ 0,3 s et reste figé pendant un rayon engagé, pour éviter de modifier la parade sous un tir. La pose d'attaque attend ce mouvement, puis reprend normalement. Les commandes et capacités du héros restent intactes.

Atlas et contours sont préparés avant le jeu par `python tools/prepare_sobek_shield.py` et préchargés sur GPU. Modules : `sobek_shield.py` pour la sélection commune des images et les contours ; `sobek_art.py` pour leur dessin. Prompts et ressources finales : [SOBEK-SHIELD-PROMPTS.md](SOBEK-SHIELD-PROMPTS.md). Les captures actuelles sont sous `output/sobek-shield/` ; les dossiers précédents restent des états historiques.

Contrôles de cette version : 65 tests ciblés réussis, dont les masques de parade, les tirs haut/bas debout et accroupis, l'absence de parade au-dessus de Sobek, l'identité de l'image sélectionnée par le dessin et la collision, la reprise des minuteurs, les sauvegardes et le hot seat. L'audit physique confirme l'accès aux trois plateformes sans planage ni énergie. Le contrôle GPU couvre 720 images et les deux directions du mouvement du bouclier, sans nouveau transfert de texture. Les poses corrigées et les captures ont été inspectées visuellement pour l'anatomie ; les ressources v2 rejetées ne sont pas chargées.

Le replay de combat reste séparé dans `output/sobek-shield-gameplay-validation.json` : pilote non protégé, énergie initiale nulle, essais bornés aux cycles 1, 2 et 3. Ses échecs n'ont pas conduit à réduire les paramètres du boss ; l'audit de géométrie et les captures ne prouvent pas l'équilibrage humain de cette version.

### Voix de Sobek

Sobek parle à cinq moments, au centre, au volume des effets sonores :

| Réplique | Fichier | Déclencheur |
|---|---|---|
| Introduction | `sobek-voice-intro-v1.ogg` | Entrée dans l'arène (pas après une mort) |
| Fureur 60 % | `sobek-voice-fury60-v1.ogg` | Passage à 7 PV sur 12 : ses tirs accélèrent (×1,5) |
| Fureur 30 % | `sobek-voice-fury30-v1.ogg` | Passage à 3 PV sur 12 (×2) |
| Défaite | `sobek-voice-defeat-v1.ogg` | Dernier coup du héros |
| Victoire | `sobek-voice-victory-v1.ogg` | Game Over dans l'arène |

Une seule réplique à la fois : une nouvelle coupe la précédente. Une réplique attend pendant la pause et ses sous-menus, puis reprend. Pas de voix dans la démo de l'écran titre. Tous les boss parlent aux mêmes moments (voir `ARES-BOSS.md`, `docs/HADES-WORLD.md`, `LOHENGRIN-BOSS.md`, `M16-BOSS.md`, `docs/ZEUS-SECRET-BOSS.md` et `PYROCLASTE-BOSS.md`). Un boss peut dire le même enregistrement à deux moments (`SHARED_LINES`). Les autres boss restent muets tant que leurs fichiers `<boss>-voice-<réplique>-v1.ogg` n'existent pas et que leur clé manque à la liste `VOICED` de `jumpingjack/boss_voices.py`.

Les enregistrements bruts passent par `python tools/prepare_boss_voices.py sobek DOSSIER` : silences retirés au début et à la fin, -16 LUFS et pic réel sous -1,5 dBTP, fréquence et canaux de la source gardés (ici 48 kHz stéréo), Vorbis qualité 3. Total 1,15 Mo au lieu de 1,51 Mo ; chargés au démarrage en 0,25 s, 16 Mo en mémoire.

## Révision précédente — historique remplacé ci-dessus

## Gameplay révisé : estrade, deux lignes de tir et énergie alternée

À cette étape historique (0.6.0), la salle conservait le parcours et l’arrivée au sommet du 04, les 12 PV et la règle d’un point par rayon. Sobek était alors le seul boss intégré, avant l’intégration des quatre autres gardiens dans la 0.9.0.

Sobek se tient maintenant sur une estrade solide, de x=680 à 1200, sommet y=550, posée sur le sol y=650. Le contact avec son corps, sa tête ou sa queue est mortel, hors protection normale de reprise et INVI. Le décor de droite ne contient plus de plateforme ni d'éclat. Les atlas existants sont préparés à leur nouvelle échelle au chargement ; les pieds suivent le sommet visible de l'estrade.

Trois plateformes forment un escalier alterné sur la gauche :

| Rôle | Position et largeur | Centre du rayon debout / accroupi |
| --- | --- | --- |
| Tir bas | x=360, y=525, largeur 240 | y=471 / 497 |
| Tir haut | x=120, y=385, largeur 240 | y=331 / 357 |
| Énergie en hauteur | x=360, y=245, largeur 240 | y=191 / 217, au-dessus du boss |

Depuis le sol, le rayon est arrêté par l'estrade et ne blesse pas Sobek. Deux bandes de dégâts correspondent aux tirs des plateformes basses et hautes ; l'armure absorbe les tirs entre ces deux bandes. Aucun changement de commandes, de coût du rayon, de saut ou de planage.

La garde bloque toujours une des deux lignes, y compris pendant les tirs et les invocations. Un sceau doré indique la hauteur protégée. Toutes les 3,6 à 5,2 secondes, un choix pseudo-aléatoire prépare la garde suivante ; une annonce de 0,6 s précède son application. Une répétition consécutive est permise, puis le changement de hauteur est forcé pour éviter un blocage prolongé. La protection précédente reste active pendant l'annonce ; un rayon déjà engagé ne subit pas de changement de garde imprévisible. Les deux postures du héros sont couvertes par chaque garde. État de garde, compte à rebours et générateur aléatoire sont sauvegardés par joueur.

Les éclats reviennent **par groupes de trois**, soit un rayon d'énergie : d'abord au sol à gauche, puis sur la plateforme supérieure, puis au sol, etc. Le groupe suivant apparaît deux secondes après collecte complète du précédent. Un seul groupe est visible et collectable à la fois. Il reste sur place jusqu'à collecte ; aucun éclat ne disparaît sous le héros ni pendant une ascension. Chaque éclat rend toujours 10 énergie, sans score ni modification du compteur fini de la tour. La pause fige ces délais et la sauvegarde garde le groupe actif, les éclats déjà pris et l'attente de réapparition.

Les tirs annoncés et l'invocation d'un seul crocodile vivant restent en place. Le crocodile apparaît maintenant sur le sol de gauche, hors de la position du héros, et sa charge s'arrête avant l'estrade. Il se détruit au rayon, sans score. Les phases à 6 PV, la défaite, la porte, le bonus unique, l'Atlas, les reprises et les parcours hot seat sont conservés. Une mort remet le combat à neuf dans la salle avec l'énergie actuelle de reprise (60). Les sauvegardes des parcours sont conservées sur disque ; aucune migration de disposition ancienne n'est ajoutée.

Les horloges de cette rencontre restent normales aux cycles suivants ; projectiles à 340/374/408 unités/s puis plafond. PV, anticipations, garde et énergie ne sont pas multipliés. Les ennemis ordinaires hors arène ne changent pas.

### Vérification de cette révision

- Tests des deux lignes et des tirs debout/accroupis, sol et plateforme supérieure sans dégâts, garde permanente et différée pendant un rayon, séquence aléatoire reprise exactement, contact mortel et INVI, alternance des ressources, sauvegarde et hot seat.
- Audit utilisant Hero.update : les trois plateformes sont accessibles sans planage ni énergie ; les itinéraires d'énergie restent à gauche, hors des zones de contact du boss. Rapport `output/sobek-platforms-gameplay-validation.json`.
- Captures réelles contrôlées `output/sobek-platforms/`, rapport GPU `output/sobek-platforms-gpu-validation.json`. Contrôle Direct3D 11 : 720 images sans transfert de texture supplémentaire. Ces captures ne sont pas des essais de combat.
- Pilotes de combat sans protection et énergie initiale nulle : rapports séparés, incluant échecs et causes de mort. Les victoires de la première version ci-dessous ne valident pas ce nouveau combat. Le bilan du dernier essai figure dans le rapport de cette révision ; aucun taux de réussite humain n'est revendiqué.

Bilan de la révision : 69 tests ciblés de non-régression réussis, puis 21 tests Sobek réexécutés après finalisation des bandes de tir et de la validation des groupes d'éclats, tous réussis. Le pilote final atteint les trois plateformes mais épuise ses trois vies aux cycles 1, 2 et 3 (respectivement 89,05 / 70,33 / 108,50 s, meilleur reste de vie de Sobek 10 / 10 / 6 PV). Il part de zéro énergie et ne bénéficie d'aucune protection ; cela ne valide pas l'équilibrage humain de ce nouveau combat. Les versions intermédiaires sont conservées dans les rapports first/second/third de cette révision. Aucun paramètre n'a été réduit pour faire gagner ce pilote.

Test direct : `python tools/play_sobek.py`, ou `--cycle 2` / `--cycle 3`. Paramètres, scores et sauvegardes temporaires, sans toucher les fichiers de partie courants.

## Première version — historique, gameplay remplacé ci-dessus


Intégration locale initiale autorisée le 30 novembre 2026 à partir des deux maquettes de `output/concepts/bosses/`, alors en version 0.6.0. Cette section décrit l’état historique ; la version 0.9.0 inclut les cinq boss et sa publication GitHub a été demandée.

## Accès et combat

L'ascension, les plateformes, les ennemis, les accessoires détruits, le médaillon et les checkpoints du 04 sont conservés. Atterrir au sommet ouvre maintenant une salle fixe de 1280 × 720, sans bonus ni écran de victoire intermédiaire. Caméra fixe, sol à y=650, deux plateformes de chaque côté (y=525 et 395, largeurs 240 et 180). Les supports peints sont décoratifs ; seules les dalles sont solides. Le dais et le corps de Sobek sont en retrait, sans contact létal ni mur qui enfermerait le héros.

Sobek possède 12 PV. Un rayon horizontal peut toucher ses jambes depuis le sol ; les plateformes ouvrent les autres hauteurs. Un même tir ne retire jamais plusieurs PV, même si sa durée traverse la fin d'une parade ou un changement de phase. La garde basse protège les jambes et la garde haute le torse, après 0,4 s d'annonce ; leurs zones non couvertes restent vulnérables. Le rayon est absorbé sur Sobek ou sa garde, sans renvoi ; un crocodile placé devant ce contact peut encore être détruit. Les ennemis ordinaires hors arène conservent le rayon traversant actuel.

Les mâchoires annoncent le tir pendant 0,85 s ; la visée suit le héros pendant les 0,5 premières secondes puis se verrouille sur un repère visible. Deux projectiles successifs, puis trois après 6 PV, espacés de 0,4 s. Vitesse de base 340 unités/s. La récupération dure 1,2 s. Les collisions des projectiles réutilisent le balayage relatif de LaserBolt.

Invocation disponible toutes les 12 s de temps actif, avec un seul crocodile vivant. Le portail latéral est annoncé pendant 1,8 s et l'apparition reste suspendue si le héros se trouve à moins de 245 unités. Le crocodile réutilise ses sprites, sa charge et sa mort actuels, avec une alerte dédiée de 0,35 s. Aucun score n'est donné pour ses destructions.

Six éclats au sol, +10 énergie chacun, réapparition individuelle 2 s après collecte. Leur horloge est arrêtée en pause. Aucun score ni incrément du compteur fini des 96 éclats de la tour. Énergie, coût du rayon, planage et commandes inchangés. Un tir paré consomme son énergie normalement. Le combat ne dépend pas d'une réserve finie.

À 6 PV : transition sans tir dangereux, puis salves de trois. À zéro : tirs et minion disparaissent immédiatement, Sobek s'agenouille, la salle devient sûre, la porte s'ouvre en douze images préparées, bruitage de défaite puis bilan après 3 s. Le bonus normal du niveau 04 est attribué une seule fois ; il n'y a pas de second bonus renouvelable. Continuer ouvre l'Atlas vers Athènes.

## Vie, sauvegarde et cycles

La salle constitue la reprise du 04 : après une mort, une nouvelle tentative remet Sobek à 12 PV, retire minion et tirs, rétablit les six éclats et l'énergie de reprise actuelle de 60. L'ascension n'est pas rejouée. Les états du parcours restent conservés. L'introduction de 2,4 s se passe par une action du joueur ; aucun tir dangereux pendant cette introduction. Le Game Over reste définitif.

L'état facultatif `sobek` est séparé des ennemis ordinaires et enregistré par parcours : PV, phase, action, minuteurs, visée, projectiles, minion, éclats, état du tir déjà pris en compte et récompense. Les références de plateformes traversantes sont résolues dans l'arène. Les sauvegardes actuelles sans cet état continuent à représenter le parcours de tour inchangé ; aucune nouvelle migration de disposition ou réécriture des sauvegardes n'est ajoutée. Les deux parcours du hot seat restent indépendants, y compris une mort en attente de résurrection.

Exception de cycle validée : horloges de Sobek et de son invocation à rythme normal. PV et fenêtres identiques ; vitesse des projectiles à 340, 374 puis 408 unités/s, plafonnée à partir du cycle 3. La règle générale ×cycle des ennemis hors arène et l'exception des piqués de vautours restent intactes. INVI protège des tirs et du minion ; il n'achève pas Sobek. Les exclusions des High Scores restent celles des codes actuels.

## Ressources et rendu

- `sobek-poses-source-v1.png` : six poses à fond transparent, générées avec image_gen intégré depuis la planche validée.
- `sobek-atlas-left-v1.png`, `sobek-atlas-right-v1.png` : 36 images par orientation préparées par `python tools/prepare_sobek.py`, pivots de pieds fixes, respiration discrète précalculée, six poses de combat et de défaite. Ce sont des animations à poses clés, pas une animation articulée continue.
- `sobek-arena-source-v1.png` et `sobek-arena-v1.png` : salle du 04 adaptée, sol réaligné sur la collision ; aucune parallaxe artificielle avec caméra fixe.
- `sobek-console-v1.png` : consoles peintes pierre/or/turquoise. Préparation et mise à l'échelle au chargement.
- `sobek-door-source-v1.png`, `sobek-door-atlas-v1.png` : portail fermé et ouvert, feuilles coulissantes préparées avant le jeu.
- `sobek-effects-v1.png` : projectile, repère de visée et sceau d'apparition préparés hors rendu.
- Huit sons stéréo `assets/audio/sobek-*-v1.wav`, synthèse originale préparée hors jeu ; lecture via l'audio positionnel existant. Les sons du crocodile, rayon, collecte et victoire sont conservés.

Tous les atlas, miroirs, effets, consoles, barres de vie et libellés de rencontre sont préparés et préchargés avant utilisation. Pas de transformation d'image dans les fonctions de dessin. Les trois annonces sont traduites dans les vingt langues actuelles via sobek_catalog.py.

Modules : sobek.py (simulation et données), sobek_game.py (entrée, reprise, physique et combat), sobek_art.py (dessin). Raccords limités dans main.py, savegame.py et localization.py. Les fichiers d'énergie, le rayon et les modules d'ennemis ordinaires gardent leurs règles.

## Essais

`python tools/play_sobek.py` ouvre directement une partie de test sans code de protection, avec paramètres, sauvegardes et scores temporaires. `--cycle 2` ou `--cycle 3` permet les autres cadences. Les commandes et la pause sont celles du jeu. Quitter ferme cette session de test ; ses sauvegardes temporaires ne servent pas à poursuivre la campagne.

`python tools/verify_sobek.py` sépare l'audit géométrique du pilote de combat. Les cinq surfaces sont atteignables avec Hero.update, sans énergie ni planage. Les six sources d'énergie reposent sur le sol continu. Rapport : `output/sobek-gameplay-validation.json`.

Le pilote initial perdait ses trois vies sur les salves ; ses observations restent dans `output/sobek-gameplay-initial-validation.json`. La stratégie corrigée quitte la visée après verrouillage et termine les cycles 1, 2 et 3 en environ 38–40 s, avec trois vies, zéro mort et énergie initiale nulle, sans INVI. Les paramètres du boss n'ont pas été réduits pour obtenir ce résultat. Ces essais bornés démontrent une solution pour ce pilote, pas un taux de réussite humain ; le ressenti clavier/manette reste à vérifier par le joueur.

`python tools/verify_sobek.py --gpu` produit les captures réelles de `output/sobek/` et `output/sobek-gpu-validation.json`. Le contrôle des poses est distinct des combats. Les maquettes demeurent sous `output/concepts/bosses/`.

Les résultats de tests sont conservés dans `output/sobek-regression-tests.log`, `output/sobek-full-tests.log` et les contrôles finaux ciblés. Ne pas confondre les 85 tests ciblés initiaux avec la suite complète.

Résultat final : 78 tests ciblés réussis, puis 56 tests de correction/localisation/ombres/score/Sobek réussis (ensembles partiellement communs). La suite complète a exécuté 935 tests : deux attentes obsolètes ont été identifiées, puis corrigées et revérifiées dans ces contrôles ciblés. Elle n'a pas été relancée intégralement après ces corrections. Aucun changement de comportement des ombres n'a été fait pour satisfaire l'ancien test.

Le contrôle GPU final Direct3D 11 couvre 720 images sans transfert de texture supplémentaire, plus huit captures réelles : six poses, invocation avec crocodile existant, et contact du rayon. Le portail ouvert, les consoles peintes et l'ancrage des poses au sol ont été inspectés visuellement. Les textures ne sont pas transformées pendant le rendu. Prompts des quatre ressources générées : [SOBEK-PROMPTS.md](SOBEK-PROMPTS.md).
