# M-16 — le Colosse de fer

Direction A validée : robot militaire géant, blindage noir anguleux, épaules
massives, deux yeux rouge-orange et nervures de bronze Art déco. Une chambre
abdominale synthétise les gyrosphères chromées et cyan existantes.

## Arène et défense

Le sommet du niveau 16 ouvre l’arène avant le bonus. Trois plateformes contre
le mur gauche, de largeurs 360 / 300 / 240 aux hauteurs 525 / 385 / 245 ; sol
continu à 650. L’estrade de droite reste une plateforme normale : saut dessus,
nouveau saut et descente possibles, avec circulation devant sa façade.

12 PV, un point par rayon solaire. Les deux lignes de tir intermédiaires
fonctionnent debout ou accroupi. Sol et plateforme supérieure ne permettent
pas de blesser le boss. Le bouclier physique bloque aléatoirement en haut ou
en bas. Ses 37 positions utilisent les mêmes contours pour le dessin, les
parades et les collisions. Le bouclier reste rigide, relié au bras par un
support télescopique. La garde attend pendant un rayon engagé et pendant
la séquence laser afin de conserver des signaux lisibles.

## Double laser

Les deux faisceaux rouges partent des centres des deux lentilles peintes,
mesurés sur la source. Les yeux s’intensifient pendant une préparation de
1,7 s : la visée suit le héros puis se fige pour les 0,85 dernières secondes.
Deux impulsions rouges de 0,30 s se propagent à 720 unités/s sur cette visée,
sans poursuivre le héros. Leur tête avance et leur queue suit : le faisceau
ne touche plus instantanément toute sa trajectoire. Les
faisceaux s’arrêtent sur les plateformes, le sol et les murs ; collision et
dessin partagent les mêmes segments. Il n’y a ni croix ni ligne de visée ajoutée.
Un héros derrière M-16 ne déclenche pas de tir à travers son dos.

Recharge après la traversée du tir : 3,2 s, puis 2,8 s en seconde phase. Un crépitement électrique
de 0,28 s se déclenche 0,32 s avant le tir, une seule fois par charge. Il est
préchargé, spatialisé depuis M-16 et suit les réglages d’effets sonores.
Préparation : `python tools/prepare_m16_laser_charge.py` ; ressource
`assets/audio/m16-laser-charge-v1.wav` (PCM mono 48 kHz, crête à −9 dBFS).
La synthèse suspend
les lasers et laisse au moins une seconde avant leur prochaine préparation.
Des essais avec `Hero.update` vérifient la fuite latérale au sol et la descente
depuis chacune des trois plateformes, sans énergie ni planage. Le saut peut
heurter le plafond d’une plateforme : il ne constitue pas l’esquive universelle.

Le contact du boss et celui d’un drone utilisent l’électrocution existante,
avec son bruitage, ses arcs et vibrations. Un impact oculaire utilise la mort
par laser existante, ancrée au point où le faisceau touche le héros. Aucune
mort par flammes. L’arc de contact du boss part du point de contact près du
héros, et non du centre de M-16 à travers toute l’arène.
Un tir mortel finit sa durée normale pendant la mort du héros ; il ne reste
pas figé durant toute la résurrection. Le son de tir reprend celui des lasers
de sentinelle, avec la spatialisation existante.

## Synthèse et gyrosphères

Premier délai de synthèse : 4 s après l’introduction. Préparation de 1,8 s :
anneaux d’induction cyan, filaments puis apparition progressive de la sphère
dans la chambre abdominale. Le drone réellement créé part de ce même endroit.
L’arrivée attend si le héros occupe un rayon de 140 unités autour de la chambre.

