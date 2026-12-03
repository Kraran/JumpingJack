# Jumping Jack — Les sables d’Horus

Jeu de plateforme développé en **Python / Pygame**, version **0.9.0**. Il réunit **cinq mondes de quatre niveaux** et cinq boss, 20 langues, des commandes configurables, des sauvegardes, un mode deux joueurs à tour de rôle et un mode démonstration automatique. Le déplacement s’inspire du grand saut de Mighty Bomb Jack et la caméra amortie de Hollow Knight, avec sa propre physique.

![Le héros dans le désert égyptien](docs/images/readme/hero-animation-game.png)
![Menu de démarrage](docs/images/readme/menu-title.png)

## Prérequis

- Python **3.10 ou ultérieur** (vérifié sous Python 3.10 et 3.13 ; Windows, Ubuntu).
- Pygame 2.6.1 ou supérieur (voir `requirements.txt`).

## Installation

```bash
git clone https://github.com/Kraran/JumpingJack.git
cd JumpingJack
python -m venv .venv
```

Puis, selon le système :

```bash
# Windows (PowerShell)
.venv\Scripts\python.exe -m pip install -r requirements.txt
# Linux / macOS
.venv/bin/python -m pip install -r requirements.txt
```

`requirements-dev.txt` ajoute les dépendances facultatives des scripts de prévisualisation. `pip install .` n’est pas encore pris en charge (voir [Distribution](docs/distribution.md)) : `pyproject.toml` décrit le projet mais le code n’est pas encore un paquet installable.

## Lancer le jeu

- **Windows** : double-cliquer sur `Lancer.bat`, ou `python main.py`.
- **Linux / macOS** : `./lancer.sh` (ou `python3 main.py`). Le lanceur utilise `.venv/` s’il existe.
- Options utiles : `--windowed` (fenêtre), `--play` (démarrer en jeu), `--level 9` (choisir le niveau), `--headless` (sans écran, pour les tests).

Au premier lancement, le jeu démarre en plein écran Full HD ; **F11** bascule en fenêtre. Les commandes sont configurables dans le menu. Le détail des menus, des options et des codes est dans le [guide du jeu](docs/guide-du-jeu.md).

## Tests

```bash
python -m unittest discover -s tests -v
```

La CI lance chaque module de test dans son propre processus, répartis en 4 groupes : `python tools/run_tests_isolated.py --shard-index 0 --shard-count 4`. Pour les environnements sans écran, définir `SDL_VIDEODRIVER=dummy` et `SDL_AUDIODRIVER=dummy`. La qualité du code est vérifiée avec [Ruff](https://docs.astral.sh/ruff/) : `ruff check .`.

## Données du joueur

Le jeu est **entièrement portable** : toutes les données restent **dans le dossier du jeu**, à côté de `main.py`. Il n’écrit rien dans AppData, ni dans `~/.local/share`, ni ailleurs sur l’ordinateur.

| Fichier ou dossier | Contenu |
| --- | --- |
| `settings.json` | préférences (langue, volume, plein écran, commandes) |
| `saves/` | les cinq cases de sauvegarde |
| `highscores.json` | les 15 meilleurs scores locaux |
| `captures/` | captures d’écran (F12) |

Ces fichiers sont ignorés par Git. Pour déplacer le jeu, il suffit de **copier tout le dossier** : parties, scores, options et captures voyagent avec. Un emplacement en lecture seule (par exemple `Program Files`) ne convient pas, **par conception** : le jeu doit pouvoir écrire à côté de `main.py`.

## Démos et captures

Les démos, vidéos et rapports de validation ne sont plus dans le dépôt : ils sont dans la Release [Démos et captures 0.9.0](https://github.com/Kraran/JumpingJack/releases/tag/demos-v0.9.0), en archive complète ou fichier par fichier.

## Documentation

Tout le reste (guide du jeu, niveaux, mécaniques, équilibrage, rendu, notes de conception) est dans [`docs/`](docs/index.md) :
[présentation](docs/presentation.md) · [guide du jeu](docs/guide-du-jeu.md) · [niveaux et mondes](docs/niveaux-et-mondes.md) · [mécaniques](docs/mecaniques.md) · [rendu et vérifications](docs/technique.md) · [distribution](docs/distribution.md) · [historique des versions](CHANGELOG.md).

## Licence

Distribué sous licence **MIT**, voir [LICENSE](LICENSE). © 2026 Franck Fornasari. La musique *The Lone Flyer* a été créée avec Suno pour le projet ; les prompts et la provenance des images figurent dans [`assets/`](assets/PROMPTS.md).
