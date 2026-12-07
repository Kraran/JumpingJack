# Bilan et sauvegardes entre les niveaux

Chaque niveau terminé affiche un bilan avant de poursuivre : vies restantes, éclats et médaillons ramassés, ennemis vaincus, vies perdues, durée, objets brisés, points du niveau et score total. Le bonus des vies conserve son décompte animé sans consommer les vies réelles.

## Présentation illustrée

Les niveaux ordinaires utilisent le **tableau des trophées A** : six cartes illustrées, grands chiffres dorés, score mis en avant et prochaine étape. Les victoires contre les cinq boss utilisent la **présentation C** : tableau de victoire à gauche et panneau de statistiques à droite. Chaque monde conserve ses décors, matériaux, ennemis et objets. Ces tableaux figent un instant des animations de défaite : Arès à genou, Lohengrin qui se dissipe, M-16 qui explose et Pyroclaste dans son brasier. Ce sont des compositions de présentation séparées ; les acteurs et la géométrie des combats ne sont pas déplacés.

Le décompte dure moins de deux secondes. Un premier appui de validation l’achève immédiatement ; le suivant active le choix sélectionné. Les vies restent affichées à leur valeur réelle et le bonus est explicitement inclus dans le score. Après une sauvegarde réussie, **Continuer** est sélectionné.

Les ornements, panneaux, miniatures, scènes et atlas des chiffres sont préparés avant affichage. Les chiffres utilisent la police DejaVu Serif fournie avec le jeu pour conserver un alignement stable. Le dessin ne décode ni ne transforme ces ressources.

`python tools/preview_level_results.py --native-check` produit dix captures GPU (cinq mondes, deux présentations), deux vues traduites et un rapport de vérification dans `output/level-results-v1/`. Le contrôle mesure les transferts de textures pendant le décompte, avec des données de joueur temporaires.

**Continuer** passe au niveau suivant. **Sauvegarder** ouvre les cinq cases existantes ; une case occupée demande confirmation, avec Annuler sélectionné. Une sauvegarde réussie revient au bilan. Retour depuis les cases revient aussi au bilan. Les boutons fonctionnent au clavier, à la souris et à la manette.

La pause ne propose plus de sauvegarde. Les raccourcis de sauvegarde restent configurables mais ne fonctionnent que depuis le bilan ou ses écrans de sauvegarde. Le chargement rapide conserve sa confirmation et reste disponible pendant une partie. Les sauvegardes déjà présentes restent chargeables.

**Pause → Charger une partie** ouvre les cinq cases. Sélectionner une sauvegarde demande confirmation, avec Annuler sélectionné. Annuler revient aux cases ; Retour depuis les cases revient à la pause. La partie reste figée et le mode démonstration ne se déclenche pas dans ces écrans.

Une nouvelle sauvegarde de fin de niveau conduit au niveau suivant lors du chargement. Les points et le bonus ne sont pas attribués une seconde fois. Score, vies, énergie, médaillons, cycle et admissibilité aux High Scores sont conservés. Après un boss, la transition entre mondes est conservée ; après le niveau 20, le chargement lance le niveau 01 du cycle suivant.

Les niveaux 04, 08, 12, 16 et 20 sont terminés après leur boss : il n’y a pas de sauvegarde supplémentaire avant le combat. Les éclats récupérés dans l’arène et les invocations éliminées participent au bilan ; le boss vaincu compte parmi les ennemis.

Les compteurs restent acquis après une vie perdue, sont propres à chaque joueur et suivent le Rewind. Recommencer un niveau remet son bilan à zéro. En hot seat, la sauvegarde effectuée au bilan enregistre les deux parcours indépendants ; l’autre joueur peut donc conserver son niveau et son point de reprise en cours.

Les écritures atomiques existantes sont conservées. En cas d’échec, la case précédente reste intacte et le joueur peut revenir au bilan, réessayer ou continuer.
