# Distribution et empaquetage

## État actuel

- Le jeu se lance depuis les sources : `python main.py`, **Lancer.bat** (Windows) ou **lancer.sh** (Linux / macOS).
- `pyproject.toml` décrit le projet (nom, version, Python ≥ 3.10, dépendances, licence MIT) et configure Ruff. Il ne contient volontairement **ni `[build-system]` ni point d’entrée** : le code est une arborescence plate de modules à la racine, qui n’est pas encore un paquet installable.
- Les dépendances s’installent donc avec `python -m pip install -r requirements.txt` (jeu) ou `requirements-dev.txt` (scripts de prévisualisation vidéo). `pip install .` n’est **pas encore pris en charge** : il demande de structurer le code en paquet.
- La version est définie dans `version.py` ; `pyproject.toml` doit porter le même numéro (un test le vérifie).

## Données du joueur

Aujourd’hui, les données personnelles sont écrites **dans le dossier du jeu** (à côté de `main.py`) :

| Fichier ou dossier | Contenu |
| --- | --- |
| `settings.json` | préférences (langue, volume, plein écran, commandes) |
| `saves/` | les cinq cases de sauvegarde |
| `highscores.json` | les 15 meilleurs scores locaux |
| `captures/` | captures d’écran (F12) |

Ces fichiers sont ignorés par Git. Si le jeu est installé dans un dossier en lecture seule (par exemple `Program Files`), l’écriture échoue. Déplacer ces données vers un dossier utilisateur (`%APPDATA%`, `~/.local/share`) est prévu mais **n’est pas fait**.

## À faire

- **Licence** : MIT, voir `LICENSE`.
- **Paquet installable** : regrouper les modules dans un paquet, ajouter un `[build-system]` et un point d’entrée (`jumping-jack`), puis permettre `pip install .`.
- **PyInstaller** : produire un exécutable Windows autonome (et éventuellement Linux / macOS). Il faudra embarquer `assets/`, choisir un dossier de données utilisateur inscriptible et tester la lecture de l’introduction vidéo. Rien n’est fait pour l’instant.
- **Données du joueur** : écrire dans un dossier utilisateur plutôt que dans le dossier du jeu.
