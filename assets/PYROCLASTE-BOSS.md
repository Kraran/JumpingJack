# Pyroclaste — le Titan des braises

Boss du monde 5, rencontré après le niveau 20, avant le bonus et le retour au
niveau 01 du cycle suivant. La direction A est conservée : écailles de basalte,
gorge incandescente et deux avant-bras massifs. Accès de test : **BOS5** au menu
de démarrage ; aucune invincibilité, exclusion normale des High Scores.

## Dessin et animation

La tentative avec bras découpés a été rejetée et n'est pas chargée. La version
active utilise cinq dessins du personnage entier : garde basse aux genoux,
deux positions intermédiaires, pose au ventre et garde croisée haute. Les bras
ne sont jamais des pièces articulées séparées. Le morphing guidé reprend
l'algorithme de champs de lignes utilisé pour Arès, avec déplacement local
limité à 12 pixels ; 25 images sont préparées hors jeu. Tête, pieds et queue
hors zone mobile gardent exactement les mêmes pixels.

Une pose entière avec bouche ouverte fournit les images de préparation du
souffle. Le cou reste en recouvrement derrière la tête. 25 inclinaisons de
−36° à +36° et neuf étapes de bouche sont préparées dans un atlas séparé ; les
silhouettes physiques sont issues des mêmes images que le rendu. Les pieds
utilisent leur ligne opaque réelle (467 pixels natifs), sans normalisation
différente selon la pose. Le torse pulse en orange avant la flamme.
La lumière du torse est occultée par les avant-bras, y compris pendant le
changement de garde. Pour rester lisible bras levés, la charge lumineuse suit
les fissures réellement visibles sous la garde (sternum inférieur/abdomen)
et à la base du cou. Chaque pose utilise sa propre zone émissive, avec une
pulsation chaude plus large autour de ces fissures. Les bras restent opaques.
Préparation des 25 poses et 16 intensités :
`tools/prepare_pyroclaste_readable_chest.py`, atlas recadré
`chest-glow-readable-v3.png`. La lueur est dessinée avant la tête mobile ; sa
bordure haute s'estompe progressivement pour supprimer la bande lumineuse
horizontale sous la mâchoire pendant le souffle en garde haute. L'annonce
lumineuse du torse sous les bras reste visible. Aucun masque ni traitement
d'image dans le rendu. Contrôle du souffle haut sur cinq inclinaisons :
`output/pyroclaste/upper-glow-fixed-v3/`.
Contrôle GPU des gardes basse, mobile et haute :
`output/pyroclaste/readable-chest-v2/`. Les versions antérieures sont conservées.

Sources, prompts image_gen intégré et atlases : `assets/pyroclaste/whole-poses-v3/`.
Préparation : `tools/prepare_pyroclaste_morph.py` et `tools/prepare_pyroclaste_fire.py`.
Les sources initiales et la tentative rejetée sont conservées. Aucune création,
rotation ni transformation d'image dans le rendu GPU : textures résidentes et
géométrie de dessin seulement. La flamme utilise désormais 24 images de
turbulence à 30 images/s : les ondulations se déplacent de la bouche vers
l'avant du jet. Un second atlas d'extrémités irrégulières, avec huit bandes
de distance, remplace la coupe rectangulaire au point d'arrêt. Des filaments
et des volutes s'effacent progressivement ; une gerbe de feu animée apparaît
au contact réel d'un mur, d'une plateforme ou du sol. Les collisions, la portée
et les timings restent identiques. Préparation reproductible hors jeu :
`tools/prepare_pyroclaste_flame_v4.py`. Ressources : `flames-v4.png`,
`flame-tips-v4.png`, `flames-v4.json`, sous `assets/pyroclaste/`.
Le raccord utilise un recouvrement de 128 pixels natifs et un fondu de la
texture résidente, sans création d'image. Rapports et vidéo de cette retouche :
`output/pyroclaste/flames-v4-final/` ; les huit tests du modèle restent dans
`output/pyroclaste/flames-v4-tests.log`.
Vérification de la retouche : 360 images Direct3D 11, aucun nouveau transfert
de texture ; huit tests du modèle réussis. Les sources de simulation, de
sauvegarde et de progression restent identiques à la version précédente.

