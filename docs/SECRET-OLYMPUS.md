# Excursion secrète du niveau 08

Document interne : ne pas dévoiler l’accès dans l’aide du jeu.

## Direction et parcours

Les trois propositions A → B → C approuvées sont intégrées en un parcours de
13 200 unités : marches des nuées, jardins d’ambroisie et palais des immortels.
Les sources approuvées restent dans `output/concepts/secret-olympus-08-v1`.
Les ressources de production et leurs prompts sont dans `assets/secret-olympus-08`.
La génération intégrée imagegen a créé les peintures ; v2 nettoie les fonds
des trois ensembles architecturaux. Les originaux v1 sont conservés.

Le ciel et ses sommets lointains défilent à 0,065. Les trois ensembles uniques
d’architecture, végétation, eau et fondations rocheuses défilent ensemble à
0,48 ; aucune façade ne glisse par rapport au rocher qui la porte. Les dalles
jouables sont à 1, avec un marbre commun aux sols et aux passerelles. Les
ouvertures laissent voir le ciel indépendant. Les images et découpes sont
préparées au chargement ; le rendu utilise seulement les textures résidentes.

Les passerelles reprennent la maquette approuvée « Les Balcons des Immortels » :
marbre ivoire, frise grecque et volutes dorées, soubassements rocheux irréguliers
et quelques feuilles de laurier sous les dalles. Six peintures sont préparées
hors jeu pour les largeurs existantes 100/120/140/180/240/300 ; les hauteurs,
positions et collisions du parcours sont inchangées. Le dessus opaque est
ancré exactement sur la surface d’appui. Les petites volutes latérales restent
sous cette limite et ne constituent pas une surface jouable supplémentaire.
Une seule image contient chaque dalle et sa roche : même ancrage et défilement
à 1, sans liaison artificielle aux colonnes du fond à 0,48. Le rendu ne fait
que sélectionner et afficher ces images déjà dimensionnées, avec des raccords
préparés. `tools/prepare_olympus_balconies.py` et `balconies.json` documentent
le cadrage et les limites d’appui ; la source imagegen et son prompt sont conservés.

Les douze bords des six fosses ont des fractures propres : lèvre de marbre
ébréchée, retraits irréguliers dans le calcaire, petites facettes éclairées
et fissures ramifiées. Ces découpes sont préparées une seule fois ; le bord
supérieur reste exactement sur la limite de collision. Les largeurs des
trous, les sauts et les plans de parallaxe restent identiques.

La grande cascade, sa reprise sous la roche et la petite chute alimentant le
bassin ont 72 images préparées en atlas, en boucle de 1,6 seconde : filets
descendants accélérés, plis discrets, remous et petites projections dans
l’écume. Le bassin utilise
24 images sur 6,4 secondes, avec de lentes ondulations des reflets peints.
Les masques restent à l’intérieur de l’eau ; vasques, nénuphars, rebords et
végétation sont fixes. Les coordonnées suivent le recadrage réel du décor
et son plan à 0,48. Le temps interpolé du niveau commande les deux animations,
y compris en pause et en Rewind ; aucune transformation dans le rendu.

Les deux braseros du jardin reprennent les 48 poses de feu illustré du temple,
réduites et préparées au chargement, avec un décalage de phase entre les deux.
Leur ancrage et leur parallaxe sont ceux des vasques. Seules deux petites zones
du fond préparées avec imagegen masquent les flammes peintes fixes ; tous les
autres pixels de la peinture v2 restent conservés. Le fichier et le prompt
figurent dans `assets/secret-olympus-08/braziers-prompt.json`. Ces flammes de
décor n’ajoutent aucun danger ou changement de collision.

La grande cascade utilise la boucle d’eau de la grotte, dans sa version
extérieure sans réverbération. Une seule voix tourne, avec une intensité
maximale de 0,18, panoramique stéréo et atténuation douce jusqu’à 1 000 unités.
La source suit la projection de la chute sur le plan à 0,48 ; elle reste donc
alignée avec l’eau visible pendant le défilement. Les réglages de volume sont
respectés. La boucle s’arrête hors portée, en pause, dans les menus, pendant
le Rewind/Fast forward et en quittant l’excursion. La grotte conserve sa
version réverbérée et ses réglages d’origine.

