# Équilibrage de la campagne

## Zeus — boss secret de l’Olympe

15 PV, un point par rayon valide ; gardes haute/basse et trois plateformes
d’Arès, éclats renouvelables (30 énergie par groupe, coût du rayon 30).
Annonce 1,25 s, suivi 0,5 s puis verrouillage 0,75 s vers le haut du corps,
deux éclairs à 0,4 s d’intervalle puis trois à 7 PV ; récupération 1,65 s,
repos 0,9 s. Un guerrier squelette invoqué maximum, annonce 1,8 s et intervalle
12 s. Les PV restent acquis entre les vies. Aucun multiplicateur des PV,
délais ou ressources ; éclairs 340/374/408 unités/s puis plafond.
La victoire donne une vie et restaure l’Olympe, sans terminer le 08 ni
attribuer son bonus. [Règles et portée des vérifications](ZEUS-SECRET-BOSS.md).

## Niveau 08 — accès à l’Olympe

Deux passerelles facultatives sont ajoutées au-dessus du parcours, à
`(10080,100,180)` et `(10440,0,240)` (x, hauteur, largeur). La montée part de
la passerelle existante `(9760,150,180)`. Les sauts sont vérifiés avec la
physique réelle, sans planage ; la passerelle supérieure se situe sur le
palier où la caméra verticale vise −180. Le saut suivant atteint environ
−198 en coordonnées du monde, soit des pieds 18 unités au-dessus de l’écran
(le bas de la cellule du sprite reste lui aussi entièrement hors écran).
Le parcours ordinaire reste franchissable sous cette branche. Les 84 éclats,
leurs indices, les ennemis et les checkpoints restent inchangés. Les deux
passerelles sont ajoutées après les supports existants ; aucune migration de
sauvegarde. Un saut vivant entièrement hors écran au-dessus de la passerelle
supérieure mène désormais à l’Olympe. Après le retour, cette passerelle est
retirée pour fermer l’accès pendant la visite courante du 08.

La prévisualisation `tools/preview_bavaria_world.py --acropolis-ascent`
rejoue les sauts et le scrolling sur GPU, avec protection contre les ennemis.
Elle vérifie la géométrie et l’image, pas l’équilibrage du combat.

L’Olympe contient trois médaillons facultatifs sur des ascensions de quatre
sauts, 24 guerriers squelettes et trois gyrosphères. Six fosses, aucun pylône,
104 éclats finis (1 040 énergie), coût du rayon inchangé à 30. Sauts et
médaillons accessibles sans planage ni énergie ; les ennemis peuvent être
évités. Le profil du 08 et les règles de cycle ordinaires restent appliqués.
Une chute vivante ou la sortie ramènent au 08 et ferment le détour ; une mort
par ennemi reprend au début du secret, avec progrès conservés entre les vies.
Un pilote distinct avec ennemis actifs, sans protection ni énergie initiale,
a parcouru la route principale sans mort ; il ne valide pas les détours de
médaillons ni tous les cycles. [Règles et limites](SECRET-OLYMPUS.md).

## Pyroclaste — fin du niveau 20

15 PV, un point par rayon ; gardes haute/basse par les avant-bras, mêmes plateformes et ressources renouvelables que les autres boss. Souffle annoncé pendant 2 s, verrouillage 0,95 s avant émission, durée 1,45 s, portée 1024 et front à 950 unités/s. Deux scorpions robots maximum, charge 1,1 s / recharge 2,8 s ; invocation annoncée 2 s et répétée toutes les 10 / 8,5 s selon la phase. PV conservés entre vies ; aucune multiplication des paramètres de cette arène aux cycles suivants. Les contrôles de géométrie et les pilotes non protégés sont séparés. [Règles, ressources et limites des vérifications](../assets/PYROCLASTE-BOSS.md).

## Arès — fin du niveau 08

