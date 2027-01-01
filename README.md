# Jumping Jack — Les sables d’Horus

Jeu de plateforme développé en **Python / Pygame**, version **1.4.1**. Il réunit **cinq mondes de quatre niveaux**, cinq boss principaux, des niveaux secrets et deux boss cachés. Le jeu propose 20 langues, des commandes configurables, des sauvegardes, deux modes multijoueurs locaux (à tour de rôle ou simultané) et un mode démonstration automatique. Le déplacement s’inspire du grand saut de Mighty Bomb Jack et la caméra amortie de Hollow Knight, avec sa propre physique.

[Télécharger JumpingJack 1.4.1 pour Windows](https://github.com/Kraran/JumpingJack/releases/tag/v1.4.1) · [Nouveautés de la v1.4.1](docs/RELEASE-1.4.1.md)

**Bande-annonce du jeu** — cliquez sur la vignette pour la regarder sur YouTube.

[![Regarder la bande-annonce de Jumping Jack sur YouTube](https://img.youtube.com/vi/xNZpah8ibtU/hqdefault.jpg)](https://www.youtube.com/watch?v=xNZpah8ibtU)

**Commandes temporelles :** maintenir Guide + croix gauche pour le Rewind (15 secondes d’historique), ou Guide + croix droite pour l’avance rapide ×3. Leur utilisation exclut la partie des High Scores. [Fonctionnement et sauvegardes](docs/time-control.md).

**Bilans et sauvegardes :** chaque niveau possède son bilan, y compris avant les boss des niveaux 04, 08, 12, 16 et 20. Après le boss, le bilan résume le monde entier. Le chargement reprend à l’étape suivante. Après Pyroclaste, le **Triomphe du Soleil** célèbre le cycle accompli avant le retour à Gizeh. [Fonctionnement des bilans](docs/level-results.md).

**Sauvegarde automatique** — Le jeu actualise une case dédiée à chaque fin de niveau et après chaque boss vaincu. En duo simultané, la progression de l’un ou de l’autre déclenche cette sauvegarde et enregistre les deux parcours. Dès qu’une sauvegarde automatique valide existe, **Continuer** apparaît en tête du menu principal pour la reprendre directement. Cette case est commune à toutes les parties. Pour retrouver un autre parcours, choisissez **Charger une partie** puis l’une des cinq cases manuelles.

Le paysage et le nom du monde au menu suivent la sauvegarde valide la plus récente, manuelle ou automatique. Une victoire sur un boss principal affiche le monde suivant. Sans sauvegarde, le menu s’ouvre en Égypte.

**Préréglage RetroBat :** dans Configuration → Commandes, choisir **Profil RetroBat** pour appliquer les raccourcis avec Guide, les touches clavier et la navigation correspondante. Les affectations existantes sont conservées tant que ce profil n’est pas appliqué. [Toutes les commandes](docs/retrobat-controls.md).

![Le héros dans le désert égyptien](docs/images/readme/hero-animation-game.png)
![Menu de démarrage](docs/images/readme/menu-title.png)

## Prérequis

- Python **3.10 à 3.13** (vérifié sous Python 3.10 et 3.13 ; Windows, Ubuntu). Pygame 2.6 ne s’installe pas encore sur Python 3.14 et plus.
- Pygame 2.6.1 ou supérieur (voir `requirements.txt`).

## Installation

Sous Windows, `Lancer.bat` s’occupe de tout : au premier lancement, il crée `.venv` avec Python 3.10 à 3.13 et y installe les dépendances. Pour le faire à la main :

```bash
git clone https://github.com/Kraran/JumpingJack.git
cd JumpingJack
# Windows (PowerShell) : py -3.13 choisit une version compatible même si « python » est plus récent
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
# Linux / macOS
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Pygame 2.6 ne fournit des paquets précompilés que jusqu’à Python 3.13 : avec Python 3.14 ou plus récent, son installation échoue.

`tools/requirements-dev.txt` ajoute les dépendances facultatives des scripts de prévisualisation et des tests. Le jeu ne s’installe pas avec `pip install .` : il est portable et se lance depuis son dossier (voir [Distribution](docs/distribution.md)).

## Lancer le jeu

- **Windows** : double-cliquer sur `Lancer.bat`, ou `python -m jumpingjack`.
- **Linux / macOS** : `./lancer.sh` (ou `python3 -m jumpingjack`). Le lanceur utilise `.venv/` s’il existe.
- Options utiles : `--windowed` (fenêtre), `--play` (démarrer en jeu), `--level 9` (choisir le niveau), `--headless` (sans écran, pour les tests).

Au premier lancement, le jeu démarre en plein écran Full HD ; **F11** bascule en fenêtre. Les commandes sont configurables dans le menu. Le détail des menus, des options et des codes est dans le [guide du jeu](docs/guide-du-jeu.md).

## Jouer à deux en simultané

Dans **Nouvelle partie → Deux joueurs simultanés**, choisissez la difficulté commune avec **← / →**, la manette ou la souris avant de valider. Novice donne 5 vies par joueur, Normal 3 et Vétéran 1 avec un départ au cycle 2. Chacun conserve son score, ses vies, sa jauge solaire, ses médaillons et ses points de reprise. Le premier qui ramasse un objet ou abat un ennemi en reçoit les bénéfices. Les objets et les ennemis restent communs même si les joueurs arrivent à des moments différents dans le niveau.

| Action | Jack, à gauche | Jenny, à droite |
| --- | --- | --- |
| Déplacement | Q ou A / D | ← / → |
| S’accroupir | S | ↓ |
| Sauter ou maintenir pour planer | Z ou W | ↑ |
| Tir solaire | E | Ctrl ou 0 du pavé numérique |
| Descendre d’une plateforme | Bas + saut | Bas + saut |

Sur « Deux joueurs simultanés », choisissez la difficulté puis cliquez sur **Tirs alliés** ou appuyez sur **F** ou **RT** pour changer ce réglage. Les tirs alliés sont activés par défaut en Normal et Vétéran, désactivés en Novice. Un rayon solaire qui touche le partenaire lui fait perdre une vie avec l’animation de brûlure. Les sauvegardes conservent ce choix.

Une manette seule commande Jenny. Avec deux manettes, la première commande Jack et la seconde Jenny. Les touches du clavier restent actives pour les deux joueurs. Échap ou Start met les deux joueurs en pause et permet de reprendre. En pause, Entrée ou le bouton de confirmation revient au menu.

Dans la même zone, l’écran se divise dès que l’écart entre Jack et Jenny dépasse les trois quarts de la largeur ou de la hauteur de l’écran. La vue fusionne dès qu’ils reviennent dans ces limites. Dans des zones différentes, chacun garde sa moitié d’écran. Les bilans avancent automatiquement après trois secondes, ou plus tôt avec la touche de saut du joueur concerné. Chacun peut changer de monde indépendamment. Si l’un des joueurs perd sa dernière vie, l’autre continue en plein écran.

**Comment rejoindre un boss ?** Aux niveaux 04, 08, 12, 16 et 20, chaque joueur atteint lui-même la sortie du niveau. Après son bilan, le premier entre dans l’arène. Le second le rejoint après son propre bilan, avec le boss dans son état actuel. Si le boss est déjà vaincu, le second passe directement au voyage ou au bilan de fin de cycle. Une réapparition ne réinitialise pas le combat de l’autre joueur.

**Sauvegarder le duo** — Appuyez sur **F5** pendant la partie, ou faites pause puis utilisez le bouton de tir. Choisissez une des cinq cases manuelles. Si la case est occupée, confirmez son remplacement. Les deux parcours sont enregistrés ensemble, même dans deux mondes différents.

**Reprendre le duo** — Sélectionnez **Continuer** pour reprendre la dernière sauvegarde automatique. Dans **Charger une partie**, les cases **DUO** indiquent les deux niveaux et la difficulté. Le jeu reprend en pause. Appuyez sur Échap ou Start pour repartir. Le retour dans le temps et les classements solo restent désactivés en simultané.

## Compiler (Windows)

Pour obtenir un `JumpingJack.exe` autonome, qui se lance sans Python :

1. Prérequis : Python **3.10 à 3.13** dans le `PATH` (ou le lanceur `py`) et une connexion Internet pour la première compilation.
2. Double-cliquer sur **`Compiler.bat`** (ou `Compiler.bat --skip-checks` pour sauter les vérifications, `--no-zip`, `--console`, `--help`).
3. Le résultat est dans `dist\` : le dossier `dist\JumpingJack\` (avec `JumpingJack.exe`), l’archive `dist\JumpingJack-<version>-windows.zip` et son empreinte `dist\JumpingJack-<version>-windows.zip.sha256`.

Le dossier compilé reste portable : copiez-le où vous voulez, hors de `dist\` qui est recréé à chaque compilation. Détails et mises en garde dans [Distribution](docs/distribution.md#compiler-pour-windows).

## Organisation du dossier

| Emplacement | Contenu |
| --- | --- |
| `Lancer.bat`, `lancer.sh` | lanceurs Windows et Linux / macOS |
| `Compiler.bat` | compilation de la version Windows autonome (`tools/build/`) |
| `jumpingjack/` | le code du jeu (paquet Python, lancé par `python -m jumpingjack`) |
| `assets/` | images, sons, vidéos, polices et traductions |
| `data/` | données du joueur, créé au premier lancement |
| `dist/`, `build/`, `.venv-build/` | résultat et fichiers de travail de `Compiler.bat` (ignorés par Git) |
| `tools/` | outils de développement, aperçus (`preview_*.py`) et vérifications |
| `tests/` | tests automatiques |
| `docs/` | documentation et historique des versions |

À la racine restent aussi `README.md`, `LICENSE`, `pyproject.toml`, `requirements.txt` et les fichiers Git (`.gitignore`, `.gitattributes`, `.github/`).

## Tests

```bash
python -m unittest discover -s tests -v
```

La CI lance chaque module de test dans son propre processus, répartis en 4 groupes : `python tools/run_tests_isolated.py --shard-index 0 --shard-count 4`. Pour les environnements sans écran, définir `SDL_VIDEODRIVER=dummy` et `SDL_AUDIODRIVER=dummy`. La qualité du code est vérifiée avec [Ruff](https://docs.astral.sh/ruff/) : `ruff check .`.

## Données du joueur

Le jeu est **entièrement portable** : toutes les données restent **dans le dossier du jeu**, rangées dans `data/`. Il n’écrit rien dans AppData, ni dans `~/.local/share`, ni ailleurs sur l’ordinateur.

| Fichier ou dossier | Contenu |
| --- | --- |
| `data/settings.json` | préférences (langue, volume, plein écran, commandes) |
| `data/saves/` | cinq cases manuelles et la sauvegarde automatique `autosave.json` |
| `data/highscores.json` | les 15 meilleurs scores locaux |
| `data/best-times.json` | les records chronométrés et leurs titulaires |
| `data/captures/` | captures d’écran (F12) |

Ces fichiers sont ignorés par Git. Pour déplacer le jeu, il suffit de **copier tout le dossier** : parties, scores, options et captures voyagent avec. Un emplacement en lecture seule (par exemple `Program Files`) ne convient pas, **par conception** : le jeu doit pouvoir écrire dans son dossier `data/`.

Les versions précédentes rangeaient ces fichiers à la racine. Au premier lancement, le jeu les déplace dans `data/`. Il n’écrase jamais un fichier déjà présent dans `data/` : dans ce cas, l’ancienne copie reste à la racine.

## Démos et captures

Les démos, vidéos et rapports de validation ne sont plus dans le dépôt : ils sont dans la Release [Démos et captures 0.9.0](https://github.com/Kraran/JumpingJack/releases/tag/demos-v0.9.0), en archive complète ou fichier par fichier.

## Diagnostic d’un écran figé

Si l’image se fige en pleine partie dans la version Windows, attendez 15 secondes avant de fermer le jeu. Si la boucle du jeu reste bloquée, un rapport local `freeze-*.log` peut être enregistré dans `data/logs/` à côté de l’exécutable. Il conserve la pile d’appels des threads et reste disponible après le redémarrage. Un gel de l’affichage seul peut échapper à ce diagnostic.

## Documentation

Tout le reste (guide du jeu, niveaux, mécaniques, équilibrage, rendu, notes de conception) est dans [`docs/`](docs/index.md) :
[présentation](docs/presentation.md) · [guide du jeu](docs/guide-du-jeu.md) · [niveaux et mondes](docs/niveaux-et-mondes.md) · [mécaniques](docs/mecaniques.md) · [rendu et vérifications](docs/technique.md) · [distribution](docs/distribution.md) · [historique des versions](docs/CHANGELOG.md).

## Licence

Distribué sous licence **MIT**, voir [LICENSE](LICENSE). © 2026 Franck Fornasari. La musique *The Lone Flyer* a été créée avec Suno pour le projet ; les prompts et la provenance des images figurent dans [`assets/`](assets/PROMPTS.md). Les polices DejaVu fournies dans [`assets/fonts/`](assets/fonts/) servent de secours pour les glyphes manquants (flèches, alphabets) ; leur licence est dans [`assets/fonts/LICENSE.txt`](assets/fonts/LICENSE.txt).
