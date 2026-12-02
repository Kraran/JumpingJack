# Musique des menus

**JumpingJack – The Lone Flyer**, composée avec Suno et fournie par le propriétaire du projet.
Source locale : `JumpingJack - The Lone Flyer.m4a` à la racine du projet, conservée sans modification.
Le jeu utilise uniquement `menu-the-lone-flyer.ogg` ; aucun outil de conversion n'est nécessaire au lancement.

Adaptation : stéréo 48 kHz, Ogg Vorbis qualité 5, normalisation linéaire en deux passes à −20 LUFS
(mesure après encodage : −20,07 LUFS, crête vraie −8,01 dBTP), sans compression de la dynamique.
Un fondu croisé circulaire à puissance constante de 1,5 seconde superpose la fin et le début.
La boucle dure 100,1135 secondes contre 101,6135 secondes pour la source.
Son début est placé au début du raccord : le retour du fichier et la sortie du raccord sont continus.

Le flux est chargé une seule fois et joué en boucle dans les menus, pause comprise.
Gain de référence : 65 %. La lecture commence dès le premier écran de chargement avec un fondu
de 1,2 seconde assuré par le mixeur SDL, même pendant les préparations bloquantes des assets.
Les reprises dans les menus s'ouvrent en 0,8 seconde et la sortie vers le jeu dure 2 secondes.
Le lancement du jeu suspend la musique après le fondu ; le retour aux menus reprend sa position.
Le menu pause et ses sous-menus appliquent un gain de 70 % du volume normal, sans modifier
le réglage enregistré ; le retour au menu principal rétablit progressivement le niveau normal.
Les écrans de fin des huit niveaux utilisent également la musique à 70 % du volume normal.
L'écran Game Over reprend ce même gain de 70 %, avec les fondus existants et le réglage
de musique de l'utilisateur.
Un carillon court accompagne chaque vie comptabilisée dans le bonus de fin de niveau,
une seule fois par vie, ainsi que chaque vie supplémentaire gagnée en jeu.
Les réglages « Effets sonores » et « Musique des menus » offrent chacun un volume de 0 à 100 %,
par clic à l'endroit souhaité sur chaque jauge, ou par pas de 10 % avec les flèches gauche/droite
du clavier ou de la manette. Le clic permet un réglage au pourcent près.
Le clic maintenu permet aussi de glisser la jauge ; le volume suit immédiatement le pointeur,
reste limité entre 0 et 100 %, puis est enregistré au relâchement ou à la perte de focus.
Entrée/A coupe ou rétablit le son ; les volumes sont mémorisés séparément. Le raccourci M/RB conserve son rôle
de coupure des bruitages, sans modifier leur volume mémorisé. Les anciens fichiers de préférences
reçoivent par défaut un volume de 100 %, correspondant au niveau précédent.

Pour reconstruire l'asset avec les dépendances de développement :

```powershell
python tools/prepare_menu_music.py
```

Le rapport de préparation figure dans `output/menu-music-preparation.json`.
`python tools/verify_menu_music.py` vérifie la lecture native, la boucle, les transitions et le réglage
avec des préférences et sauvegardes temporaires.

# Explosions des robots

Les quatre explosions utilisent la proposition **C-v2 « rupture métallique »** approuvée,
conservée dans `robot-explosion-metal-master-v1.wav`. Elles sont préchargées au démarrage
et déclenchées une seule fois lorsque le rayon détruit un robot :

| Ennemi | Durée | Gain relatif au volume général des bruitages |
| --- | --- | --- |
| Gyrosphère | 0,38 s | 30 % |
| Scarabée robotique | 0,62 s | 50 % |
| Gardien volant robotique | 0,90 s | 70 % |
| Scorpion Exécuteur | 1,50 s | 100 % |

Les variantes sont préparées en Ogg Vorbis stéréo 48 kHz, avec une légère adaptation
de hauteur et un fondu de fin. Aucune conversion n'a lieu pendant le jeu. Le volume
des effets, sa coupure et les sauvegardes continuent à fonctionner normalement.
Les crocodiles et hoplites squelettes n'utilisent pas ces explosions.