Direction approuvée : Le Stratège de bronze. Le combat reprend les règles actuelles de Sobek : arène fixe, trois plateformes à gauche, deux lignes de tir parées par le bouclier physique, 12 PV et un seul PV retiré par rayon. Éclats renouvelables par groupes de trois sur quatre sites aléatoires, délai 2 s après collecte complète, +30 énergie par groupe pour un rayon de coût 30. Accès possible sans énergie ni planage. PV et phase conservés entre vies, dangers réinitialisés à la reprise et énergie 60 ; redémarrage explicite du 08 distinct d'une reprise de vie.

Un hoplite grec existant remplace le crocodile : alerte 0,35 s, vitesse du profil 08, patrouille sur tout le sol devant l'estrade et destruction au rayon sans score. Mort par épée pour son contact ; brûlure et son utilisateur pour les boules de feu et le contact avec le dieu. Aux cycles suivants, PV, récupération, délais et minion inchangés ; projectiles 340/374/408 unités/s puis plafond. La victoire, son bonus unique et le voyage 08→09 attendent la défaite du boss. État de sauvegarde facultatif `ares`, séparé de Sobek et indépendant par joueur. Détails et limites des contrôles : [assets/ARES-BOSS.md](../assets/ARES-BOSS.md).

## Sobek — fin du niveau 04

Le héros et le crocodile circulent sur toute la largeur du sol, devant le socle de l'estrade, qui reste en retrait. Son dessus est une dalle normale de 32 unités à y=550, accessible au saut et à la descente Bas + Saut ; elle laisse le passage libre au sol. La hitbox de Sobek et l'arrêt du rayon suivent ses silhouettes opaques par pose, avec balayage pour les déplacements rapides. Les limites de patrouille du crocodile sont x=124 et 1156. Les PV et la phase de Sobek ne sont plus réinitialisés à la mort du héros ; la reprise conserve ces dégâts, y compris après sauvegarde et en hot seat. Les projectiles et l'invocation repartent dans un état sûr, avec l'énergie de reprise habituelle du héros.

Sobek est sur une estrade : aucun dégât depuis le sol, contact mortel, deux plateformes de tir à gauche et une troisième au-dessus de sa tête. Les trois plateformes partagent maintenant leur bord gauche contre le mur (x=16) et leurs largeurs sont 360 / 300 / 240 ; les sauts sous leurs surplombs sont audités avec la physique réelle. Le bouclier métallique tenu par Sobek protège les tirs hauts ou bas, debout comme accroupi, avec un choix pseudo-aléatoire annoncé. Ses collisions suivent les contours opaques de chaque pose et les huit images de déplacement du bras ; le champ circulaire a été supprimé. Les groupes de trois éclats apparaissent au hasard au sol ou sur une des trois plateformes de gauche, dès le début puis deux secondes après collecte complète ; le groupe reste fixe jusque-là, sans source à droite. Les coûts et la physique du héros restent inchangés.

L'ascension égyptienne est conservée et mène maintenant à une arène fixe. Sobek a 12 PV, un rayon valide retire un seul PV ; parades haute/basse, tirs à visée annoncée, un crocodile invoqué maximum. Quatre sites possibles accueillent un seul groupe de trois éclats à la fois, chacun rendant 10 énergie ; un nouveau site est choisi uniformément au hasard après 2 s suivant la collecte complète, sans score ; les ressources finies du parcours restent inchangées. Coût du rayon, énergie maximale, physique et commandes du héros inchangés. Reprise dans la salle après mort, état exact sauvegardé séparément par joueur.

Exception explicite pour cette rencontre : boss et crocodile invoqué à temps normal, anticipation du crocodile 0,35 s ; projectiles à 340/374/408 unités/s aux cycles 1/2/3 puis plafond. PV, récupération d'énergie et annonces ne sont pas multipliés. Les règles ×cycle hors arène restent intactes. Détails et vérifications : [assets/SOBEK-BOSS.md](../assets/SOBEK-BOSS.md). Les paramètres ci-dessous restent ceux des ennemis ordinaires.

## Cycles successifs

