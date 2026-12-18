# Arès — Le Stratège de bronze, fin du niveau 08

Direction A validée par l'utilisateur : `output/concepts/ares/ares-a-stratege.png`. Dieu grec géant, tête découverte, cheveux courts et barbe, torse nu musclé, cape rouge, épée xiphos et bouclier de bronze au bélier. Le décor et les poses sont des ressources dédiées préparées avec imagegen intégré. Prompts exacts : [ARES-PROMPTS.json](ARES-PROMPTS.json). Les maquettes A/B/C restent conservées ; les sprites réellement chargés sont distincts.

## Combat

La sortie normale du niveau 08 mène à une arène fixe avant le bonus de victoire. Le parcours, son inventaire et ses décors restent conservés. Après la défaite d'Arès, le bonus est attribué une seule fois puis l'Atlas mène à la Bavière, au niveau 09.

Arène identique aux règles actuelles de Sobek : sol y=650, trois plateformes contre le mur gauche à y=525/385/245 et de largeurs 360/300/240 ; estrade x=680..1200, dessus y=550, dalle de 32 unités traversable avec Bas + Saut. Le héros passe au sol devant l'estrade. Arès a 12 PV ; un rayon solaire valide retire un seul PV. Le sol et la plateforme supérieure ne permettent pas de le blesser ; les deux autres plateformes offrent les tirs bas et haut, debout comme accroupi. Contact mortel avec le dieu, protégé par INVI et l'invulnérabilité habituelle.

Le bouclier porté pare une ligne à la fois. Ses changements de garde utilisent désormais 37 images préparées pour la montée et la même séquence inversée pour la descente, sur 0,30 s. Le métal reste rigide ; le bras utilise le morphing local validé. La prise de main passe derrière le bord en garde haute et réapparaît en redescendant. La garde basse couvre aussi le tir accroupi. Repos, tir et invocation disposent de raccords dédiés.

Arès lève son épée pour projeter les boules de feu existantes. Visée suivie puis verrouillée, deux tirs par salve, trois dans la phase de fureur à 6 PV. Les effets d'impact, la mort par brûlure et le son fourni par l'utilisateur sont conservés. Un seul hoplite peut être invoqué : c'est l'ennemi grec existant, avec son alerte de 0,35 s et sa vitesse du profil 08, sans multiplicateur de cycle dans l'arène. Il patrouille sur toute la largeur du sol devant le socle, peut être détruit au rayon sans score, joue sa destruction et son bruitage habituels ; son contact utilise la mort par épée existante. Aucune nouvelle commande ni capacité du héros.

En garde basse, l’épée monte pendant 0,30 s avec 37 images préparées, puis s’enflamme de la garde vers la pointe pendant les 0,30 s suivantes. En garde haute, l’allumage conserve ses 0,60 s. Les flammes oscillent ensuite jusqu’à la fin de la salve. Les 0,85 s d’anticipation et les intervalles de tir restent inchangés. La pointe et le début de lame sont mesurés dans les poses d’origine et utilisent le même recalage des semelles que l’image. Les projectiles partent de cette pointe. Le feu attend la pose de tir après les changements de garde.

`ares-sword-fire-v1.png` réutilise le champ de flammes du jeu : huit étapes d'allumage et huit phases de feu continu par garde. Atlas compact de 1024 × 640 pixels (2,5 Mio RGBA sur GPU, environ 244 Kio sur disque), entièrement préparé par `tools/prepare_ares.py`. Le rendu ajoute seulement un blit ; aucun calcul de texture, rotation ni mise à l'échelle pendant le jeu. Horloges et poses sauvegardées suffisent à reprendre l'animation sans nouveau champ dans les sauvegardes. Contrôles de cette révision : 51 tests Arès/Sobek réussis (`output/ares-sword-tests.log`), GPU sur 720 images sans transfert supplémentaire (`output/ares-sword-gpu.log`). Captures de progression et de départ des tirs sous `output/ares/sword-fire-*.png` et `sword-shot-*.png`. Vidéo de démonstration contrôlée : `python tools/verify_sobek.py --gpu --level 8 --video`, sortie `output/ares/sword-fire-demo.mp4` ; elle montre l'animation et le départ réel des projectiles, sans constituer un essai d'équilibrage.