La version précédente et sa préparation sont conservées ; la copie du code
avant cette retouche figure dans `output/pyroclaste/before-flame-refinement-20261202/`.

## Combat

- 15 PV ; chaque rayon solaire retire au plus un PV. Le passage à 7 PV annonce
  la seconde phase et raccourcit seulement l'intervalle d'invocation.
- Garde haute/basse choisie par le générateur déterministe commun ; aucune
  nouvelle commande. Parades physiques par les avant-bras, tir debout et
  accroupi depuis les deux plateformes intermédiaires. Sol et plateforme
  supérieure ne permettent pas de blesser Pyroclaste. Le changement de garde
  attend un rayon engagé et la préparation/émission du souffle.
- Préparation du souffle : 2 s, visée mobile au début, verrouillage des 0,95
  dernières secondes. La tête reste orientée pendant l'émission et revient
  ensuite doucement au repos ; elle ne se retourne jamais vers l'arrière.
- Souffle continu pendant 1,45 s, front progressif à 950 unités/s, portée 1024,
  arrêté par le premier mur ou objet solide. L'enveloppe des dégâts s'élargit
  progressivement avec la flamme. Récupération 2 s, attente du souffle 3,8 s.
- Deux scorpions robots existants maximum, invocation annoncée 2 s au sol ;
  l'apparition attend si le héros se trouve à moins de 245 unités. Première
  invocation après 5 s, puis 10 / 8,5 s selon la phase. Patrouille sur le sol
  entier devant l'estrade ; charge 1,1 s, recharge 2,8 s, délai initial 1,2 s.
  Leur IA, animation, destruction, laser et mort électrique de contact restent
  ceux des scorpions. Leurs tirs utilisent la mort laser existante.
- Contact avec le titan et souffle : mort par brûlure avec l'animation et le
  son utilisateur existants. INVI protège des attaques et du contact, pas des
  chutes. La défaite du titan déclenche un brasier de 4,8 s, son dédié de 5,1 s,
  puis la victoire après 5,2 s. Les dangers sont supprimés dès le coup final.

Le souffle utilise désormais l'enregistrement utilisateur `lanceflammes.m4a`,
conservé intact dans `reference/audio/pyroclaste-flame-user-v1.m4a`. La version
de jeu `assets/audio/pyroclaste-flame-user-v1.wav` dure 1,53 s (émission et
relâchement), mono 48 kHz / 16 bits, crête −8 dBFS. Départ silencieux retiré,
filtrage et compression modérés, adaptation de durée sans changement de hauteur,
fondus courts contre les clics. Déclenchement unique au début du souffle et
spatialisation existante conservés. Préparation reproductible :
`tools/prepare_pyroclaste_user_flame.py`. L'ancien souffle synthétique et le
brasier final sont préservés.

## Voix de Pyroclaste

Mêmes moments que les autres boss (détails dans `SOBEK-BOSS.md`) : introduction à l'entrée dans l'arène, fureur à 8 PV sur 15 (flammes ×1,5) puis à 4 PV (×2), défaite au dernier coup, victoire au Game Over dans l'arène. Trois enregistrements seulement : l'introduction sert aussi pour la victoire, et la réplique de fureur pour les deux seuils (`SHARED_LINES` de `jumpingjack/boss_voices.py`). Fichiers `pyroclaste-voice-{intro,fury60,defeat}-v1.ogg`, préparés par `python tools/prepare_boss_voices.py pyroclaste DOSSIER` depuis « Pyroclaste intro et Victoire », « Pyroclaste 60 et 30 » et « Pyroclaste Defaite » : image de pochette retirée, format gardé (intro et défaite en stéréo, fureur en mono), silences retirés, -16 LUFS (les sources stéréo étaient à -8 et -9,6, avec un pic au-dessus de 0 dB). 20 s au total, 219 Ko.

## Arène, énergie et reprise

