# JumpingJack 1.0.1

Cette version complète les bilans illustrés et les sauvegardes entre les étapes avec une conclusion dédiée à chaque cycle.

## Changements

- Bilan de niveau avant les boss des niveaux 04, 08, 12, 16 et 20, avec sauvegarde possible avant l’arène.
- Bilan après boss portant sur les quatre niveaux du monde et le combat, avec les statistiques et les bonus de vies déjà acquis. Le message confirmant l’emplacement sauvegardé ne touche plus le cadre.
- Le Triomphe du Soleil, issu de la proposition A approuvée, après le bilan du monde 5 : panorama des cinq mondes, héros et cape rouge, soleil ailé, médaillons, halo et poussières lumineuses.
- Points du cycle, vies restantes, ennemis vaincus et temps de jeu ; annonce du prochain cycle et du multiplicateur de score réel, plafonné à ×10.
- Score total, vies, énergie, commandes, High Scores, cycles et parcours hot seat conservés. Aucun bonus supplémentaire dans les nouveaux écrans. Les compteurs et l’étape de présentation suivent les sauvegardes et le Rewind.
- Sauvegardes existantes chargeables sans conversion. Les historiques absents de ces anciens fichiers ne sont pas inventés.

## Vérification

Les contrôles locaux couvrent la progression, les frontières de sauvegarde, le chargement à froid, le score, les cycles, le hot seat, le Rewind, les traductions et le packaging. GitHub Actions exécute la suite complète sur Windows/Python 3.13 et Ubuntu/Python 3.10 et 3.13 en processus isolés.

`tools/audit_release.py` vérifie la syntaxe, les ressources graphiques, les paramètres de traduction et l’exclusion des données privées. `tools/preview_level_results.py --native-check` contrôle les quinze bilans des cinq mondes ; `tools/preview_cycle_finale.py --native-check --all-languages` contrôle le Triomphe dans les vingt langues, les marges, les chiffres et les boutons. Ces outils utilisent des données de joueur temporaires et vérifient les transferts de textures pendant les animations.

Les mesures de performance historiques de la v0.9.1 restent documentées dans [RELEASE-0.9.1.md](RELEASE-0.9.1.md) ; elles ne constituent pas une nouvelle mesure de cette version.

## Windows

Extraire l’archive entière puis lancer `JumpingJack.exe`. La somme SHA-256 publiée permet de vérifier le téléchargement. Les préférences, scores, sauvegardes et captures personnels sous `data/` sont exclus de la distribution. Les anciennes compilations et les données de joueur ne sont pas remplacées par la compilation de publication, effectuée dans un dossier isolé sous `build/`.

[Détails des bilans et du Triomphe](level-results.md) · [Historique](CHANGELOG.md)
