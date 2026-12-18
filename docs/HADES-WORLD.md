# Les Abîmes d’Hadès

Document interne : accès secret, non dévoilé dans l’aide du jeu.

## Parcours et direction artistique

Les quatre propositions approuvées dans `output/concepts/hades-four-levels-v1`
servent de référence aux peintures de production de `assets/hades`.

| Étape | Identité | Parcours et ennemis |
| --- | --- | --- |
| H1 — Les Rives du Styx | Fleuve turquoise sombre, quais ruinés et colonnes grecques | 7 200 unités, quatre fosses, onze guerriers squelettes |
| H2 — Les Forges des damnés | Basalte, bronze, chaînes et coulées de lave en arrière-plan | 7 600 unités, quatre fosses, dix scorpions robots et un guerrier sur une corniche facultative |
| H3 — La Nécropole des ombres | Marbre noir, tombeaux et braseros violets | 7 200 unités, cinq fosses, passage couvert et route haute ; treize guerriers et trois gyrosphères |
| H4 — La Tour du Tartare | Ascension dans une caverne fermée, piliers de basalte et bronze | 6 300 unités d’ascension, 45 plateformes principales, six guerriers et cinq gyrosphères |

H4 alterne marches latérales, traversées centrales et larges galeries sur
trois volées de quinze sauts. Les dalles mesurent de 180 à 480 unités, avec
dix largeurs et des dénivelés de 120 à 160 unités. Les deux obélisques
se trouvent sur les paliers 15 et 30. L’alcôve du médaillon reste facultative.

Aucun soleil ni ciel ouvert. Chaque architecture lointaine conserve son rocher
et ses pieds dans la même peinture. Les étapes horizontales défilent à 0,16 ;
le fond de la tour et ses six braseros défilent à 0,20 verticalement.
Les parois de basalte occupent un plan intermédiaire à 0,55. Sols, dalles
et corbeaux sont solidaires du plan jouable à 1. Les fosses ont des lèvres fracturées propres à
chaque rive ; le fond visible sous les pieds est assombri pour distinguer
les surfaces d’appui. Les sources et variantes préparées sont conservées.

## Entrée, retour et progression

La première chute vivante dans une fosse de l’Olympe conduit à H1, sans perte
de vie. Le héros arrive par le haut sur un sol sûr. Une mort déjà déclenchée
ne devient pas une entrée gratuite. Les quatre étapes se suivent, avec le
bilan ordinaire et le choix de sauvegarder ou continuer entre chacune.
Dans H1, H2 et H3, le héros sort entièrement du cadre par la droite, au sol
ou en sautant. Seule la tour conserve sa porte au sommet.

Au sommet, les deux derniers balcons rejoignent une dalle de 300 unités
centrée sous la grande porte. Au sol près du centre, Jack se retourne et
franchit les deux battants qui découvrent le trône au fond de la salle.

Hadès dispose de 15 PV. Son bouclier à tête de mort alterne les gardes haute
et basse. Son bident lance deux projectiles violets, puis trois à partir de
7 PV. Il invoque un guerrier squelette à la fois. Une mort conserve ses PV.
La victoire ajoute une vie au bilan de H4. Continuer ou recharger ce bilan
rend la main au niveau 08, au point de sortie normal de l’Olympe, accès fermé.
Le détour de Zeus et les boss de campagne conservent leur fonctionnement.

La nécropole dispose d’un checkpoint. Les autres étapes en ont deux. Une mort reprend dans l’étape
actuelle et conserve les objets déjà pris, les ennemis vaincus et le médaillon.
La dernière vie conduit au Game Over habituel. Aucun nouveau contrôle :
le passage couvert de H3 se traverse debout, puisque l’accroupissement actuel
immobilise le héros. Les sauts obligatoires ne nécessitent pas de planage.

Un médaillon facultatif par étape, sur un détour élevé. La règle ordinaire
de trois médaillons contre une vie reste appliquée. Éclats et ennemis sont
finis ; aucun générateur ne recharge indéfiniment le héros. Les points suivent
le multiplicateur de cycle habituel, les ennemis leurs paramètres existants.
Le bonus de sortie vaut `étape × 1 000 + vies × 100`, avant multiplicateur.

L’état facultatif `secret_hades` conserve l’étape, les médaillons, le bilan,
le point de retour et l’instantané parent. Validation avant restauration,
parcours indépendants en hot seat et prise en compte dans le Rewind.
Les transitions vident l’historique temporel. Sauvegardes uniquement sur
les bilans ; aucun nouveau format obligatoire ni migration.

## Voix d'Hadès

Hadès parle aux mêmes moments que Sobek et Arès (détails dans `assets/SOBEK-BOSS.md`) : introduction à l'entrée de son arène, fureur à 8 PV sur 15 (tirs ×1,5) puis à 4 PV (×2), défaite au dernier coup, victoire au Game Over dans l'arène. Fichiers `assets/audio/hades-voice-{intro,fury60,fury30,defeat,victory}-v1.ogg`, préparés par `python tools/prepare_boss_voices.py hades DOSSIER` : stéréo 44,1 kHz gardé, silences retirés, -16 LUFS. 24,3 s au total, 316 Ko.

Au premier niveau secret, 3 s de jeu après le début de la chute depuis l'Olympe, Hadès appelle le héros de loin (`hades-voice-distant-v1.ogg`, source « Hades Special intro lointaine.ogg »). Volume plus bas que ses répliques de combat (-22 LUFS), légèrement à droite (panoramique 0,35), une seule fois par entrée. Le compte à rebours suit le temps de jeu : il s'arrête en pause, et quitter le niveau avant l'annule. Il n'est pas sauvegardé.

## Vérification et limites

- 123 tests de régression réussis, dont 11 consacrés à l’Hadès : sauts réels,
  ressources, passage couvert, quatre bilans, sauvegarde/reprise, retour,
  visite unique, morts, hot seat, Rewind et rejets d’états incohérents.
- Géométrie : toutes les fosses, les détours des médaillons et les 45 sauts
  de la tour sont franchissables avec la physique réelle, sans énergie.
- Direct3D11 : 25 vues et 720 images de balayage, aucun téléversement tardif
  de texture. Chargement et transformations d’images interdits pendant cette
  vérification du rendu. Vidéo et captures dans `output/hades/gpu`.
- Pilote avec ennemis actifs, sans code ni protection initiale, énergie zéro :
  H1 terminé avec une mort, H2 et H3 sans mort. Il ne collecte pas tous les
  médaillons et ne démontre pas l’équilibrage humain des détours ou des cycles.
- Sur la tour réorganisée, le pilote termine en 10 287 pas, avec une mort,
  deux checkpoints activés et deux vies restantes. Départ sans énergie ni
  protection, sans planage. Il ne prend pas le détour du médaillon.

Commandes de vérification : `tools/verify_hades.py --gpu` et `--combat`.
Au menu de démarrage, `SP03`, `SP04`, `SP05` et `SP06` donnent accès à H1,
H2, H3 et H4 respectivement, avec invincibilité contre les ennemis et leurs
tirs. Les chutes restent mortelles. `BOS7` lance le combat contre Hadès sans
invincibilité. Ces parties sont exclues des High Scores.
Pour tester l’entrée depuis l’Olympe, saisir `SP02` puis sauter dans une fosse.
