# JumpingJack 1.0.0

La version 1.0.0 réunit la campagne de vingt niveaux et cinq boss avec les nouvelles sauvegardes entre les niveaux et leurs bilans illustrés. Le numéro affiché au chargement, dans À propos et dans l’exécutable Windows est défini dans `jumpingjack/version.py` ; `pyproject.toml` utilise la même valeur.

## Changements

- [Bilans et sauvegardes](level-results.md) : tableau des trophées dans les niveaux ordinaires, victoire mise en scène après les boss, décompte animé et prochaine destination.
- Sauvegarde uniquement depuis le bilan, reprise au niveau suivant sans duplication des points, préservation des parcours indépendants et des cases existantes.
- Chargement depuis la pause, confirmation et retour cohérents, volume musical de pause conservé, aucun déclenchement de la démonstration.
- Chargement à froid corrigé et testé sans lancer une nouvelle partie auparavant.
- Commentaires actualisés ; aide et bilans contrôlés dans les vingt langues, avec vérification des alias anglais et des paramètres de formatage.

## Vérification

`tools/audit_release.py` vérifie la syntaxe, les ressources graphiques, les paramètres de traduction et l’exclusion des données privées. Les tests de non-régression couvrent les sauvegardes, le scoring, les commandes, les boss, le hot seat, les cycles, les traductions et le rendu. La suite complète est exécutée par GitHub Actions sur Windows/Python 3.13 et Ubuntu/Python 3.10 et 3.13, en processus isolés.

`tools/preview_level_results.py --native-check` contrôle les deux présentations dans les cinq mondes sur le rendu GPU. Les rapports et captures de contrôle sont générés sous `output/` avec des données de joueur temporaires. Les contrôles antérieurs de fidélité et de chargement restent documentés dans [RELEASE-0.9.1.md](RELEASE-0.9.1.md) ; leurs mesures correspondent à cette version antérieure.

## Distribution Windows

Extraire l’archive entière puis lancer `JumpingJack.exe`. Le fichier SHA-256 publié permet de vérifier l’archive. Les préférences, scores, sauvegardes et captures personnels restent sous `data/`, à côté du jeu, et ne sont pas inclus dans la distribution.

`Compiler.bat` permet de reconstruire le jeu depuis le dépôt. La compilation de publication utilise un dossier isolé sous `build/`, sans remplacer les anciennes compilations ni toucher aux données de joueur. La release contient l’archive Windows, sa somme SHA-256 et les notes de version.