Les profils ci-dessous décrivent le cycle 1. Après chaque niveau 20 terminé, le cycle augmente d'une unité et les niveaux 01–20 sont rejoués avec un temps de simulation des ennemis vivants et de leurs tirs multiplié par le numéro de cycle : ×2, ×3, etc. Le piqué des vautours fait exception et conserve sa vitesse et sa durée normales à tous les cycles ; leurs autres phases restent accélérées. Les profils ne sont pas multipliés en place ; rechargements et morts ne cumulent donc pas accidentellement les facteurs. Le héros, ses ressources et la géométrie restent à vitesse normale. Le chronomètre et les animations de mort restent également à leur rythme initial. Voir `CAMPAIGN-CYCLES.md`.

## Extension Hollywood — 30 novembre 2026

Les vingt niveaux sont maintenant jouables. Les profils 17–20 rejoignent progressivement la cible finale déjà réservée, sans modifier la physique, les coûts ou les réglages 01–16. Poursuite : 344/348/351/355 ; alerte aérienne : 0,31/0,30/0,29/0,28 s ; charge scorpion : 0,60/0,585/0,565/0,55 s ; recharge : 1,06/1,025/0,99/0,95 s ; course du garde : 528/535/543/550 ; alerte : 0,21/0,20/0,19/0,18 s. Les autres paramètres rejoignent également la cible complète du 20 dans `balance.py`.

Hollywood comporte 13/16/19/22 rencontres après l'ajout demandé de 1/2/3/4 gyrosphères supplémentaires aux niveaux 17–20 (totaux : 1/2/7/6 gyrosphères). Elles sont espacées entre les sections, sans modifier leur vitesse de 120 unités/s ni leur activation limitée à l'écran du héros. Les nouveaux points d'apparition sont dégagés des plateformes, éloignés des départs/checkpoints et du belvédère final. Les ressources restent à 75/86/81/83 éclats et les plateformes à lames à 5/7/8/8. Les 25 franchissements et 116 plateformes, les quatre médaillons et les supports de départ/checkpoint sont vérifiés avec `Hero.update`, sans planage ni énergie ; les fenêtres de départ échantillonnées des franchissements atteignent au moins 32 unités. Rapport : `output/hollywood-layout-validation.json`. L'audit global des vingt niveaux est conservé séparément dans `output/hollywood-campaign-balance-validation.json` et précède cet ajout d'ennemis.

Le pilote de combat borné initial terminait le 17 avec une mort, mais épuisait ses vies aux 18–20 (`output/hollywood-gameplay-validation.json`). Après l'ajout des gyrosphères, le pilote adaptatif termine le 18 avec une mort et épuise ses vies aux 17, 19 et 20 (`output/hollywood-adaptive-gameplay-validation.json`). Les 24 tests Hollywood/gyrosphères passent et l'audit physique conserve ses 25 franchissements et 116 passerelles vérifiés (`output/hollywood-extra-gyrospheres-audit.log`). Ces essais de combat restent distincts de l'audit sans ennemis et des captures GPU protégées ; ils ne prouvent pas l'équilibrage humain des combats. Voir `HOLLYWOOD-WORLD.md`. Les sections qui suivent conservent l'historique des étapes précédentes et de leur marge alors réservée.

Objectif : un jeu exigeant, avec cinq mondes de quatre niveaux. Les niveaux 01 à 16 constituent les quatre premiers mondes ; Hollywood prolonge leur difficulté aux niveaux 17–20 et le 20 termine la campagne.

## Progression appliquée

Les rencontres utilisent désormais un profil par niveau, défini dans `balance.py`. Avant cette passe, les vitesses de poursuite et les délais d'attaque étaient les mêmes dans toute la campagne. Les profils sont réappliqués à la création du niveau, au chargement et à la réapparition.

