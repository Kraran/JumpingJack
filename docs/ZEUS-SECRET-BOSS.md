# Zeus — Le Souverain céleste

Direction A approuvée, sans auréole : cheveux et barbe blancs, laurier doré,
cape ivoire doublée de bleu, bouclier rigide à tête de Méduse et Foudre d’or.
Le combat est un détour de l’Olympe, indépendant d’Arès et de la fin du 08.
Il n’ajoute ni numéro de niveau ni entrée dans l’aide, les codes ou l’attract.

## Accès et retour

Seule la dernière petite plateforme haute avant le temple, `(11820,190,100)`,
donne accès au combat. Le héros doit sauter entièrement au-dessus de l’écran,
dans la zone x=11790..11950, pieds sous y=−4. Le saut réel atteint environ −8,
sans énergie ni planage. Les plateformes hautes des deux premières sections
ne donnent pas accès à Zeus.

La rencontre conserve un instantané complet de l’Olympe, lui-même lié au 08.
Après la défaite et la dissipation de Zeus, le héros revient à `(11870,190)`
sur sa petite plateforme, avec 2,4 secondes de protection. Objets, ennemis,
médaillons et progression du jardin sont restaurés ; score, temps, morts,
énergie et vies gagnés ou dépensés dans le combat sont conservés.

La victoire donne exactement **une vie supplémentaire**, sans coût de score
ni consommation de médaillon. Elle compte Zeus dans les ennemis vaincus, mais
ne déclenche pas la fin du 08, son bonus ni Arès. Un marqueur empêche une
nouvelle entrée pendant cette visite, y compris après restauration ou
redémarrage de l’Olympe. Les cycles suivants ouvrent une nouvelle visite.

## Combat

- 15 PV, un seul point par rayon valide. Deux lignes d’attaque : haute/basse,
  debout ou accroupi, parées alternativement par le bouclier physique, avec
  choix aléatoire et annonce identiques à Arès. Le sol et la plateforme du haut
  ne permettent pas de le blesser.
- Géométrie d’Arès : trois plateformes contre le mur gauche, estrade à droite,
  dessus de dalle traversable avec Bas + Saut et sol continu devant le socle.
- Trois éclats renouvelables sur un des quatre sites existants, nouveau groupe
  après 2 secondes suivant la collecte. Un groupe rend 30 énergie, coût d’un
  rayon. Aucun combat ne dépend des réserves apportées depuis l’Olympe.
- Éclairs issus de la pointe gauche du Foudre, avec charge électrique visible.
  Annonce 1,25 s, suivi pendant 0,5 s puis verrouillage pendant 0,75 s ; visée
  vers le haut du corps pour permettre l’esquive après verrouillage avec les
  commandes actuelles. Deux tirs espacés de 0,4 s, trois à partir de 7 PV.
  Récupération 1,65 s, repos 0,9 s. Impacts électriques sur les surfaces touchées.
  Éclairs jaunes à cœur blanc, halo doré et ramifications irrégulières : douze
  phases à 30 images/s. Charge et impacts assortis, préparés dans les atlas ;
  ce crépitement visuel ne modifie ni trajectoire ni collision.
- Un guerrier squelette grec maximum, invocation annoncée 1,8 s, répétée après
  12 s si le précédent est détruit. Le guerrier patrouille devant l’estrade sur
  tout le sol, vitesse de 390 unités/s et alerte de 0,55 s. Aucun point de
  score pour les invocations.
- Contact et éclairs mortels, avec réaction électrique et bruitage associé ;
  les épées des guerriers conservent leur mort par épée. INVI conserve son rôle.

Les PV et la phase persistent entre les vies ; les dangers sont réinitialisés
et le héros reprend dans l’arène. Le redémarrage explicite de la rencontre
rétablit 15 PV. Game Over demeure définitif. HP, annonces, garde, récupération
des éclats et minion ne sont pas multipliés aux cycles suivants ; vitesse des
éclairs 340/374/408 puis plafond, comme les projectiles d’Arès. La vie offerte
reste une seule vie à chaque victoire, indépendamment du cycle.

## Voix de Zeus

