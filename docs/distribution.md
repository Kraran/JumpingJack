# Distribution et empaquetage

## État actuel

- Le jeu se lance depuis les sources : `python main.py`, **Lancer.bat** (Windows) ou **lancer.sh** (Linux / macOS).
- `pyproject.toml` décrit le projet (nom, version, Python ≥ 3.10, dépendances, licence MIT) et configure Ruff. Il ne contient volontairement **ni `[build-system]` ni point d’entrée** : le code est une arborescence plate de modules à la racine, qui n’est pas encore un paquet installable.
- Les dépendances s’installent donc avec `python -m pip install -r requirements.txt` (jeu) ou `requirements-dev.txt` (scripts de prévisualisation vidéo). `pip install .` n’est **pas encore pris en charge** : il demande de structurer le code en paquet.
- La version est définie dans `version.py` ; `pyproject.toml` doit porter le même numéro (un test le vérifie).

## Données du joueur

Le jeu est **entièrement portable**. Toutes les données restent **dans le dossier du jeu** (à côté de `main.py`) : rien n’est écrit dans `%APPDATA%`, `~/.local/share` ou un autre dossier utilisateur.

| Fichier ou dossier | Contenu |
| --- | --- |
| `settings.json` | préférences (langue, volume, plein écran, commandes) |
| `saves/` | les cinq cases de sauvegarde |
| `highscores.json` | les 15 meilleurs scores locaux |
| `captures/` | captures d’écran (F12) |

`settings.json`, les cases de `saves/` et `highscores.json` sont écrits de façon atomique (fichier temporaire unique dans le même dossier, `fsync`, puis remplacement). Ces fichiers sont ignorés par Git. Pour déplacer le jeu, il suffit de **copier tout le dossier**. Un emplacement en lecture seule (par exemple `Program Files`) ne convient pas, **par conception**.

Python peut aussi créer des dossiers `__pycache__/` à côté des modules, toujours dans le dossier du jeu. Les scripts de prévisualisation et les tests, eux, peuvent utiliser le dossier temporaire du système : ce n’est pas le cas du jeu.

Le jeu n’écrit pas lui-même en dehors de son dossier. Des bibliothèques système peuvent toutefois tenir un cache ailleurs, hors de son contrôle : par exemple fontconfig (`~/.cache/fontconfig`) lors de la recherche de polices sous Linux, ou le pilote graphique (cache de shaders). Ce n’est pas de la donnée joueur, et ça ne voyage pas avec une copie du dossier.

## À faire

- **Licence** : MIT, voir `LICENSE`.
- **Paquet installable** : regrouper les modules dans un paquet, ajouter un `[build-system]` et un point d’entrée (`jumping-jack`), puis permettre `pip install .`.
- **PyInstaller** : produire un exécutable Windows autonome (et éventuellement Linux / macOS). Il faudra embarquer `assets/`, **conserver les données du joueur à côté de l’exécutable** (le jeu reste portable) et tester la lecture de l’introduction vidéo. Un dossier en lecture seule ne convient pas. Rien n’est fait pour l’instant.