Écran fixe, plateformes contre le mur gauche à y=525/385/245, largeurs
360/300/240, sol à 650 ; estrade de droite traversable devant, dessus normal
à 550 permettant saut et descente. Le décor vient du belvédère d'Hollywood,
avec les collines et Los Angeles au coucher du soleil. Le bord du mur peint
est ajusté au mur physique. Pas de plateforme ni de ressources à droite.

La colline portant le panneau Hollywood est corrigée dans
`assets/pyroclaste/arena-grounded-v1.png` : ses pentes rocheuses et la végétation
descendent jusqu'aux contreforts de la vallée derrière la balustrade. Il n'y a
plus de ciel sous la colline. Le sol conserve son raccord à 975 pixels natifs.
Le dessin source et le prompt image_gen intégré sont conservés dans
`arena-grounded-source-v1.png` et `arena-grounded-prompt-v1.json` ; préparation
par `tools/prepare_pyroclaste_grounded_arena.py`. Les anciens décors restent
présents. Captures et rapport GPU : `output/pyroclaste/grounded-hill-v1/`.

L'appui sur l'estrade est mesuré depuis sa dalle opaque : intervalle natif
95–761 sur l'image de 780 pixels. Les rochers à gauche et les angles arrondis
ne constituent plus des appuis à hauteur du plateau. La marge de chevauchement
du corps est compensée afin que le centre des pieds reste sur la pierre
visible (environ x=743,3 à 1187,3). Le dessin, le sol devant le socle et les
autres boss restent inchangés. La référence logique de la plateforme dans les
sauvegardes est conservée, sans migration. Préparation reproductible :
`tools/prepare_pyroclaste_dais_geometry.py` ; contrôle des deux côtés et des
sauts/descentes : `output/pyroclaste/dais-collision-v1/`.

Trois éclats sur l'un des quatre sites aléatoires (sol ou plateformes) :
3×10 énergie, coût d'un rayon 30, réapparition 2 s après collecte entière.
La géométrie reste accessible sans planage et sans énergie. Énergie normale
de reprise : 60. Les 15 PV ne créent donc aucune pénurie irréversible.

Les PV et la phase restent acquis entre les vies. Les minions et attaques sont
réinitialisés à la reprise sûre ; Game Over définitif inchangé. Le redémarrage
explicite du niveau recommence le boss à 15 PV. L'état facultatif `pyroclaste`
enregistre aussi garde, tête, tir en cours, invocation et scorpions ; chaque
joueur hot seat conserve sa partie. Aucune migration ni modification des
sauvegardes existantes. Score, vies, codes et parcours continuent après le 20.

## Cycles et vérifications

PV, ressources, anticipations, souffle, minions et récupération ne sont pas
multipliés aux cycles suivants. La règle générale ×cycle hors arène est
inchangée. Un combat plus rapide n'est pas ajouté sans validation.

`tests/test_pyroclaste.py` vérifie les gardes selon les orientations de tête,
bouche ouverte/fermée, les collisions, les 15 coups, les décès, les reprises,
les sauvegardes pendant le souffle et la séparation des joueurs. Le contrôle
physique sans ennemis et le pilote de combat non protégé restent distincts.
`tools/verify_pyroclaste.py --gpu` utilise INVI et des placements contrôlés
uniquement pour le rendu : cela ne prouve pas l'équilibrage humain.

Rapports, captures réelles et vidéo : `output/pyroclaste/whole-poses-v3/`.
Tests ciblés : `output/pyroclaste/tests-v3-final.log`. L'équilibrage fin à la
manette reste à apprécier en jeu.

Contrôle final : 153 tests ciblés réussis (boss 1–5, codes, sauvegardes,
hot seat et projectiles), et 900 images Direct3D 11 avec zéro nouveau
transfert de texture. Les cinq surfaces sont atteintes avec la vraie physique,
sans énergie ni planage. Le pilote initial gagnait une des trois rencontres ;
le dernier pilote, graine fixe 20201202 et énergie initiale zéro, perd ses trois
vies avec un PV restant au titan en 73,72 s, identiquement aux cycles 1/2/3.
Ce dernier résultat vérifie l'absence de multiplication du boss, pas un taux
de victoire humain. Les anciens essais restent dans `gameplay-initial-seeds.json`.
