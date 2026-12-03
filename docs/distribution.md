# Distribution et empaquetage

## État actuel

- Le jeu se lance depuis les sources : `python -m jumpingjack`, **Lancer.bat** (Windows) ou **lancer.sh** (Linux / macOS).
- Le code est le paquet `jumpingjack/`, et `python -m jumpingjack` le lance depuis le dossier du jeu. À la racine ne restent que les lanceurs, la documentation d’entrée, la licence et la configuration.
- `pyproject.toml` décrit le projet (nom, version, Python ≥ 3.10, dépendances, licence MIT) et configure Ruff. Il ne contient volontairement **ni `[build-system]` ni point d’entrée pip** : un jeu installé dans `site-packages` n’aurait pas de dossier inscriptible à côté de `assets/` pour ses données, ce qui casserait la portabilité.
- Les dépendances s’installent avec `python -m pip install -r requirements.txt` (jeu) ou `-r tools/requirements-dev.txt` (aperçus vidéo et tests).
- La version est définie dans `jumpingjack/version.py` ; `pyproject.toml` doit porter le même numéro (un test le vérifie).

## Données du joueur

Le jeu est **entièrement portable**. Toutes les données restent **dans le dossier du jeu**, rangées dans `data/` : rien n’est écrit dans `%APPDATA%`, `~/.local/share` ou un autre dossier utilisateur.

| Fichier ou dossier | Contenu |
| --- | --- |
| `data/settings.json` | préférences (langue, volume, plein écran, commandes) |
| `data/saves/` | les cinq cases de sauvegarde |
| `data/highscores.json` | les 15 meilleurs scores locaux |
| `data/captures/` | captures d’écran (F12) |

Les préférences, les cases de sauvegarde et les meilleurs scores sont écrits de façon atomique (fichier temporaire unique dans le même dossier, `fsync`, puis remplacement). Ces fichiers sont ignorés par Git. Pour déplacer le jeu, il suffit de **copier tout le dossier**. Un emplacement en lecture seule (par exemple `Program Files`) ne convient pas, **par conception**.

Les versions précédentes écrivaient ces fichiers à la racine : au premier lancement (hors mode `--headless`), `jumpingjack/portable_data.py` les déplace dans `data/` sans jamais écraser un fichier existant.

Python peut aussi créer des dossiers `__pycache__/` à côté des modules, toujours dans le dossier du jeu. Les scripts de prévisualisation et les tests, eux, peuvent utiliser le dossier temporaire du système : ce n’est pas le cas du jeu.

Le jeu n’écrit pas lui-même en dehors de son dossier. Des bibliothèques système peuvent toutefois tenir un cache ailleurs, hors de son contrôle : par exemple fontconfig (`~/.cache/fontconfig`) lors de la recherche de polices sous Linux, ou le pilote graphique (cache de shaders). Ce n’est pas de la donnée joueur, et ça ne voyage pas avec une copie du dossier.

## À faire

- **Licence** : MIT, voir `LICENSE`.
- **PyInstaller** : produire un exécutable Windows autonome (et éventuellement Linux / macOS). Il faudra embarquer `assets/`, **conserver les données du joueur à côté de l’exécutable** (le jeu reste portable) et tester la lecture de l’introduction vidéo. Un dossier en lecture seule ne convient pas. Rien n’est fait pour l’instant.
