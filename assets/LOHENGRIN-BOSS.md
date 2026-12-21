# Lohengrin — le Cygne déchu

Direction A validée : casque ailé, métal noir, cape noire et cygne d’argent.
Le rouge des fissures et de l’épée exprime la corruption. Le boss se tient
sur une estrade calcaire sculptée au cygne, devant les Alpes et Neuschwanstein.
L’arène reste un écran fixe : trois plateformes de chêne contre le mur gauche,
sol continu et estrade à sens unique, traversable par-dessous. Héros et
chevalier peuvent patrouiller devant l’estrade sur toute la largeur.

## Combat

- 12 PV ; un rayon solaire ne retire qu’un PV. Aucun tir depuis le sol ni
  depuis la troisième plateforme haute ne blesse le boss.
- Deux lignes de tir intermédiaires, debout ou accroupi. Le bouclier réel
  protège la ligne haute ou basse, choisie aléatoirement avec les mêmes
  avertissements et règles que Sobek. Une parade consomme le contact du rayon.
- Contact mortel avec le corps physique du boss : animation et son de brûlure.
- Aucun projectile. Il invoque un chevalier bavarois ou un vautour robot,
  détruisibles avec les capacités actuelles du héros, sans récompense de score
  répétable sur ces invocations.
- Première attente de 4 s après l’introduction ; épée qui s’illumine pendant
  les 2 s de préparation. Une porte lumineuse annonce l’endroit d’arrivée.
  L’apparition attend si le héros occupe cette zone.
- Intervalle après apparition : 8 s, puis 6,5 s sous 6 PV. Les pauses de garde
  peuvent prolonger la préparation. Maximum simultané : un chevalier et un
  vautour ; aucune accumulation d’ennemis. Priorité alternée aux deux types.
- Chevalier : profil du niveau 12, avertissement de 0,35 s. Vautour : grâce
  initiale de 1,2 s, préparation de 0,70 s, réarmement de 4,5 s ; vitesse du
  piqué inchangée à 780 unités/s. Arrivée aérienne sous la barre de vie.
- Trois éclats, chacun de 10 unités : de quoi financer un rayon à 30 unités.
  Après collecte du trio, réapparition sous 2 s sur l’un des quatre sites
  aléatoires (sol ou plateformes). Aucun accès ne demande de planage.

La seconde phase conserve les deux gardes et resserre seulement le délai
d’invocation. Les cycles suivants gardent ces paramètres, les PV et les
effectifs : pas de multiplication aveugle des vitesses ou des piqués.

## Progression, morts et sauvegardes

Le toit du niveau 12 ouvre l’arène ; le bonus de niveau n’est attribué qu’après
la défaite. La corruption s’éteint en une dissolution argentée de 3 s, avec
le son et les vibrations de victoire existants. Continuer ouvre le trajet
Atlas vers New York, niveau 13.

Une vie perdue garde les PV et la phase du boss. La reprise se fait au sol de
l’arène, retire les invocations et restitue 60 unités d’énergie. Un redémarrage
de niveau recommence le niveau 12 selon les règles normales. Le Game Over
reste définitif. INVI protège des contacts ennemis, pas des chutes.

L’état optionnel `lohengrin` enregistre gardes, PV, horloges, éclats, hasard et
les deux invocations. La sauvegarde pendant une mort de vautour utilise bien
l’attaquant de l’arène. Le hot seat conserve les rencontres indépendamment.
Les sauvegardes actuelles hors arène restent hors arène ; aucun changement
de tracé, de version de sauvegarde ou migration n’est ajouté.

## Voix de Lohengrin

Mêmes moments que Sobek, Arès et Hadès (détails dans `SOBEK-BOSS.md`) : introduction à l'entrée dans l'arène, fureur à 7 PV sur 12 puis à 3 PV, défaite au dernier coup, victoire au Game Over dans l'arène. Lohengrin ne tire pas : ses répliques de fureur suivent seulement les seuils de vie. Fichiers `lohengrin-voice-{intro,fury60,fury30,defeat,victory}-v1.ogg`, préparés par `python tools/prepare_boss_voices.py lohengrin DOSSIER` : mono 44,1 kHz gardé, silences retirés, volume ramené à -16 LUFS (les sources allaient de -17 à -28). 21,2 s au total, 200 Ko.

## Ressources et animation

Sources et prompts exacts : [lohengrin/PROMPTS.json](lohengrin/PROMPTS.json).
Le premier corps orienté vers la droite est conservé comme source inutilisée ;
`body-source-v2.png` fournit le visage tourné vers le héros. Bouclier, corps,
fond et estrade sont des ressources distinctes, préparées hors jeu.

`python tools/prepare_lohengrin.py` reconstruit les PNG et la géométrie.
Le corps reste identique entre les poses de garde, notamment pieds et épée.
Le bouclier ne se déforme pas : translation douce de 37 poses, descendues
en ordre inverse. Son bras reste sous la cape. Le corps opaque évite les
raccords transparents lorsque le bouclier monte. La cape flottante extérieure
est exclue des collisions ; les masques physiques du métal et du corps emploient
le même seuil d’alpha afin que le bord du bouclier pare aussi le tir accroupi.