Mêmes moments que les autres boss (détails dans `assets/SOBEK-BOSS.md`) : introduction à l'entrée dans l'arène, fureur à 8 PV sur 15 (tirs ×1,5) puis à 4 PV (×2), défaite au dernier coup, victoire au Game Over dans l'arène. Fichiers `assets/audio/zeus-voice-{intro,fury60,fury30,defeat,victory}-v1.ogg`, préparés par `python tools/prepare_boss_voices.py zeus DOSSIER` : stéréo 44,1 kHz gardé, silences retirés, -16 LUFS (les sources allaient de -11,5 à -16,4). 24,4 s au total, 329 Ko.

## Ressources et état

Les ressources sources sont produites avec imagegen intégré depuis la maquette
approuvée ; originaux et prompts sont conservés dans `assets/zeus`.
`tools/prepare_zeus.py` prépare 37 poses de garde à partir de cinq poses
anatomiques complètes, avec morphing guidé derrière un disque de Méduse rigide.
Le corps fixe provient de la garde haute, qui montre les deux jambes entières.
Le morphing est limité à la région du bras et cesse avant les cuisses : genoux,
jambières et pieds restent d’un seul tenant, y compris quand le bouclier les
découvre. Les 37 images sont comparées pixel par pixel hors de son occultation.
Le visage est fixe dans cet atlas de base ; l’armement reste ancré sur la même main.
Les masques physiques suivent les images affichées, ainsi que l’origine des
tirs. 40 images de dissipation et tous les effets électriques sont préparés.
Aucune création, rotation ou transformation d’image pendant le rendu.

Un atlas complémentaire prépare 25 inclinaisons de tête (0 à 8°) pour chacune
des 37 gardes. Zeus reprend le ciblage d’Arès : regard selon la hauteur du
héros devant lui, retour au neutre derrière, amortissement de 0,16 s et vitesse
maximale de 18°/s, avec interpolation de présentation. Le cou reste raccordé,
le bouclier est recomposé devant le portrait ; les jambes et les pixels hors
de la zone de tête restent ceux de l’atlas original. La silhouette physique
de la tête suit les poses préparées, sans modifier la parade ou le Foudre.
Ce mouvement cosmétique n’ajoute aucun champ aux sauvegardes. Le Rewind
conserve ses valeurs avec le modèle ; la mort et la restauration rétablissent
le regard neutre. Sauvegarde de la version précédente :
`output/zeus-before-head-follow`.

`secret_zeus` mémorise le retour et le verrou de victoire ; `zeus` contient
la simulation du boss. Validation avant restauration, parcours indépendants
en hot seat et prise en compte du Rewind. La sauvegarde reste exclusivement
entre les niveaux ; aucune migration de disposition ou ancien format ajoutée.

## Vérification

- `tests/test_zeus.py` : entrée réelle, gardes, coût et ressources, sortie,
  cadeau unique, persistance, morts, Game Over, hot seat et Rewind.
- `tools/verify_zeus.py` : audit des supports et des sites d’énergie, sans
  ennemis ni planage. `--combat` est un pilote distinct avec dangers actifs,
  énergie initiale nulle et aucune protection.
- `--gpu` : entrée réelle et prévisualisation contrôlée protégée des poses,
  éclairs, invocation, dissipation et retour. Elle vérifie le rendu et les
  ressources résidentes, sans constituer une preuve d’équilibrage.
- `--head` : suivi aux quatre hauteurs et retour au neutre derrière le boss,
  avec les deux gardes et leurs transitions, sur le rendu GPU réel.

Le suivi de tête passe 46 tests ciblés Zeus/Arès/codes ; sa séquence Direct3D11
de 1 080 images ne téléverse aucune texture supplémentaire. Angles mesurés
au sol puis sur les trois plateformes : 8°, 5,53°, 2,77° et 0° ; retour à 0°
derrière. Captures et vidéo : `output/zeus/head-follow`.

La vérification Direct3D11 passe sur 52 images de saut d’entrée puis 750 images
d’animation, sans téléversement tardif de texture. Le retour et l’unicité de
la vie offerte sont vérifiés dans cette séquence.
La suite ciblée de 158 tests (boss, secrets, sauvegardes, hot seat, Rewind,
bilans et attract) passe ; rapport `output/zeus-regressions-final.log`.

Rapports et captures dans `output/zeus`. Les essais bornés d’un pilote ne
prouvent pas l’équilibrage humain de toutes les gardes, graines et cycles.
Le dernier essai sans protection, avec énergie initiale nulle, gagne au cycle 3
en 157,52 s après deux morts ; il perd aux cycles 1 et 2 (Zeus reste à 8 et
1 PV). Le pilote ne constitue donc pas une validation complète de difficulté.