Le raccord des pieds utilise les deux semelles et le cadrage de la tête comme repères des dessins complets. Le recalage est préparé hors jeu ; les appuis et la taille de la tête sont vérifiés sur les pixels effectivement rendus. La pose agenouillée et ses images de dissipation gardent leur ancrage au socle. Deux ombres de contact discrètes sont préparées dans l'atlas ; les masques de collision sont calculés séparément sur le corps sans ces ombres. La dalle reste à y=550 avec sa collision inchangée. Les captures `feet-before-detail.png` et `feet-after-detail.png` conservent la comparaison de la correction précédente ; `painted-native-review-v1.png` montre les nouveaux gestes dans le rendu réel.

Contrôle du recalage : 52 tests Arès/Sobek réussis, avec mesure des deux semelles sur le marbre rendu dans les 14 poses debout et de transition, parades et ancre des tirs préservées (`output/ares-feet-tests.log`). Direct3D 11 : 720 images plus les 360 images de la vidéo régénérée, zéro transfert supplémentaire de textures (`output/ares-feet-gpu.log`).

Les groupes de trois éclats apparaissent au hasard au sol ou sur une des trois plateformes, sans se déplacer avant collecte complète. Chaque groupe rend 30 énergie, soit le coût d'un rayon. Réapparition après 2 s ; réserve renouvelable même si le héros arrive sans énergie. Les accès restent réalisables sans planage. Les éclats de l'arène n'ajoutent ni score ni éclats au compteur fini du parcours.

## Reprises et cycles

La mort conserve les PV et la phase d'Arès ; une reprise remet les dangers transitoires dans un état sûr, rend 60 énergie et laisse l'introduction protégée. Les vies, le score, les codes et le Game Over suivent le fonctionnement actuel. Un redémarrage explicite reprend le niveau 08 et un nouveau boss à 12 PV lorsque sa sortie est atteinte.

L'état d'Arès est facultatif sous la clé `ares` dans la sauvegarde, distinct de `sobek` pour le 04. Les sauvegardes courantes sans boss restent des parcours ordinaires ; aucune migration de disposition ou réécriture de fichier existant. PV, phase, garde, tir en cours, minion, éclats, générateur et attente sont sauvegardés par joueur. Les explosions de feu restent transitoires et ne passent pas entre joueurs. Une mort par l'hoplite se restaure avec le bon attaquant d'arène.

Aux cycles suivants : mêmes PV, délais, énergie et minion ; vitesse des projectiles 340/374/408 puis plafond, comme Sobek. Les règles de cycles hors arène, le retour 20→01 et les autres fins de monde sont inchangés.

## Voix d'Arès

Mêmes moments que Sobek (détails dans `SOBEK-BOSS.md`) : introduction à l'entrée dans l'arène, fureur à 7 PV sur 12 (tirs ×1,5) puis à 3 PV (×2), défaite au dernier coup, victoire au Game Over dans l'arène. Fichiers `ares-voice-{intro,fury60,fury30,defeat,victory}-v1.ogg`, préparés par `python tools/prepare_boss_voices.py ares DOSSIER` depuis les enregistrements « Ares … _grave_echo.ogg » : mono 44,1 kHz gardé, silences retirés, volume relevé de -24 à -16 LUFS comme Sobek. 17,4 s au total, 154 Ko.

## Ressources et outils