L’atlas contient 77 cellules : 37 gardes et 40 images de dissolution.
L’illumination de l’épée progresse de la garde à la pointe sur 24 images,
puis s’estompe après l’invocation. Le portail compte huit images.
Les textures sont préchargées ; aucun flou, transformation ou création de
ressource ne se produit pendant le rendu.

## Essais

Depuis le menu principal : taper **BOS3**, sans Entrée. Ce raccourci lance une
nouvelle partie marquée comme cheat, sans invincibilité. Pour une session
isolée sans toucher aux réglages, sauvegardes ou scores personnels :

```
python tools/play_sobek.py --level 12
python tools/play_sobek.py --level 12 --cycle 3
```

`tests/test_lohengrin.py` couvre parades debout/accroupi, limites d’invocation,
absence de tirs, apparition différée, destruction aérienne, reprises,
sauvegarde, hot seat, victoire et illumination. Les tests de Bavière vérifient
le vrai saut sur le toit puis l’entrée dans le combat avant tout bonus.

`python tools/verify_lohengrin.py --combat` vérifie séparément la géométrie
sans énergie et trois combats avec un pilote sans protection, partant à zéro
énergie. Rapport : `output/lohengrin/gameplay-validation.json`. Ce pilote borné
ne constitue pas une mesure de difficulté humaine.

`python tools/verify_lohengrin.py --gpu` utilise le rendu Direct3D 11 :
720 images de poses et 1 800 images de démonstration, aucun transfert de texture
supplémentaire. La vidéo `output/lohengrin/lohengrin-invocations-v1.mp4` et les
PNG associés sont de vraies captures du jeu, avec protection INVI et placements
contrôlés pour présenter les animations ; ils ne prouvent pas l’équilibrage.

Les sources remplacées sont copiées dans
`output/lohengrin/before-integration/`. Le manifeste de 844 fichiers permet
de vérifier la conservation du reste du projet. Les ressources et versions
validées d’Arès, ses branches de retour et son worktree restent intacts.
Aucune publication GitHub.

## Suivi discret de la tête

Lohengrin reprend le suivi approuvé d’Arès : 0 à 8 degrés d’inclinaison selon
la hauteur réelle du héros entre la plateforme supérieure et le sol.
Le mouvement est amorti sur 0,16 s et limité à 18 degrés/s. Le suivi s’atténue
près du boss et revient au neutre lorsque le héros passe derrière lui.
Le casque et ses ailes restent solidaires de la tête, à taille constante ;
le bas du cou conserve un raccord fixe sous la rotation.

Préparation : `python tools/prepare_lohengrin_head.py`, après la préparation
des ressources de base si celles-ci sont reconstruites. Vingt-cinq angles sont
préparés hors jeu. L’atlas de 300 petits éléments dédupliqués conserve les
37 positions du bouclier au premier plan. Seule la région de 112 × 124 pixels
autour de la tête est remplacée au rendu ; corps, épée et pieds utilisent
l’atlas d’origine. Les collisions de tête suivent la même pose. Aucun champ
n’est ajouté aux sauvegardes : le suivi reste cosmétique et se réinitialise
doucement à la reprise.

Sauvegarde complète de la version précédente, avec empreintes des 22 fichiers :
`output/lohengrin/before-head-follow-20261201/`. Ce dossier contient les sources,
tests, documentation et toutes les ressources de Lohengrin avant ce changement.
Pour revenir en arrière, recopier ses fichiers à leurs chemins relatifs dans
le dépôt ; les nouveaux atlas de tête peuvent rester présents, ils ne seront
plus chargés. Aucune suppression ni réinitialisation Git n’est nécessaire.

`python tools/verify_lohengrin_head.py` vérifie les deux gardes, les quatre
hauteurs et le retour au neutre derrière le boss avec le vrai rendu GPU.
Captures, vidéo et rapport : `output/lohengrin/head-follow-v1/`.


Résultats finaux : 140 tests ciblés réussis, complétés par le test du piqué
à vitesse normale (8 tests de règles réussis, soit 141 tests distincts au total).
Le pilote non protégé termine les cycles 1 / 2 / 3 en 54,04 / 52,08 / 56,35 s,
avec 2 / 2 / 1 morts. Géométrie : cinq supports accessibles sans énergie.
GPU : aucun transfert nouveau sur les 720 + 1 800 images finales.
Le manifeste confirme zéro fichier préexistant manquant et aucune modification
inattendue ; le worktree validé d’Arès est propre.

Validation du suivi : 89 tests ciblés réussis. Capture Direct3D 11 de 900 images,
avec les deux gardes, sans nouveau transfert de texture. Inclinaisons mesurées :
8 / 5,53 / 2,77 / 0 degrés du sol à la plateforme haute ; retour à 0 derrière.
