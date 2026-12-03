# Cycles successifs de campagne

## Score multiplié par le numéro de cycle

Chaque gain utilise son barème de cycle 1 multiplié par le facteur de cycle :
éclat 10/20/30/40… jusqu’à 100 au cycle 10 et au-delà, médaillon
500/1000/1500… jusqu’à 5 000, ennemis et objets selon leur valeur de base.
Le bonus de fin de niveau entier suit la même règle, y compris les 100 points
par vie restante. Ce facteur est linéaire jusqu’au cycle 10, puis plafonné à
×10 (`balance.cycle_multiplier`). Le numéro de cycle lui-même n’est pas
plafonné. Le HUD, le bilan du niveau et l'animation de décompte des vies
affichent ces montants plafonnés ; le libellé de cycle du HUD garde le numéro réel.

Le multiplicateur est appliqué une seule fois à l'attribution, dans
`Game.award_points`. Les points déjà acquis ne sont jamais remultipliés lors
du passage au cycle suivant, d'une mort ou d'un chargement. Les totaux et le
cycle restent propres à chaque joueur hot seat. Les médaillons donnant une
vie supplémentaire gardent leur fonctionnement actuel ; l'énergie des éclats
et les invocations sans points ne changent pas. Aucun champ de sauvegarde
ni migration supplémentaire.

## Exception Sobek — niveau 04

L'arène de Sobek possède une cadence distincte : boss et crocodile invoqué restent à temps normal, avec une anticipation dédiée de 0,35 s pour ce crocodile. Les tirs de Sobek passent de 340 à 374 puis 408 unités/s aux cycles 1, 2 et 3, puis restent plafonnés. Ses 12 PV, les anticipations, les fenêtres de récupération et le retour des éclats en 2 s restent identiques. Les règles générales ci-dessous continuent à s'appliquer à tous les ennemis ordinaires hors arène. Voir `assets/SOBEK-BOSS.md`.

Après le bilan du niveau 20, Continuer ramène au niveau 01 par l'introduction Atlas de Gizeh. La même partie poursuit son parcours : cycle 1 à vitesse normale, cycle 2 à ×2, cycle 3 à ×3, etc. Le multiplicateur est linéaire, sans multiplication composée entre cycles ni remise à zéro lors d'un changement de monde.

Le temps de simulation des ennemis vivants et de leurs projectiles est multiplié par le numéro du cycle : déplacements, rotations, animations, préparations d'attaque et recharges suivent ce rythme. Exception demandée pour les vautours : leur piqué garde sa vitesse, sa durée et son animation normales, quel que soit le cycle. Leur patrouille, préparation et retour restent accélérés. Les patrouilles paramétrées des scarabées utilisent également ce temps accéléré. Leurs profils de niveau restent inchangés. Le héros, ses sauts, le rayon, l'énergie, les dangers fixes, la caméra, le chronomètre, les décors, les bruitages et les animations de mort conservent leur rythme normal.

Le facteur appliqué à la vitesse des ennemis ordinaires et aux nouveaux gains de score est linéaire jusqu’au cycle 10, puis plafonné à ×10 (`balance.cycle_multiplier`). Le numéro de cycle, le libellé de cycle du HUD et les sauvegardes conservent la valeur réelle ; le « × » du HUD et le décompte des vies affichent le facteur plafonné. Les points déjà acquis ne sont jamais remultipliés. Le contact des scarabées est balayé (`BeetleMotion.hits`, mouvement relatif au héros) comme celui des crocodiles, hoplites et gyrosphères : un scarabée rapide ne peut plus traverser le héros entre deux pas de simulation. Tests : `tests/test_beetle_sweep.py`, `tests/test_score.py`.

Le score, les vies restantes, l'énergie, l'identifiant de partie, les statistiques cumulées et les codes actifs sont conservés. Les bonus du niveau 20 restent attribués une seule fois. Les médaillons déjà pris dans le cycle redeviennent disponibles ; le reliquat de médaillons pour une vie supplémentaire est conservé. Les éclats, ennemis et checkpoints repartent avec le niveau 01 normal. Le Game Over reste définitif pour la partie ; le classement est alors proposé, pas à la fin de chaque cycle. Les parties utilisant des codes restent exclues des High Scores.

`cycle` est enregistré dans chaque parcours sauvegardé et dans les deux parcours indépendants du hot seat. Une sauvegarde actuelle dépourvue de cette métadonnée est interprétée au cycle 1, sans migration de disposition ni réécriture de fichier. Morts, reprises et redémarrages de niveau conservent le cycle ; une nouvelle partie ou un code de démarrage direct repart au cycle 1. Finir le 20 conserve le tour du joueur actif ; les alternances restent liées aux vies perdues.

Le HUD indique `CYCLE n ×n`, avec un libellé traduit. Les chiffres sont dessinés séparément depuis les glyphes préchargés ; changer de cycle ne crée aucune texture pendant le rendu. L'écran du 20 invite à passer au cycle suivant.

Implémentation : `main.py`, `savegame.py`, `cycle_catalog.py`, `localization.py`. Les profils de `balance.py` et la physique du héros restent identiques.

## Vérifications — 30 novembre 2026

- Après l'exception de vitesse du piqué : 34 tests Hollywood/vautours réussis (`output/campaign-cycles-vulture-dive-tests.log`). Un test mesure le même déplacement de piqué et le même temps écoulé aux cycles 1, 2, 3 et 10, puis vérifie que la préparation reste accélérée.
- Les essais physiques mesurent les gardes, gyrosphères et tirs aux cycles 1, 2 et 3, avec le héros et le chronomètre à vitesse normale. Les tests vérifient aussi les passages successifs 20 → 01, l'absence de double bonus, la conservation des ressources et des codes, les sauvegardes avec ou sans métadonnée de cycle, les reprises et les deux parcours hot seat indépendants.
- La régression complète a exécuté 876 tests. Elle a révélé deux tests à corriger : le contrôle de séparation du HUD (80 sous-cas de langue/niveau) signalait le chevauchement de l'indicateur avec le message de vie supplémentaire ; le test de score attendait l'ancienne remise à zéro après le 20. Le HUD a été remonté et cette attente a été actualisée. La suite complète n'a pas été relancée après ces corrections ; les 38 tests des modules affectés (HUD, score, Hollywood/cycles et traductions) ont été réexécutés et réussissent : `output/campaign-cycles-final-tests.log`. Le passage complet initial reste dans `output/campaign-cycles-regression.log`.
- Le rendu GPU vérifie les cycles 1, 2, 3 et 37, avec le message de vie supplémentaire, puis le véritable retour du 20 au 01 via l'Atlas. Aucun nouveau transfert de texture : `output/campaign-cycles-gpu.json`. Captures : `output/campaign-cycle-2-hud.png`, `output/campaign-cycle-completed.png`, `output/campaign-cycle-2-return.png`.

Ces contrôles valident la progression et le multiplicateur de vitesse, pas la possibilité de terminer humainement tous les cycles accélérés.