`ares.py` adapte le modèle commun sans dupliquer sa simulation. `ares_art.py` charge le marbre, les consoles et l'atlas d'Arès. `tools/prepare_ares.py` prépare hors rendu un atlas de 20 images comprenant actions, transitions, invocations et défaite, ainsi que les masques et le sol à sa hauteur physique. L'estrade utilise `ares-dais-v2.png`, avec surface horizontale jusqu'aux deux extrémités. Les consoles s'ancrent dans la pile de marbre gauche, jamais dans le ciel. Les images et légendes sont préchargées sur GPU ; aucune transformation de ressource dans le rendu.

Prévisualisation directe isolant réglages, sauvegardes et scores : `python tools/play_sobek.py --level 8`, option `--cycle 2` ou `--cycle 3`. Vérification GPU : `python tools/verify_sobek.py --gpu --level 8`. Audit physique et pilote de combat non protégé : `python tools/verify_sobek.py --level 8`. Captures réelles sous `output/ares/`. La réussite de la géométrie ne constitue pas un verdict sur l'équilibrage humain du combat.

## Contrôles effectués

95 tests ciblés réussis : Arès, non-régression Sobek, Grèce, sauvegardes, hot seat, mort par épée et brûlure (`output/ares-final-tests.log`). Vérifications des parades dans les trois actions et les deux postures du héros, unique point de dégât par rayon, masques liés à l'image rendue, fin de défaite conservant sa dernière pose, son de destruction positionnel, sauvegarde de la mort par l'hoplite, PV entre vies, redémarrage explicite et séparation entre un joueur face à Arès et un autre face à Sobek.

Direct3D 11 : 720 images, zéro transfert supplémentaire de textures, légendes préchargées (`output/ares-gpu.log`, `output/ares-gpu-validation.json`). Les captures `guard_low.png`, `aim.png`, `frontage.png` et `done.png` montrent le rendu réel dans l'arène, distinct des propositions graphiques. Poses, pieds sur le socle, deux bras, supports contre la pile gauche et passage au sol inspectés.

Audit physique : trois plateformes et estrade accessibles sans énergie ni planage. Le pilote de combat non protégé atteint tous les étages ; aux cycles 1/2/3, il finit en Game Over, avec un meilleur reste de 4/9/12 PV pour Arès et 12/6/1 tirs. Aucun cheat. Cela confirme l'exécution de combats et de la deuxième phase, mais ne prouve pas l'équilibrage humain. Rapport `output/ares-gameplay-validation.json`. Le premier essai, où le pilote pouvait rester à esquiver des projectiles lointains sans reprendre son trajet, reste conservé dans `output/ares-gameplay-first-validation.json`. Seul le pilote a été corrigé pour poursuivre la collecte entre menaces réelles ; aucun paramètre du combat n'a été réduit pour le faire gagner.


## Restauration du premier Arès, avec correction des pieds

Version restaurée le 1 décembre 2026 à la demande de l’utilisateur. Sources : `ares-actions-source-v2.png`, `ares-motion-source-v2.png` et `ares-defeat-source-v1.png`. Le modèle revient aux six actions et huit changements de garde d’origine. L’allumage de l’épée, son origine de tir exacte et la correction des appuis sont conservés.

La préparation utilise les facteurs d’échelle fixes d’origine et un déplacement vertical par pose, mesuré sur les deux semelles. Elle ne déforme pas le dessin. Les ombres de contact restent hors des masques physiques. Les essais suivants, dont les sprites peints recalés et les bras articulés, restent conservés mais ne sont plus chargés. Leur état avant restauration est archivé dans `output/ares/rejected-before-restoration-20261201/`.

Contrôles de restauration : `output/ares-original-restoration-tests.log`, `output/ares-original-restoration-gpu.log`. Les essais suivants ont été réalisés dans une branche et un worktree séparés. Leur version finale, validée ensuite par l’utilisateur, est intégrée ci-dessous.


## Intégration de la version animée validée — 1 décembre 2026