| Niveau | Rôle | Scarabée : poursuite (unités/s) | Gardien volant : préparation (s) | Scorpion : charge / recharge (s) | Hoplite : course / alerte (unités/s, s) |
| --- | --- | ---: | ---: | ---: | ---: |
| 01 | Lecture des attaques, sauts et premières combinaisons | 280 | 0,52 | — | — |
| 02 | Traversée du Nil, dunes et menaces aériennes plus nombreuses | 285 | 0,50 | — | — |
| 03 | Lignes de tir, plafonds, flammes et plateformes d'approche | 290 | — | 0,94 / 1,90 | — |
| 04 | Épreuve d'ascension du premier monde | 295 | — | 0,90 / 1,85 | — |
| 05 | Introduction de la poursuite des hoplites, sans remise à zéro de la pression | 300 | 0,44 | — | 430 / 0,38 |
| 06 | Combinaisons de poursuites, tirs et fosses | 303 | 0,43 | 0,84 / 1,65 | 445 / 0,35 |
| 07 | Lecture des trajectoires dans les galeries | 307 | — | 0,81 / 1,55 | 455 / 0,32 |
| 08 | Synthèse du deuxième monde, terrain ascendant et fin plus surveillée | 310 | 0,40 | 0,78 / 1,50 | 465 / 0,30 |
| 09 | Approche alpine, clairières et franchissements | 314 | 0,39 | — | — |
| 10 | Terrasses, remparts et entrée du château | 318 | 0,38 | 0,74 / 1,40 | 478 / 0,28 |
| 11 | Galeries royales, tirs et changements de hauteur | 321 | — | 0,72 / 1,35 | 484 / 0,27 |
| 12 | Ascension intérieure de la tour du château | 325 | — | 0,70 / 1,30 | — |
| 13 | Quais ouverts, franchissements et attaques aériennes | 329 | 0,35 | 0,68 / 1,25 | — |
| 14 | Rues sous les rails, gardiens et lignes de tir | 333 | 0,34 | 0,66 / 1,20 | 505 / 0,24 |
| 15 | Entrée du gratte-ciel et galeries du hall | 336 | — | 0,64 / 1,15 | 512 / 0,23 |
| 16 | Ascension de la charpente et couronne de Manhattan | 340 | — | 0,62 / 1,10 | — |

Les crocodiles préviennent pendant 0,24 s au niveau 01, puis 0,20 s au niveau 02. Leur charge conserve sa vitesse. Les animations de préparation suivent les nouveaux délais, y compris les poses d'alerte et la lumière du canon.

Dans le niveau 08, la deuxième patrouille de scorpion peut avancer jusqu'à x=11900 et le dernier hoplite patrouille dès x=13000. Les effectifs et les positions initiales sont conservés ; les limites élargies prolongent la pression dans les dernières sections.

## Marge pour les mondes 4 et 5

Les cibles des niveaux 12, 16 et 20 sont désormais appliquées. Les apparences bavaroises, new-yorkaises et hollywoodiennes réutilisent les comportements existants, sans modifier la physique du héros.