Reconstruction : `python tools/prepare_robot_explosions.py` avec `requirements-dev.txt`.
Un comparatif avec les gains réels est créé dans `output/robot-explosions-integrated-comparison.mp3`.
Le master est un montage de l'effet **Mechanical Explosion** de **Spring Spring**, publié
sous **CC0** sur [OpenGameArt](https://opengameart.org/content/mechanical-explosion).
La source et les précisions de provenance sont conservées dans `sources/`.

# Souffle du rayon solaire

`solar-ray-user-v1.ogg` utilise le fichier **Rayon.mp3 fourni par l'utilisateur**, adapté
en un souffle de **0,483 seconde**. Le silence est retiré, la durée est ajustée sans
changer la hauteur, puis une compression légère et une automation du volume soutiennent
le souffle jusqu'à l'extinction du plasma. Des fondus courts évitent les coupures.
Sa durée correspond à
`FX_DURATION - WINDUP`, pour finir avec le visuel du rayon.
Il est préchargé et joué une seule fois à l'émission effective, après la charge de
0,15 seconde. Un tir bloqué ou sans énergie ne le déclenche pas. Il suit le volume
et la coupure des effets sonores.

Le fichier fourni reste intact. Une copie locale est conservée dans
`reference/audio/Rayon.mp3` (hors Git). Le master stéréo 48 kHz, 24 bits est
`solar-ray-user-master-v1.wav`. Reconstruction avec les dépendances de développement :
`python tools/prepare_user_solar_ray.py [chemin-vers-Rayon.mp3]`. Une écoute de trois
émissions est exportée dans `output/solar-ray-user-demo-v1.mp3` et les mesures dans
`output/user-solar-ray-validation.json`. Les anciens souffles synthétiques restent
disponibles comme essais, mais ne sont plus utilisés par le jeu.

# Positionnement stéréo

Le mixeur des effets utilise deux canaux de sortie et 32 voix indépendantes.
Les explosions, avertissements de crocodiles, cristaux, médaillons et obélisques
sont positionnés selon leur abscisse dans le monde, par rapport au héros.
Le panoramique à puissance constante atteint les extrémités gauche/droite à une
demi-largeur de jeu (640 unités), indépendamment de la caméra et du bezel.
Les sons du héros et les annonces de menu restent centrés. Le niveau général des
effets et les gains propres à chaque robot sont conservés, sans modifier la musique.

La voix du rayon commence exactement au centre, puis glisse à puissance constante
jusqu'à l'extrémité stéréo correspondant au sens du tir en 0,32 seconde.
Ce mouvement est étalé sur le souffle pour rester audible malgré l'expansion très
rapide du plasma. Le côté final est conservé jusqu'à l'extinction du son.
Une interruption du rayon arrête sa voix. Les positions des autres sons restent
dans le monde et leur panoramique évolue quand le héros se déplace.
Les voix ne se volent pas leurs canaux ; un grand nombre d'explosions simultanées
ne peut donc pas détourner le son du rayon.

# Activation des pylônes

`pylon-activation-v1.ogg` remplace l'ancien bip des points de sauvegarde. Il est issu
du fichier `pylone.mp3` fourni par l'utilisateur, conservé intact dans
`reference/audio/pylone.mp3` (hors Git). Les silences sont retirés et le tempo est
adapté sans changer la hauteur du son, avec une compression légère, un niveau
ajusté et de courts fondus. Le son dure `obelisk.ACTIVATION_TIME` (1,2 seconde),
de l'activation à la fin de la montée de lumière, puis s'arrête avant la boucle
lumineuse permanente. Il est déclenché une seule fois et positionné en stéréo
à l'abscisse du pylône. Charger un point de sauvegarde déjà activé ne le rejoue pas.

Le master 24 bits / 48 kHz est `pylon-activation-master-v1.wav`. Reconstruction :
`python tools/prepare_pylon_sound.py [chemin-vers-pylone.mp3]`.
Écoute : `output/pylon-activation-demo-v1.mp3` ; mesures :
`output/pylon-activation-validation.json`.

# Mort électrique du héros

`hero-electric-death-v1.ogg` utilise le fichier `shock.mp3` fourni par l'utilisateur.
La source reste intacte dans `reference/audio/shock.mp3` (hors Git). Le début est
resserré et le tempo est ajusté sans modifier la hauteur, avec une compression
légère, un niveau adapté aux autres effets et des fondus courts.
Le master 24 bits / 48 kHz est `hero-electric-death-master-v1.wav`.

Le son dure `hero_death.BEETLE_DURATION` (1,2 seconde) et démarre une seule fois
au début des électrocutions par scarabée, gardien volant, scorpion ou gyrosphère.
Il reste centré sur le héros, respecte le volume et la coupure des bruitages,
et n'est pas relancé par le chargement d'une animation déjà en cours.
Les autres morts conservent leurs sons existants.

Reconstruction : `python tools/prepare_electric_death_sound.py [chemin-vers-shock.mp3]`.
Écoute : `output/hero-electric-death-demo-v1.mp3` ; mesures :
`output/hero-electric-death-validation.json`.

# Tir des scorpions robots

`scorpion-shot-v1.ogg` est adapté de `tirscorpion.mp3` fourni par l'utilisateur,
conservé intact dans `reference/audio/tirscorpion.mp3` (hors Git). Le son est
resserré à `scorpion.RECOIL` (0,22 seconde) sans changer sa hauteur, avec une
attaque de 2 ms, une résonance raccourcie et une sortie de 25 ms. Son niveau
est réduit pour maîtriser les crêtes du fichier original.

Le son démarre une seule fois à l'émission réelle du projectile, avec le flash
et le recul du canon, après la charge. Il est positionné à la bouche du canon
en stéréo par rapport au héros et respecte le réglage des bruitages.
Une charge annulée et le chargement d'un projectile déjà en vol ne le déclenchent pas.
Les temps de charge, de recul et de rechargement du scorpion sont conservés.

Master : `scorpion-shot-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_scorpion_shot.py [chemin-vers-tirscorpion.mp3]`.
Écoute : `output/scorpion-shot-demo-v1.mp3` ; mesures :
`output/scorpion-shot-validation.json`.

# Mort du héros par crocodile

`hero-crocodile-death-v1.ogg` utilise le fichier `criscroco.mp3` fourni par
l'utilisateur, conservé intact dans `reference/audio/criscroco.mp3` (hors Git).
Les longs silences de début et de fin sont retirés. La durée est adaptée sans
changer la hauteur du cri, avec un niveau ajusté et un fondu final de 140 ms.

Le cri démarre une seule fois au début de la mort par crocodile et dure 1,5 seconde,
soit 250 ms de moins que l'animation (`hero_death.DURATION`). Centré sur le héros,
il respecte le volume et la coupure des bruitages. Une sauvegarde d'une mort
déjà en cours ne relance pas le cri. L'avertissement du crocodile reste distinct.

Master : `hero-crocodile-death-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_crocodile_death_sound.py [chemin-vers-criscroco.mp3]`.
Écoute : `output/hero-crocodile-death-demo-v1.mp3` ; mesures :
`output/hero-crocodile-death-validation.json`.

# Entrée du héros dans l'eau

`water-entry-v1.ogg` adapte `eau.mp3` fourni par l'utilisateur. La source est
conservée intacte dans `reference/audio/eau.mp3` (hors Git). Le splash est resserré
sans changer sa hauteur, avec une attaque courte, un niveau ajusté et un fondu de fin.
Il démarre à l'impact dans l'eau et dure `water_death.AMBUSH_TIME` (0,65 seconde).

Le cri `hero-crocodile-death-v1.ogg` prend ensuite le relais à la seconde gerbe
de l'animation, au moment de l'attaque. Il finit vers 2,15 secondes, avant la fin
de la mort aquatique (2,6 secondes). Les deux effets restent centrés sur le héros
et suivent le volume et la coupure des bruitages. Le départ du cri suit le temps
de l'animation : la pause le diffère et charger une attaque déjà passée ne le rejoue pas.

Master : `water-entry-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_water_entry_sound.py [chemin-vers-eau.mp3]`.
Écoute de l'enchaînement : `output/water-death-sequence-demo-v1.mp3` ; mesures :
`output/water-entry-validation.json`.

# Chute mortelle du héros

`hero-pit-death-v1.ogg` adapte `chute.mp3` fourni par l'utilisateur, conservé intact
dans `reference/audio/chute.mp3` (hors Git). Un extrait de 0,9 seconde du début du
cri est utilisé, après retrait du silence, puis ajusté à la chute de 0,75 seconde
sans changer sa hauteur. La voix décroît progressivement dès 0,20 seconde pour
donner une sensation d'éloignement.

Une réverbération stéréo diffuse, amortie dans les aigus, prolonge le cri de
0,25 seconde après la disparition du héros, avec un fondu final. L'effet complet
dure 1 seconde. Le son démarre une seule fois à l'entrée dans l'animation de chute
mortelle, reste centré sur le héros et respecte le réglage des bruitages.
Un chargement d'une chute déjà en cours ne le relance pas. Le son de réapparition
du héros reste distinct.

Master : `hero-pit-death-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_pit_death_sound.py [chemin-vers-chute.mp3]`.
Écoute : `output/hero-pit-death-demo-v1.mp3` ; mesures :
`output/hero-pit-death-validation.json`.

# Destruction des hoplites squelettes

`hoplite-destruction-v1.ogg` adapte `os.mp3` fourni par l'utilisateur, conservé
intact dans `reference/audio/os.mp3` (hors Git). Le bruit d'os est légèrement étiré
sans changer sa hauteur pour couvrir `hoplite.DEATH_TIME` (1 seconde). Le fichier
est suffisamment long pour conserver ses craquements naturels sans répétition.
Le niveau est ajusté et un fondu de 55 ms adoucit la fin.

Le son démarre une seule fois lorsque le rayon détruit un hoplite, au début de
sa désintégration. Il est positionné à l'abscisse du squelette en stéréo par rapport
au héros et respecte le volume et la coupure des bruitages. Des squelettes détruits
simultanément disposent de voix distinctes. Les os déjà au sol et les sauvegardes
chargées ne relancent pas le son.

Master : `hoplite-destruction-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_hoplite_death_sound.py [chemin-vers-os.mp3]`.
Écoute : `output/hoplite-destruction-demo-v1.mp3` ; mesures :
`output/hoplite-destruction-validation.json`.

# Mort du héros sous l'épée d'un squelette

`hero-sword-death-v1.ogg` adapte `epee.mp3` fourni par l'utilisateur, conservé
intact dans `reference/audio/epee.mp3` (hors Git). Le coup d'épée conserve son
attaque avec un fondu d'entrée de 2 ms, un niveau ajusté et une sortie de 60 ms.
L'effet dure une seconde, proche de la durée utile de l'enregistrement original,
avec sa courte résonance et sans modification de hauteur.

Il démarre une seule fois au contact mortel du hoplite, au début de l'animation
de recul du héros. Centré sur le héros, il respecte le volume et la coupure des
bruitages. Charger une mort déjà en cours ne le rejoue pas. La destruction du
squelette conserve son propre bruit d'os.

Master : `hero-sword-death-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_sword_death_sound.py [chemin-vers-epee.mp3]`.
Écoute : `output/hero-sword-death-demo-v1.mp3` ; mesures :
`output/hero-sword-death-validation.json`.

# Confirmation des menus

La palette reprend la synthèse de [Fluvial Strike, `Prototype/menu_sound.gd`](https://github.com/Kraran/FluvialStrike/blob/main/Prototype/menu_sound.gd),
adaptée en Python/Pygame dans `menu_audio.py`. Les sons sont préparés au chargement :

| Événement | Durée | Son / gain de référence |
| --- | --- | --- |
| Déplacement ou réglage | 45 ms | Bip de 1 250 Hz, décroissance rapide, −21 dB |
| Validation | 120 ms | Deux notes montantes, 760 puis 1 140 Hz, −17 dB |
| Retour | 120 ms | Deux notes descendantes, 1 000 puis 660 Hz, −18 dB |
| Action impossible | 140 ms | Son grave de 170 Hz, −17 dB |

Le survol à la souris, les flèches et le stick jouent le déplacement uniquement
si la sélection ou le réglage change, avec un intervalle minimal de 35 ms pour
éviter les rafales (notamment pendant le glissement d'une jauge). Tous ces sons
sont centrés et respectent le volume et la coupure des bruitages. La confirmation
est jouée après l'action pour rester audible quand une nouvelle partie réinitialise
les voix. Un chargement vide/invalide et un échec de sauvegarde jouent le refus.
La licence MIT de Fluvial Strike est conservée dans `sources/FluvialStrike-LICENSE.txt`.
Écoute : `python tools/preview_menu_audio.py`, fichier `output/menu-audio-fluvial-demo.mp3`.

La navigation analogique des menus utilise un seuil d'engagement de 60 % et
un seuil de relâchement de 35 %, avec verrouillage sur l'axe dominant. La première
répétition arrive après 0,5 seconde, puis toutes les 0,22 seconde. Un maintien
s'arrête au bord de la liste ; relâcher et appuyer de nouveau permet de boucler.
Un changement de page avec le stick incliné attend son relâchement. Ces seuils
sont propres aux menus ; les commandes du héros conservent leur zone morte.

# Cri du vautour en piqué

`vulture-dive-cry-v1.ogg` isole le cri central de `vulturcry.mp3`, fourni par
l'utilisateur et conservé dans `reference/audio/vulturcry.mp3` (hors Git).
L'extrait de 7,78 à 10,98 secondes conserve sa vitesse et sa hauteur, avec
filtrage léger, compression douce, niveau harmonisé et fondus de 8 ms / 450 ms.
Il démarre une seule fois au passage de l'avertissement au piqué. Sa position
stéréo suit le vautour ; le volume et la coupure des bruitages sont respectés.
Un avertissement annulé et le chargement d'un piqué en cours ne le relancent pas.

Master : `vulture-dive-cry-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_vulture_cry.py reference/audio/vulturcry.mp3`.
Écoute : `output/vulture-dive-cry-demo-v1.mp3` ; mesures :
`output/vulture-dive-cry-validation.json`.

# Mort des chevaliers en armure

`knight-destruction-v1.ogg` utilise `armure.m4a` fourni par l'utilisateur,
conservé dans `reference/audio/armure.m4a` (hors Git). Les silences sont retirés,
la durée ajustée à `hoplite.DEATH_TIME` (1 seconde) sans changer la hauteur,
avec des fondus de 5 ms et 45 ms et un niveau harmonisé aux autres effets.
Le son démarre une seule fois lors de la destruction d'un chevalier bavarois,
à sa position dans le monde, et respecte le volume et la coupure des bruitages.
Le chargement d'un ennemi déjà mort ne relance pas le son.
Les squelettes grecs conservent `hoplite-destruction-v1.ogg`.

Master : `knight-destruction-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_knight_death_sound.py reference/audio/armure.m4a`.
Écoute : `output/knight-destruction-demo-v1.mp3` ; mesures :
`output/knight-destruction-validation.json`.

# Mort du héros par les lames

`hero-blade-death-v1.ogg` adapte `lames.mp3` fourni par l'utilisateur, conservé
intact dans `reference/audio/lames.mp3` (hors Git). Le fichier contient plusieurs
prises espacées : seule la première est utilisée pour garder un impact unique.
L'attaque est préservée avec un fondu de 2 ms, puis le niveau et la durée sont
ajustés sans changer la hauteur. Un fondu de 80 ms adoucit la fin.

Le son démarre au contact mortel avec les lames, au début du recul et de la trace
de coupure. Il couvre `blade_death.POSE_TIME` (1,1 seconde), avant la fin de la mort
à 1,2 seconde. Centré sur le héros, il respecte le volume et la coupure des effets.
Une sauvegarde d'une mort déjà en cours ne le relance pas.

Master : `hero-blade-death-master-v1.wav` (24 bits / 48 kHz).
Reconstruction : `python tools/prepare_blade_death_sound.py [chemin-vers-lames.mp3]`.
Écoute : `output/hero-blade-death-demo-v1.mp3` ; mesures :
`output/hero-blade-death-validation.json`.


### Précharge du laser de M-16

`m16-laser-charge-v1.wav` : crépitement électrique original synthétisé hors jeu,
0,28 s, PCM mono 48 kHz / 16 bits, crête −9 dBFS. Déclenché une seule fois
0,32 s avant le tir, avec le volume et la spatialisation des effets habituels.
Préparation reproductible : `python tools/prepare_m16_laser_charge.py`.
Analyse : `m16-laser-charge-v1.json`. Aucun fichier utilisateur réutilisé.


### Explosion et impacts de M-16

`m16-explosion-v1.wav` : explosion dédiée de 2 s, dérivée du son de scorpion
avec légère baisse de hauteur, renfort grave et résonances amorties. Crête
−2,5 dBFS, fondu de sortie de 40 ms ; le son des autres robots reste intact.
`m16-laser-impact-v1.wav` : bref crépitement électrique original de 0,13 s,
crête −13 dBFS, joué au point d’impact. Déclenchements rapprochés limités
pour conserver une petite présence sonore. Les deux sons sont préchargés
et utilisent les réglages/positions stéréo habituels.
Préparation : `python tools/prepare_m16_audio.py`. Analyse : `m16-audio-v1.json`.


### Impact laser fourni par l’utilisateur

Le son actif est désormais `m16-laser-impact-user-v1.wav`, dérivé de
`impact.mp3` fourni par l’utilisateur, conservé sans modification sous
`reference/audio/m16-impact-user-v1.mp3`. Le MP3 contient une image de pochette,
qui n’est pas incluse dans la ressource sonore du jeu.

Version de 0,40 s : pré-silence retiré, conservation de l’attaque et d’une courte
résonance, filtrage 75 Hz–10,5 kHz, présence modérée à 2,6 kHz, compression
légère, crête −10 dBFS et fondu de sortie 35 ms. PCM mono 48 kHz / 16 bits,
38 444 octets, préchargé avec spatialisation stéréo par le moteur.
L’ancien crépitement synthétique reste conservé. L’explosion de M-16 ne change pas.
Reconstruction : `python tools/prepare_m16_user_impact.py`.
Analyse et empreinte source : `m16-laser-impact-user-v1.json`.
# Pyroclaste

Le souffle actif est maintenant **`pyroclaste-flame-user-v1.wav`**, issu de
`reference/audio/pyroclaste-flame-user-v1.m4a` fourni par l'utilisateur : mono
48 kHz / 16 bits, 1,53 s, crête −8 dBFS, RMS −19,7 dBFS, 146 924 octets.
Le fichier M4A d'origine reste intact. Début silencieux supprimé, filtrage
65 Hz–12 kHz, égalisation modérée et compression légère, durée adaptée par
tempo à hauteur conservée, fondus de 5/80 ms. Environ 80 % de mémoire décodée
en moins que l'enregistrement original stéréo (deux canaux identiques).
Outil et rapport : `tools/prepare_pyroclaste_user_flame.py` et
`assets/audio/pyroclaste-flame-user-v1.json`. Le son synthétique ci-dessous
reste conservé ; le son du brasier final est inchangé.

`pyroclaste-flame-v1.wav` : souffle de feu mono 48 kHz / 16 bits, 1,7 s,
crête −10 dBFS. `pyroclaste-inferno-v1.wav` : brasier final mono, 5,1 s,
crête −6 dBFS. Génération déterministe hors jeu par
`tools/prepare_pyroclaste_audio.py`, préchargement et spatialisation existants.
La brûlure du héros conserve son son utilisateur ; les sons de M-16 et
des scorpions ordinaires sont préservés.