La version approuvée au commit local `e60d812` est maintenant utilisée par le
jeu normal au niveau 08, sans lanceur spécial. Elle inclut le morphing de levée
de l’épée, les changements de garde, la correction de la prise de main et le
suivi léger de la tête. Les trois atlas et leurs géométries sont copiés à
l’identique dans `assets/ares-animation/` ; `import-report.json` conserve leurs
empreintes. Le module `ares_animation.py` pilote les poses, tandis que `Ares`
et `AresArt` restent les classes normales de simulation et de rendu. Aucun
module ni sous-classe de jeu d’essai n’est nécessaire à l’exécution.

La tête suit progressivement la hauteur des yeux du héros, de 0 à 8 degrés,
avec un amortissement de 0,16 s et une vitesse maximale de 18 degrés/s. Le suivi
diminue à l’approche du dos et revient au neutre derrière Arès. Ses 25 poses
sont préparées hors jeu et partagées entre les animations du corps. Le rendu
ne crée ni ne transforme de ressource. Le masque du corps suit la tête ; les
parades et les origines de tir restent celles de la version validée.

Le suivi est cosmétique : ses deux valeurs internes sont exclues du document
de sauvegarde. Les sauvegardes courantes conservent exactement leurs clés,
les PV, la phase et les horloges. Le mouvement repart doucement du neutre
après chargement, mort ou changement de joueur. Aucune migration n’est ajoutée.
Les règles de combat, d’énergie, de cycles et de progression restent celles
exposées plus haut.

Contrôle de fidélité : 906 poses de référence exportées du worktree validé,
comparées sur leurs pixels, leurs géométries et leur état de flammes avec le
rendu intégré. 76 tests Arès, Sobek, sauvegardes et hot seat passent. Vérification
GPU du jeu normal : `python tools/verify_ares_animation.py`, rapport
`output/ares-integrated-gpu-validation.json`, captures et vidéo dans
`output/ares/integrated-v1/`. Le scénario contrôlé ne prouve pas l’équilibrage.

L’original avant intégration est conservé dans
`output/ares/integration-backup-20261201/`. Les branches locales de retour et
le worktree d’essai restent intacts. Pour jouer normalement : `python -m jumpingjack`.
Pour atteindre directement le combat avec des données temporaires privées :
`python tools/play_sobek.py --level 8`.


## Correction du raccord sous le bouclier haut

Le masque qui retirait l'ancien bouclier laissait une bande transparente entre
le bord du métal et les lanières de l'armure. La petite zone de 54 × 20 pixels
est maintenant complétée hors jeu avec le cuir de la peinture d'origine en
garde haute. Seules les six dernières poses de montée sont retouchées, dans
les trois postures ; la descente utilise les mêmes images à rebours.

Le reste des pixels reste identique, notamment la main corrigée, la tête,
l'épée et les pieds. Les masques du corps sont recalculés pour la matière
rétablie ; ceux du métal, les timings, les dégâts et les sauvegardes restent
inchangés. Les tests des 906 poses conservent leur référence d'origine, avec
une comparaison séparée pour cette seule zone réparée. Un test contrôle
explicitement l'opacité de la couture sous le bord du bouclier.

Préparation reproductible : `python tools/repair_ares_shield_gap.py`.
Rapport et empreintes avant/après : `assets/ares-animation/shield-gap-fix.json`.
Les ressources précédentes sont conservées dans
`output/ares/shield-gap-before-20261201/`. Les branches et le worktree validés
restent intacts. Captures GPU distinctes : `output/ares/shield-gap-fixed-v1/`,
rapport `output/ares-shield-gap-gpu-validation.json`.


La disparition prématurée des tirs lointains est corrigée : les boules de feu
des boss disposent de 5 s pour atteindre les obstacles, au lieu de la durée
de 2,5 s des lasers ordinaires. Voir `SOBEK-FIREBALLS.md`, section « Portée des
tirs des boss ». Les trajectoires, vitesses et effets d'impact restent identiques.