| Fin du monde | Niveau prévu | Scarabée (unités/s) | Alerte aérienne (s) | Charge / recharge scorpion (s) | Course / alerte hoplite (unités/s, s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 12 | 325 | 0,36 | 0,70 / 1,30 | 490 / 0,26 |
| 4 | 16 | 340 | 0,32 | 0,62 / 1,10 | 520 / 0,22 |
| 5 | 20 | 355 | 0,28 | 0,55 / 0,95 | 550 / 0,18 |

## Exigence et ressources

Le héros conserve sa vitesse, son saut, son inertie, son planage et ses collisions. Le départ reste à trois vies, une mort consomme une vie et le Game Over termine la partie. Les médaillons gardent leur rôle de récompense facultative. Le rayon coûte toujours 30 points d'énergie, un éclat en rend 10 et le planage coûte 4 points par seconde. Les Gyrosphères conservent leur vitesse de 120 unités/s.

Le budget théorique de rayons, en collectant tous les éclats et en ignorant les pertes par saturation ou le planage, est de 19, 26, 28, 34, 25, 32, 36 et 30 pour les niveaux 01 à 08 ; les niveaux 09 à 12 ajoutent respectivement 25, 30, 33 et 38 après réagencement des passerelles. Ce plafond n'est pas une dotation réelle : la collecte facultative et les choix d'itinéraire restent nécessaires. Un seul rayon peut détruire plusieurs ennemis ; esquiver reste possible.

Les tracés New York ajoutent 77, 81, 84 et 123 éclats, soit des plafonds théoriques de 27, 29, 30 et 43 rayons. La passerelle devant la nouvelle porte de fin du 14 a été retirée avec ses deux éclats ; le médaillon et les autres accès sont conservés. Ils comprennent respectivement 11, 14, 16 et 18 ennemis. Les plateformes dangereuses passent de 1 à 2 puis 3 sur les parcours horizontaux ; la tour possède 14 branches à lames, avec une route principale vérifiée sans contact avec celles-ci.

Les profils ne sont pas sérialisés dans les sauvegardes : une partie reprend le réglage courant de son niveau sans perdre ses ennemis détruits ni sa progression. Les géométries 01–07 sont conservées ; les niveaux 08–16 utilisent leurs nouveaux agencements. Les anciennes sauvegardes de développement ont été supprimées à la demande de l’utilisateur et aucune compatibilité supplémentaire des tracés n’est introduite.

## Vérification

`python tools/audit_balance.py` produit `output/balance-after.json` avec les itinéraires des franchissements et les fenêtres d'impulsion échantillonnées. L'audit utilise `Hero.update` au pas fixe du jeu, avec course d'élan, collisions, plafond et lames. Il inclut les plateformes d'approche et les descentes depuis une plateforme qui chevauche le sol suivant. Le dessus d'une plateforme à lames est praticable ; son dessous reste mortel.

Les 47 franchissements horizontaux ont un itinéraire vérifié sans planage ni dépense d'énergie. Les huit médaillons ont un accès vérifié avec le saut normal. Les entrées de niveau et les quinze reprises d'obélisque reposent sur un support. Le test en jeu contrôle aussi la première seconde après chaque réapparition. `python tools/verify_tower.py` vérifie séparément les 96 étapes de l'ascension.

Ces simulations valident la géométrie et les règles de rencontre. Elles ne mesurent pas un taux de réussite humain et ne prouvent pas qu'une trajectoire évite tous les ennemis mobiles. Les morts de l'attract mode ne servent donc pas de mesure de la difficulté humaine. Les tests des combats, sauvegardes, sons, contrôles et modes de jeu complètent ces vérifications.

## Contrôles du monde 3

`python tools/verify_bavaria.py` vérifie désormais les 27 franchissements des niveaux 08–11, leurs 122 passerelles, cinq médaillons, les reprises et les 96 étapes de la tour 12 sans planage ni téléportation. Le 08 conserve sa place de conclusion grecque ; le 09 ouvre le monde bavarois par des passages larges, le 10 ajoute les terrasses montantes et davantage d’ennemis, le 11 augmente les coupures et les détours sous plafond, puis le 12 augmente la hauteur des sauts entre les tiers de son ascension. Les profils de combat ne changent pas et gardent une marge pour New York et Hollywood. Les géométries 01–07 restent intactes.

`python tools/preview_bavaria_world.py --native-check --video` produit une vidéo des cinq niveaux réagencés et un rapport GPU : 2 340 images sans mort ni nouveau transfert de texture. Ces prises utilisent une protection contre les ennemis et ne constituent pas des traversées complètes. Le replay de combat borné termine le 09 sans mort ; ses échecs aux 08 et 10–12 sont documentés dans `BAVARIA-WORLD.md`. L’équilibrage humain de ces combats reste à éprouver.

## Contrôles du monde 4

La révision des lames porte leur présence à 5, 7, 9 puis 18 passerelles aux
niveaux 13–16, tout en conservant les rangées recentrées avec une lame de moins.
Les nouveaux pièges se trouvent sur les passerelles hautes et les branches
latérales de la tour ; les balcons à canons et les paliers principaux du 16
restent dégagés. La collision suit désormais le contour opaque des images,
préparé au chargement, au lieu d'un triangle idéal. L'audit
`output/city-spikes-campaign-balance.json` valide les 87 franchissements,
les 16 médaillons et les supports de reprise. Les tests du monde 4 valident
également ses 96 étapes verticales avec les nouveaux pièges. Les profils
d'ennemis et les ressources réservées à Hollywood restent inchangés.

`python tools/verify_new_york.py` valide vingt franchissements horizontaux, quatre médaillons, les supports de reprise et les 96 étapes du 16 sans énergie ni planage. L'audit de campagne à seize niveaux, conservé dans `output/new-york-campaign-balance-validation.json`, valide 87 franchissements et les seize médaillons.

Lors du réagencement des passerelles, le pilote borné avec ennemis actifs et ressources finies terminait le 15 sans mort (trois vies, 70 unités d’énergie restantes), épuisait ses trois vies aux 13 et 14 et ne terminait pas le 16. Ce rapport, conservé dans `output/new-york-gameplay-validation.json`, précède le déplacement de la porte à la fin du 14 ; il ne valide pas cette nouvelle entrée. Les vingt franchissements, les 90 passerelles horizontales et l’ascension complète sont vérifiés séparément avec la physique réelle. La scène d’entrée et son raccord au 15 ont leur propre contrôle GPU. Le ressenti des combats reste à éprouver manette en main.


## Lohengrin — boss du monde 3

Le sommet du 12 donne accès à une arène fixe, avec les trois plateformes de
boss à gauche. Lohengrin possède 12 PV ; chaque rayon enlève un seul point,
uniquement sur la ligne de tir non protégée par son bouclier physique.
Le contact avec son corps reste mortel. Il ne tire jamais.

Premier réglage : attente de 4 s après l’introduction, préparation lumineuse
de l’épée pendant 2 s, puis invocation ; délai après apparition de 8 s, ramené
à 6,5 s sous 6 PV. Les pauses de changement de garde peuvent allonger ce délai.
Un chevalier et un vautour au maximum sont présents simultanément, sans
remplacement avant la fin de leur animation de destruction. Les types
alternent quand les deux emplacements sont libres. Une zone d’arrivée occupée
retarde l’apparition. Le vautour attend au moins 1,2 s après sa création, annonce
son piqué pendant 0,70 s et garde la vitesse normale de 780 unités/s. Son délai
de réarmement est de 4,5 s. Le chevalier conserve le profil 12, avec 0,35 s d’alerte.

Les trois éclats valent 30 unités au total, soit un rayon. Après collecte de
l’ensemble, ils réapparaissent au bout de 2 s sur l’un des quatre sites aléatoires
(sol ou trois plateformes). Les accès sont possibles sans planage ; partir
avec zéro énergie ne bloque pas le combat. Une vie perdue conserve les PV et
la phase du boss, retire ses invocations et restitue 60 unités d’énergie.
Les paramètres du boss et de ses invocations restent constants aux cycles
suivants ; aucune multiplication générale de cadence, d’effectif ou de vitesse.

`python tools/verify_lohengrin.py --combat` sépare l’audit de géométrie des essais
avec ennemis actifs et sans code. Le premier essai a terminé les cycles 1, 2 et 3
avec respectivement 2, 2 et 1 morts, en partant avec zéro énergie. Les résultats
finaux après correction des parades figurent dans
`output/lohengrin/gameplay-validation.json`. Ce pilote borné ne remplace pas
une appréciation humaine de la difficulté. Le contrôle GPU protégé dans
`output/lohengrin/gpu-validation.json` vérifie uniquement le rendu.


## M-16 — boss du monde 4

Défense physique haute/basse, 12 PV et un PV par rayon. Contact électrique et
double laser avec mort par laser au point d’impact. Préparation laser 1,7 s, avec visée figée pendant les 0,85 dernières
secondes ; impulsions de 0,30 s à 720 unités/s (216 unités de longueur), recharge 3,2 / 2,8 s après leur
traversée. Le héros debout est visé en haut du corps : après verrouillage,
l’accroupissement permet de passer sous le tir. Le saut reste possible lorsque
le dégagement au-dessus est suffisant. Un crépitement électrique
annonce le départ du laser 0,32 s avant le tir. Les descentes réelles depuis les
plateformes et la fuite latérale au sol sont vérifiées sans énergie. Le saut
sous une plateforme peut cogner au plafond et n’est pas requis pour esquiver.

Synthèse de 1,8 s, intervalle après apparition de 5,5 / 4,5 s et plafond de huit
gyrosphères. Vitesse normale 120 unités/s, grâce initiale de 1 s ; pas de score
répétable. Les chemins dans cette arène fixe sont mis en cache pour éviter de
reconstruire la grille de navigation de chaque drone. Les paramètres restent
constants aux cycles suivants. PV conservés entre les vies, invocations retirées
à la reprise et énergie remise à 60. Les éclats du trio totalisent 30 unités
et réapparaissent sous 2 s sur l’un des quatre sites accessibles sans planage.

Les résultats finaux sont dans `output/m16/gameplay-validation.json` et
`output/m16/gpu-validation.json`. Le pilote de combat ne bénéficie d’aucun code,
commence à zéro énergie et conserve ses ressources finies. Les captures GPU
utilisent INVI pour présenter le combat ; elles ne valident pas son équilibrage.
Ressources et paramètres détaillés : `assets/M16-BOSS.md`.

## Excursion secrète du temple (niveau 03)

Le détour A → B → C contient 24 scorpions robots, sans autre ennemi, et trois
médaillons facultatifs placés sur des corniches élevées. Six fosses, sans
checkpoint intermédiaire ; retour au temple après la deuxième fosse. La progression, les
ressources finies et les règles de cycle restent celles du jeu.

104 éclats offrent 1 040 points d’énergie au total ; un rayon coûte 30, soit
720 pour 24 tirs réussis. La répartition et les pertes d’énergie comptent
autant que le total. La géométrie des six fosses et des trois détours est
vérifiée sans énergie, avec la physique réelle. Le pilote de combat, distinct,
termine le chemin principal sans protection, en partant à zéro énergie :
aucune mort, 21 scorpions vaincus, 57 éclats pris. Il ne valide pas les combats
sur les détours des trois médaillons. Voir `docs/SECRET-CAVE.md` et les rapports
`output/secret-cave-03/geometry.json` et `combat.json`.

## Excursion de l’Hadès depuis l’Olympe

H1/H2/H3/H4 offrent respectivement 69/71/66/102 éclats, soit
690/710/660/1 020 unités d’énergie avant plafonnement et dépenses.
Un rayon coûte toujours 30. Les premiers éclats précèdent les premiers
ennemis ; aucun saut obligatoire ne dépend du planage. Les ressources sont
finies et conservées entre les morts. Deux checkpoints par étape, un médaillon
facultatif par étape ; trois médaillons donnent une vie selon la règle normale.

Les ennemis réutilisent leurs règles actuelles, y compris les vitesses de
cycle ; aucun nouveau multiplicateur propre à l’Hadès. Les points suivent
le cycle. Bonus de sortie : `étape × 1 000 + vies × 100`, puis multiplicateur.
Les éclats de l’arène se renouvellent comme chez Zeus. Le bident vise pendant
0,5 s puis conserve sa cible jusqu’au tir à 1,25 s. Les salves passent de deux
à trois projectiles à 7 PV. L’invocation attend au moins 12 s entre deux
apparitions, la disparition du précédent guerrier et une zone libre.
La victoire donne une vie avant le bilan de H4 puis ramène au niveau 08.

La géométrie est auditée sans énergie, séparément des combats. Le pilote
sans protection, démarrant à zéro énergie, termine les trois traversées
(une mort en H1, aucune en H2/H3). Dans H4, les cinq gyrosphères sont
réparties à hauteur des paliers 4, 10, 22, 28 et 37. Le pilote termine avec
une mort et les deux checkpoints activés, sans planage. Ce parcours ne
valide pas les détours des médaillons ni les cycles suivants. Rapports :
`output/hades/combat.json` et `output/hades/gpu/verification.json`.
