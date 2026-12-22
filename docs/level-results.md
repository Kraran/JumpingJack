# Bilan et sauvegardes entre les niveaux

Chaque niveau terminé affiche un bilan avant de poursuivre : vies restantes, éclats et médaillons ramassés, ennemis vaincus, vies perdues, durée, objets brisés, points du niveau et score total. Le bonus des vies conserve son décompte animé sans consommer les vies réelles.

## Présentation illustrée

Les niveaux ordinaires utilisent le **tableau des trophées A** : six cartes illustrées, grands chiffres dorés, score mis en avant et prochaine étape. Les victoires contre les cinq boss utilisent la **présentation C** : tableau de victoire à gauche et panneau de statistiques à droite. Chaque monde conserve ses décors, matériaux, ennemis et objets. Ces tableaux figent un instant des animations de défaite : Arès à genou, Lohengrin qui se dissipe, M-16 qui explose et Pyroclaste dans son brasier. Ce sont des compositions de présentation séparées ; les acteurs et la géométrie des combats ne sont pas déplacés.

Le décompte dure moins de deux secondes. Un premier appui de validation l’achève immédiatement ; le suivant active le choix sélectionné. Les vies restent affichées à leur valeur réelle et le bonus est explicitement inclus dans le score. Après une sauvegarde réussie, **Continuer** est sélectionné.

Les ornements, panneaux, miniatures, scènes et atlas des chiffres sont préparés avant affichage. Les chiffres utilisent la police DejaVu Serif fournie avec le jeu pour conserver un alignement stable. Le dessin ne décode ni ne transforme ces ressources.

`python tools/preview_level_results.py --native-check` produit quinze captures GPU (niveau ordinaire, niveau avant boss et boss dans les cinq mondes), deux vues traduites et un rapport de vérification dans `output/level-results-v1/`. Le contrôle mesure les transferts de textures pendant le décompte, avec des données de joueur temporaires.

**Continuer** passe au niveau suivant ou entre dans l’arène si le boss du monde reste à combattre. **Sauvegarder** ouvre les cinq cases existantes ; une case occupée demande confirmation, avec Annuler sélectionné. Une sauvegarde réussie revient au bilan. Retour depuis les cases revient aussi au bilan. Les boutons fonctionnent au clavier, à la souris et à la manette.

La pause ne propose plus de sauvegarde. Les raccourcis de sauvegarde restent configurables mais ne fonctionnent que depuis le bilan ou ses écrans de sauvegarde. Le chargement rapide conserve sa confirmation et reste disponible pendant une partie. Les sauvegardes déjà présentes restent chargeables.

**Charger une partie** présente la sauvegarde automatique en tête des cinq cases manuelles. Elle est présélectionnée si elle est disponible. Depuis la pause, le jeu demande confirmation avant de remplacer la partie en cours. **Annuler** ramène à la liste et **Retour** à la pause.

Le jeu enregistre la progression dans `autosave.json` dès le bilan, avant même de choisir **Continuer**. Les niveaux secrets sans bilan enregistrent la reprise au point de retour après leur réussite. Cette case unique est partagée entre les parties. Les raccourcis de sauvegarde rapide restent associés aux cinq cases manuelles.

Une nouvelle sauvegarde de fin de niveau conduit à l’étape suivante lors du chargement : niveau suivant ou arène du boss. Les points et le bonus ne sont pas attribués une seconde fois. Score, vies, énergie, médaillons, cycle et admissibilité aux High Scores sont conservés. Après un boss, la transition entre mondes est conservée ; après Pyroclaste, le chargement lance le niveau 01 du cycle suivant.

Les niveaux 04, 08, 12, 16 et 20 affichent d’abord leur bilan de niveau A, avec sauvegarde possible avant le combat. Le bonus du niveau et des vies est attribué à cette frontière, une seule fois. La victoire sur le boss affiche ensuite le bilan C du monde entier : objets des quatre niveaux, invocations et boss vaincus, temps, vies perdues et points cumulés. Les vies restantes et le score total gardent leur valeur réelle. Les bonus de vies déjà gagnés dans ce monde sont inclus et présentés dans le décompte, sans nouveau gain. Le message confirmant l’emplacement sauvegardé garde une marge au-dessus du bas du panneau.

Les compteurs restent acquis après une vie perdue, sont propres à chaque joueur et suivent le Rewind. Recommencer un niveau remet son bilan à zéro ; les actions de la tentative précédente restent dans les totaux du monde, comme leurs points restent dans le score. Les totaux du monde sont remis à zéro à l’entrée du monde suivant, y compris au retour en Égypte d’un nouveau cycle. En hot seat, la sauvegarde effectuée au bilan enregistre les deux parcours indépendants ; l’autre joueur peut donc conserver son niveau et son point de reprise en cours.

Les écritures atomiques existantes sont conservées. En cas d’échec, la case précédente reste intacte et le joueur peut revenir au bilan, réessayer ou continuer.

Les sauvegardes existantes sans compteurs de monde restent chargeables sans conversion. Leur historique antérieur absent n’est pas reconstitué ; le cumul disponible se poursuit à partir du point sauvegardé.

## Fin de cycle — Le Triomphe du Soleil

Après le bilan du monde 5, **Continuer** ouvre le Triomphe du Soleil approuvé : panorama des cinq mondes à l’aube, héros et cape rouge, soleil ailé, médaillons, cadres de pierre et panneaux dorés. Des poussières lumineuses et un léger halo animent cette scène de présentation. Les statistiques et les boutons sont affichés par le jeu, avec des marges à l’intérieur des cadres et des textes ajustés aux vingt langues. La confirmation de sauvegarde remplace temporairement le sous-titre, sans toucher le bord inférieur.

Le bilan de cycle présente ses points, les vies réellement restantes, les ennemis vaincus et le temps de jeu. Les compteurs additionnent les vingt niveaux et les cinq boss ; les actions des tentatives recommencées restent comptées avec leurs points. Aucun gain supplémentaire n’est attribué dans cet écran. Le score total de la partie, l’énergie, les vies et les parcours indépendants du hot seat restent conservés.

L’annonce indique Gizeh, le numéro du prochain cycle et le multiplicateur de score réel, plafonné à ×10. Le premier appui termine le décompte ; le suivant active **Continuer** ou **Sauvegarder**. Continuer lance l’introduction du cycle suivant puis le niveau 01. Le cumul de cycle est alors remis à zéro, le score total reste acquis.

Charger une sauvegarde prise au bilan de Pyroclaste présente le Triomphe du Soleil. Charger une sauvegarde prise au Triomphe reprend au niveau 01 du cycle suivant, sans répéter les gains. Les nouveaux compteurs et l’étape de présentation sont enregistrés séparément pour chaque joueur et suivent le Rewind. Les sauvegardes plus anciennes restent chargeables ; un historique de cycle absent n’est pas inventé.

`python tools/preview_cycle_finale.py --native-check --all-languages` vérifie les marges des textes et chiffres dans les cadres, les vingt langues, les messages de sauvegarde, le plafond de score et les transferts de textures. Les captures en jeu et le rapport sont dans `output/cycle-finale-review/`.