Maximum simultané : **huit gyrosphères**. Les huit emplacements sont stables,
et un emplacement détruit attend la fin de son explosion avant réutilisation.
Intervalle après création : 5,5 s, puis 4,5 s sous 6 PV, auxquels s’ajoutent
la préparation et les éventuelles attentes de combat. Grâce initiale de 1 s.
Les drones gardent 120 unités/s, leurs collisions, rotation et destruction.
La navigation de cette seule arène utilise un graphe de contournement mis en
cache ; les gyrosphères des parcours ne sont pas modifiées. Les chemins évitent
les plateformes, même avec huit poursuivants.

Le rayon peut détruire plusieurs drones alignés. Leur destruction ne rapporte
pas de score répétable. Les trois éclats, de 10 unités chacun, réapparaissent
2 s après collecte du trio, sur un site aléatoire parmi le sol et les trois
plateformes. Un rayon coûte toujours 30 unités. Tous ces accès sont possibles
sans énergie ; une arrivée à zéro ne bloque donc pas la récupération.

## Reprises, persistance et cycles

Une vie perdue conserve les PV et la phase du boss. La reprise retire les
drones, remplit l’énergie à 60 et replace le héros au départ de l’arène.
Le Game Over reste définitif. Un redémarrage de niveau recommence le niveau 16
selon les règles normales. INVI protège des contacts et lasers, pas des chutes.

L’état optionnel `m16` sauvegarde PV, garde, hasard, horloges, éclats, visée
figée et les huit emplacements de drones. Les attaquants électriques sont
identifiés dans l’arène, indépendamment des gyrosphères du parcours. Les morts
causées par le boss ou un drone se sauvegardent et se reprennent correctement.
Hot seat : état distinct pour chaque joueur, y compris face à un autre boss.
Les sauvegardes actuelles restent valides, sans migration ni changement de tracé.

Les cycles suivants conservent les PV, les cadences, la vitesse des drones et
le plafond de huit. Aucun multiplicateur général n’est appliqué à ces attaques.
Après neutralisation et une explosion de 2,5 s suivie d’une courte accalmie, récompense de niveau
une seule fois, puis Atlas vers Hollywood, niveau 17.

## Voix de M-16