Trois médaillons facultatifs se trouvent au bout de trois ascensions de
quatre sauts, sur des supports de 100 unités. Six fosses séparent les terrasses.
Le parcours et les détours sont franchissables sans énergie ni planage.
24 hoplites squelettes existants patrouillent, dont trois sur les détours ;
trois gyrosphères complètent les rencontres. Aucun autre ennemi ni pylône.
Les 104 éclats finis fournissent 1 040 énergie ; le rayon coûte toujours 30.
Les ennemis restent évitables : leur élimination ne conditionne pas la sortie.
Profils du 08 et règles ordinaires des cycles conservés, sans modifier le héros.

## Entrée, retour et vies

Un saut vivant entièrement hors écran, juste au-dessus de la passerelle
`(10440,0,240)`, entre dans l’Olympe. Le mode attract n’emprunte pas ce secret.
L’arrivée et le point initial sont sur une terrasse sûre, à `(160,620)`.

La première chute vivante ouvre les quatre niveaux de l’Hadès, sans retirer
de vie. La grande porte de la tour mène à Hadès. Sa défaite donne une
vie et termine le détour au même endroit que la sortie normale de l’Olympe
au niveau 08. Voir [le parcours de l’Hadès](HADES-WORLD.md).
Une mort par ennemi garde son animation, retire une vie et reprend au
début de l’Olympe tant qu’il reste des vies. Game Over reste définitif.
Les médaillons acquis et ennemis éliminés persistent entre les vies.
Un redémarrage explicite reprend le détour, avec bilan des tentatives conservé.

Atteindre la dernière terrasse à x ≥ 13020 termine le détour, sans terminer le
08 ni lancer Arès. Une chute après l’Hadès ou la sortie restaure le parcours parent à `(10680,295)`
sur sa passerelle ordinaire, avec 2 secondes de protection. Objets ramassés,
ennemis, checkpoint et médaillon ordinaire du 08 sont retrouvés ; score, butin,
énergie et vies gagnés dans le secret sont conservés et son bilan est fusionné.
La passerelle d’accès la plus haute disparaît ; un marqueur interdit toute
nouvelle entrée pendant cette visite, y compris après mort ou redémarrage du 08.
Le prochain passage de campagne/cycle rétablit l’accès.

L’état facultatif `secret_olympus` contient l’activité, les médaillons, le bilan
des tentatives et l’instantané parent. Il est validé avant restauration,
indépendant en hot seat et présent dans le Rewind. Les transitions effacent
l’historique temporel pour ne pas restaurer des acteurs sur une autre géométrie.
La sauvegarde reste proposée uniquement entre les niveaux ; aucune migration.

## Détour de Zeus

Sauter au-dessus de l’écran depuis la dernière petite plateforme haute avant
le temple conduit à Zeus, le Souverain céleste, sans auréole. Ce combat secret
de 15 PV conserve le parcours de l’Olympe et les PV du boss entre les vies.
La victoire offre une seule vie supplémentaire et ramène sur cette plateforme,
sans terminer l’Olympe ni le niveau 08. Voir [le combat de Zeus](ZEUS-SECRET-BOSS.md).

## Vérification

- Passerelles : 24 tests Olympe/Zeus passent ; prévisualisation Direct3D11,
  628 vues de défilement et 540 images vidéo sans téléversement tardif de
  texture. Les six dessus opaques correspondent à leurs largeurs physiques,
  et le fichier de géométrie est identique à sa copie avant intégration.
  Rapports et captures : `output/secret-olympus-08/balconies/gpu`.

- `tests/test_secret_olympus.py` : sauts réels, ressources, entrée, chute, sortie,
  morts, médaillons uniques, état parent, instantanés, hot seat et Rewind.
- `tools/verify_secret_olympus.py --combat` : audit de géométrie sans énergie,
  puis pilote distinct avec les ennemis actifs et les ressources finies.
- `tools/preview_secret_olympus.py --motion` : captures Direct3D11 et balayage
  des parallaxes, sans décodage ni transformation d’image pendant le rendu.

Le pilote du parcours principal commence sans énergie ni protection :
4 627 pas, aucune mort, 21 guerriers éliminés, 56 éclats, sortie atteinte.
Il ne collecte pas les médaillons et ne démontre pas l’équilibrage de ces
détours ni de tous les cycles. Les captures contrôlées démontrent le rendu,
pas les performances d’un joueur en combat.