Mêmes moments que les autres boss (détails dans `SOBEK-BOSS.md`) : introduction à l'entrée dans l'arène, fureur à 7 PV sur 12 (lasers ×1,5) puis à 3 PV (×2), défaite au dernier coup (avec l'explosion finale), victoire au Game Over dans l'arène. Fichiers `m16-voice-{intro,fury60,fury30,defeat,victory}-v1.ogg`, préparés par `python tools/prepare_boss_voices.py m16 DOSSIER` : mono 44,1 kHz gardé, silences retirés, -16 LUFS (intro à -17,7, limitée par son pic). 15,6 s au total, 151 Ko.

## Ressources et contrôles

Sources, prompts exacts et images préparées : `assets/m16/`. Images générées
avec image_gen intégré ; le fond v1 comportait des plateformes dessinées et
reste conservé comme source inutilisée. Le fond v2 les retire pour laisser le
jeu dessiner les vrais supports. La planche validée reste sous
`output/concepts/robot-monde4-v1/`.

`python tools/prepare_m16.py` reconstruit les textures et géométries : corps
fixe, 37 gardes, 40 images de neutralisation, 24 images de synthèse et huit
de charge oculaire. Les textures sont préchargées. Les lasers emploient chacun
une seule bande rouge pleine issue de `laser-profile.png`, orientée par le GPU.
Le profil ne change pas ; aucune surface ou texture n’est créée pendant le tir.
Cela évite les traits séparés causés par l’ancien empilement de lignes arrondies
sur les diagonales. Le moteur logiciel dessine également un seul trait plein
par œil. Les deux segments de collision restent identiques.

Essai direct avec données temporaires privées :

```
python tools/play_sobek.py --level 16
python tools/play_sobek.py --level 16 --cycle 3
```

Dans le jeu normal, taper **BOS4** dans le menu, sans Entrée. Ce raccourci
démarre une nouvelle partie marquée comme cheat, sans invincibilité.

`tests/test_m16.py` vérifie les gardes debout/accroupi, limites et délais de
synthèse, verrouillage des yeux, obstacles, esquives avec la vraie physique,
vitesse et contournement de huit drones, sauvegardes, électrocution, reprises,
Game Over, hot seat, victoire et rendu sans chargement/transformation.

`python tools/verify_m16.py --combat` sépare l’audit de géométrie des combats
sans protection, avec ressources finies et énergie initiale nulle. Le pilote
commun est adapté aux lasers continus et aux commandes normales de descente.
Ses résultats bornés ne prouvent pas l’équilibrage humain.

`python tools/verify_m16.py --gpu` utilise le vrai rendu Direct3D 11 : gardes,
synthèse, double laser, huit drones et chronométrage des mises à jour.
Rapports, captures et vidéo dans `output/m16/`. La démonstration vidéo utilise
INVI et des placements contrôlés du héros ; elle vérifie le rendu, pas la
difficulté. Les captures sont réelles, distinctes des maquettes graphiques.

Les fichiers remplacés sont sauvegardés dans `output/m16/before-integration/`,
avec un manifeste de 892 fichiers préexistants. Les versions validées d’Arès
et Lohengrin, leurs sauvegardes locales et le worktree d’Arès sont préservés.
Aucune publication GitHub.


Résultats : contrôle Direct3D 11 sur 600 images de poses et 1 800 images de
vidéo, sans nouveau transfert de texture. Huit drones simultanés atteints.
Mesure sur 600 pas avec huit drones : moyenne 0,128 ms, 95e centile 0,251 ms,
maximum 1,318 ms dans cet essai local. Ce n’est pas une garantie sur tout matériel.

Le pilote non protégé partant de zéro énergie épuise ses trois vies aux cycles
1 / 2 / 3 après 60,54 / 65,55 / 58,05 s, avec PV minimaux du boss 5 / 4 / 5.
Il récupère de l’énergie et utilise les quatre hauteurs ; ses échecs ne prouvent
pas l’impossibilité du combat. Les esquives sans énergie sont vérifiées à part,
et le ressenti du rythme combiné reste à éprouver avec les commandes normales.


Tests : 141 contrôles ciblés de non-régression réussis avant les derniers
raffinements de navigation, puis 41 contrôles finaux réussis (M-16, New York
et codes), comprenant les esquives avec la physique réelle et la poursuite
d’un héros accroupi. Le manifeste final confirme zéro fichier préexistant
manquant ou modifié hors du périmètre prévu. Le worktree d’Arès reste propre.


## Correction des morts à distance — 2 décembre 2026

Le tir oculaire utilisait par erreur la source électrique du contact corporel,
positionnée au centre de M-16. Cela traçait un immense arc bleu entre le robot
et un héros pourtant atteint par un laser sur les passerelles. Les tirs passent
maintenant par la mort par laser existante, avec origine au point d’impact réel.
Le contact corporel reste électrique, avec un arc local près du héros.

La hitbox du corps a été vérifiée sur les 37 gardes, les trois passerelles et
le sol devant l’estrade : aucune portée de contact à distance. Sans faisceau
actif ni contact de drone, le héros reste vivant. Les plateformes qui coupent
la ligne laser protègent toujours le héros. Sauvegardes pendant la mort et fin
de l’impulsion laser restent fonctionnelles, sans ajout de champ ni migration.

Validation : 20 tests M-16 et 21 tests de morts laser, son électrique et
gyrosphères réussis. Les 12 tests de règles M-16 ont également été rejoués après
ajout du cas de couverture par une vraie passerelle. Cinq captures Direct3D 11
(contact, sol et trois passerelles), zéro transfert de texture supplémentaire :
`output/m16/distance-death-fix/`. Version précédente sauvegardée dans
`output/m16/before-distance-death-fix-20261202/`.


Contrôle du dédoublement visuel des lasers : 23 tests M-16 réussis ; cinq angles
vérifiés en Direct3D 11 avec exactement deux cœurs rouges continus sur les
captures isolées, aucun transfert de texture supplémentaire. Rapport et captures :
`output/m16/twin-laser-fix/`. La trajectoire, les collisions, la cadence et le
crépitement ne changent pas ; seul le dessin des faisceaux est corrigé.


## Lasers ralentis et esquives

Le tir est désormais une paire d’impulsions qui parcourt réellement l’écran
à 720 unités/s, avec une longueur visible de 216 unités (0,30 s de trajet). Le front et
la queue utilisent les mêmes limites pour le dessin et la collision ; aucune
collision avec la partie de trajectoire qui n’a pas encore été atteinte.
Le tir disparaît sur les obstacles, sans réapparaître derrière eux.

La visée haute vise le héros debout puis reste figée. L’accroupissement prend
les 0,24 s habituelles : aucune modification des commandes ou de la physique.
Saut et accroupissement sont testés avec `Hero.update` au sol et aux trois
hauteurs, sans énergie ni invincibilité. Les sauts sont essayés aux endroits
qui dégagent le plafond ; sauter sous une plateforme peut toujours cogner.
Les anciens contrôles de collision, sauvegarde et mort restent couverts.


Validation finale : 25 tests M-16 réussis. Capture réelle Direct3D 11 de
150 images : esquive accroupie sur un tir verrouillé, sans invincibilité,
sans code, zéro mort et zéro transfert de texture supplémentaire. Ce contrôle
isole les lasers ; il ne valide pas à lui seul l’équilibrage avec huit drones.
Vidéo et rapport : `output/m16/slower-laser-v1/`.


## Blindage endommagé et explosion finale

Des arcs cyan/blanc apparaissent à partir de 4 PV : une salve de 0,18 s toutes
les 1,6 / 1,05 / 0,65 / 0,32 s à 4 / 3 / 2 / 1 PV. Huit images de scintillement
restent découpées sur le blindage ; ces arcs sont décoratifs et n’ajoutent aucun
dégât. Le rythme suit l’horloge de simulation existante : figé en pause,
conservé en sauvegarde et indépendant en hot seat, sans nouveau champ d’état.

La mort utilise désormais une grande explosion de 2,5 s : même source de
flammes et fumées que le scorpion robot, gerbe de 860 × 650 pixels natifs
contre 432 × 288 pour le scorpion, plaques du blindage de M-16 projetées,
flash et étincelles. Soixante images sont préparées hors jeu sur quatre pages.
Le corps disparaît dans l’explosion ; aucun ancien fondu ni cadavre ne revient.
La victoire intervient toujours après les 3 s existantes, une seule fois.

L’événement de destruction joue `m16_explosion` une seule fois depuis la
position du boss, en respectant volume, mute et audio stéréo habituels.
Cette explosion reste sans danger pour le héros et supprime les invocations.

Préparation reproductible : `python tools/prepare_m16_damage_fx.py`, après
`prepare_m16.py` si les ressources de base sont reconstruites. Fichiers :
`assets/m16/damage-arcs.png`, `damage-fx.json` et `explosion-0.png` à
`explosion-3.png`. Les sources existantes restent intactes ; aucune rotation,
interpolation d’image ou génération d’effet n’est faite au rendu.
Version précédente : `output/m16/before-damage-explosion-20261202/`.


Validation des arcs et de l’explosion : 34 tests ciblés réussis (M-16 et
explosions des robots). Contrôle Direct3D 11 sur 672 images, avec les quatre
seuils de PV puis un vrai dernier coup solaire et la victoire, sans nouveau
transfert de texture. Captures et rapport : `output/m16/damage-explosion-v1/`.
Aperçu final : `damage-and-explosion-v3.mp4`. Sa piste audio reprend le son du
scorpion, placé au dernier coup pour la présentation ; le déclenchement dans
le jeu est vérifié séparément par le test de destruction unique.


## Étincelles aux impacts laser

Chaque œil déclenche une gerbe quand le front de son impulsion atteint le
premier obstacle : sol, mur, bord ou dessous d’une plateforme selon la normale
rencontrée. Les rayons et les gerbes partagent le même point de collision ;
aucune gerbe n’apparaît à l’extrémité d’un tir encore en vol ou expirant dans
le vide. Un contact avec le héros produit une gerbe locale, y compris avec
INVI, et l’animation continue pendant sa mort. Les étincelles sont sans dégâts.

Soixante-quatre particules chaudes, halo et traînées renforcés, préparés en 28 images sur
0,46 s dans huit directions. Préparation reproductible :
`python tools/prepare_m16_laser_sparks.py`. Ressources :
`assets/m16/laser-sparks.png` et `laser-sparks.json`, préchargées au démarrage.
Aucun tir supplémentaire ni calcul d’image pendant le rendu. Un crépitement
d’impact de 0,40 s issu du fichier utilisateur accompagne l’impact, limité à un déclenchement toutes les
0,12 s pour éviter de superposer les deux yeux au même endroit.

Les effets transitoires ne changent pas le schéma de sauvegarde. La pause
fige leur animation ; la reprise d’une vie les retire comme les autres effets
courts. Le déclenchement géométrique se fait une seule fois par œil et par
obstacle, sans consommer le hasard de la garde ou des éclats.

Tests : 65 contrôles ciblés M-16/Sobek réussis, comprenant le moment d’arrivée,
les points d’impact, l’absence d’impact dans le vide, le contact du héros,
la fin des gerbes pendant la mort et la conservation du schéma de sauvegarde.
Captures et rapport GPU : `output/m16/laser-sparks-v1/`, régénérables avec
`python tools/verify_m16_laser_sparks.py`.

Validation GPU finale : impacts réels sur mur, sol, passerelle et héros,
sans invincibilité, avec zéro transfert de texture supplémentaire dans les
quatre cas. La capture du héros inclut sa vraie mort par laser.


## Renforcement sonore et intensité des gerbes

L’explosion de M-16 possède désormais son propre son de 2 s (contre 1,5 s
pour le scorpion), plus grave avec un renfort bas et des résonances amorties.
La crête reste à −2,5 dBFS et le dernier fondu évite une coupure abrupte.
Le son des scorpions et les autres variantes de robots ne changent pas.

Les gerbes comportent 64 particules au lieu de 32, un halo plus présent,
des traînées plus longues et lumineuses, sur 0,46 s. Un petit son électrique
de 0,13 s suit chaque impact, y compris un impact mortel sur le héros et
les impacts contre le décor pendant l’animation de mort. Le limiteur de
0,12 s évite de doubler le niveau sonore des deux yeux. Les positions et
réglages audio restent ceux du jeu. Les files d’effets/sons transitoires
n’ajoutent aucun champ aux sauvegardes.

Préparation : `tools/prepare_m16_audio.py` et `tools/prepare_m16_laser_sparks.py`.
Version précédente conservée sous `output/m16/before-impact-audio-20261202/`.
Captures des gerbes renforcées : `output/m16/laser-sparks-v2/`.

Validation : 51 tests M-16, explosions et spatialisation réussis. Les quatre
impacts renforcés sont vérifiés en Direct3D 11, sans transfert supplémentaire
de texture. Durées audio contrôlées : explosion 2 s, impact électrique 0,13 s.


Le son d’impact actif utilise maintenant le fichier `impact.mp3` de l’utilisateur,
préparé en `assets/audio/m16-laser-impact-user-v1.wav` (0,40 s). Attaque et
résonance conservées, silence initial retiré, niveau et fin optimisés pour des
impacts répétés. Le son original et le précédent crépitement sont conservés.
Préparation : `tools/prepare_m16_user_impact.py`. Volume, mute, positions et
limitation des déclenchements restent ceux du jeu.
