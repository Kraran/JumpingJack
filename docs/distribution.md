# Distribution et empaquetage

## État actuel

- Le jeu se lance depuis les sources : `python -m jumpingjack`, **Lancer.bat** (Windows) ou **lancer.sh** (Linux / macOS).
- **Compiler.bat** produit une version Windows autonome (`JumpingJack.exe`, sans Python à installer) : voir [Compiler pour Windows](#compiler-pour-windows).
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
| `data/logs/` | version compilée seulement : `jumpingjack.log` (messages du dernier lancement) et `crash-<date>.log` (erreur inattendue) |

Les préférences, les cases de sauvegarde et les meilleurs scores sont écrits de façon atomique (fichier temporaire unique dans le même dossier, `fsync`, puis remplacement). Ces fichiers sont ignorés par Git. Pour déplacer le jeu, il suffit de **copier tout le dossier**. Un emplacement en lecture seule (par exemple `Program Files`) ne convient pas, **par conception**.

Les versions précédentes écrivaient ces fichiers à la racine : au premier lancement (hors mode `--headless`), `jumpingjack/portable_data.py` les déplace dans `data/` sans jamais écraser un fichier existant.

Python peut aussi créer des dossiers `__pycache__/` à côté des modules, toujours dans le dossier du jeu. Les scripts de prévisualisation et les tests, eux, peuvent utiliser le dossier temporaire du système : ce n’est pas le cas du jeu.

Le jeu n’écrit pas lui-même en dehors de son dossier. Des bibliothèques système peuvent toutefois tenir un cache ailleurs, hors de son contrôle : par exemple fontconfig (`~/.cache/fontconfig`) lors de la recherche de polices sous Linux, ou le pilote graphique (cache de shaders). Ce n’est pas de la donnée joueur, et ça ne voyage pas avec une copie du dossier. Les textes d’interface s’affichent d’abord avec une police du système, puis les caractères absents (flèches, certains alphabets) sont pris dans les polices DejaVu livrées dans `assets/fonts/`, donc à l’intérieur du dossier du jeu. Leur licence est dans `assets/fonts/LICENSE.txt`.

## Compiler pour Windows

### Utilisation

Prérequis : Windows 10 ou 11, Python **3.10 à 3.13** (`python` dans le `PATH` ou lanceur `py` ; pygame 2.6.1 n’a pas de paquet précompilé pour les versions plus récentes, `Compiler.bat` choisit donc une version compatible si plusieurs sont installées) et Internet lors de la première compilation. Puis, depuis le dossier du jeu :

```bat
Compiler.bat                 :: tout : vérifications, compilation, essai, archive
Compiler.bat --skip-checks   :: sans Ruff, tests rapides ni essai de l’exe
Compiler.bat --no-zip        :: sans l’archive .zip ni le fichier .sha256 (plus rapide)
Compiler.bat --console       :: exe avec console, pour diagnostiquer
Compiler.bat --help
```

Étapes :

1. Crée (ou réutilise) l’environnement isolé `.venv-build\` : rien n’est installé dans le Python du système.
2. Installe `requirements.txt` et `tools/build/requirements-build.txt` (versions figées de PyInstaller, de ses hooks et de Ruff).
3. Vérifications rapides : `ruff check .`, les tests `test_frozen`, `test_portable_data` et `test_packaging`, puis `python -m jumpingjack --headless --frames 2`.
4. PyInstaller en mode dossier : `tools/build/JumpingJack.spec`, `--noconfirm --clean`, fichiers de travail dans `build\`.
5. Lance `dist\JumpingJack\JumpingJack.exe --headless --frames 2`, puis supprime le `data\` créé par l’essai.
6. Crée `dist\JumpingJack-<version>-windows.zip` avec `Compress-Archive` (PowerShell), puis l’empreinte `dist\JumpingJack-<version>-windows.zip.sha256` (format `sha256sum`, via `Get-FileHash` ou `certutil`).

En cas d’erreur, le script affiche la cause, attend une touche (sauf sous CI) et rend le code de sortie 1.

### Résultat

```text
dist\
├── JumpingJack\                    ← le jeu, à copier tel quel
│   ├── JumpingJack.exe             ← exécutable fenêtré (sans console)
│   ├── _internal\                  ← Python, pygame, SDL, ffmpeg (imageio-ffmpeg)
│   ├── assets\                     ← images, sons, vidéos, traductions
│   ├── README.md
│   ├── LICENSE
│   └── data\                       ← créé au premier lancement (réglages, sauvegardes, journaux)
├── JumpingJack-<version>-windows.zip
└── JumpingJack-<version>-windows.zip.sha256
```

Ordres de grandeur : environ 1 Go pour le dossier (dont ~800 Mo d’`assets`, surtout l’introduction vidéo) et environ 850 Mo pour l’archive.

### Fonctionnement

- `tools/build/` contient tout le nécessaire : `JumpingJack.spec`, `jumpingjack_entry.py` (point d’entrée), `requirements-build.txt`, `JumpingJack.ico` (médaillon de Râ) et `version_info.txt` (propriétés du fichier `.exe`, version lue dans `jumpingjack/version.py`).
- Une fois compilé, `jumpingjack/portable_data.py` prend pour dossier du jeu **celui de `JumpingJack.exe`** (`sys.executable`), pas `_internal\` : `assets\` et `data\` sont à côté de l’exe. Depuis les sources, rien ne change (`python -m jumpingjack`).
- L’exe n’a pas de console : la sortie standard et les erreurs vont dans `data\logs\jumpingjack.log` (réécrit à chaque lancement, avec `faulthandler` pour les plantages natifs) et une erreur inattendue produit `data\logs\crash-<date>.log`. Rien n’est écrit hors du dossier du jeu.
- Le binaire ffmpeg d’imageio-ffmpeg (introduction vidéo) et tous les modules de `jumpingjack` sont embarqués.
- `.github/workflows/build-windows.yml` compile avec `Compiler.bat` sur `windows-latest` (lancement manuel, étiquettes `v*`, PR qui touchent la compilation), lance l’exe, vérifie l’empreinte SHA-256 et publie l’archive et le `.sha256` comme artefacts ; un essai PyInstaller sous Linux vérifie aussi la recette.

### Vérifier l’archive

Le fichier `.sha256` est au format `sha256sum` (`<empreinte en hexadécimal minuscule>  <nom du zip>`, deux espaces). À vérifier depuis le dossier `dist\` (ou celui où se trouvent le zip et le `.sha256`) :

```bash
# Linux, macOS, Git Bash
sha256sum -c JumpingJack-<version>-windows.zip.sha256
```

```powershell
# PowerShell
Get-FileHash -Algorithm SHA256 .\JumpingJack-<version>-windows.zip
Get-Content .\JumpingJack-<version>-windows.zip.sha256
```

```bat
:: Invite de commandes Windows
certutil -hashfile JumpingJack-<version>-windows.zip SHA256
type JumpingJack-<version>-windows.zip.sha256
```

Les deux empreintes doivent correspondre (minuscules ou majuscules, peu importe).

### Mises en garde

- **Antivirus et SmartScreen** : un exe PyInstaller non signé déclenche parfois une fausse alerte, ou l’écran « Windows a protégé votre ordinateur » (« Informations complémentaires » → « Exécuter quand même »). Seule une signature de code payante l’évite durablement.
- Le dossier du jeu doit rester **inscriptible** (pas `Program Files`) : les données sont dans `data\`.
- **Ne jouez pas depuis `dist\`** : il est recréé à chaque compilation. Si `dist\JumpingJack\data` existe, `Compiler.bat` le met de côté dans `dist\data-sauvegarde-<date>` avant de recompiler.
- Fermez `JumpingJack.exe` avant de recompiler, sinon Windows bloque la suppression de l’ancien dossier.
- L’exe compilé sous Windows ne fonctionne que sous Windows (64 bits). La même recette fonctionne sous Linux (`python -m PyInstaller tools/build/JumpingJack.spec`), sans icône.
- Pour diagnostiquer un problème : `Compiler.bat --console`, ou lire `data\logs\`.

## À faire

- **Signature de code** de `JumpingJack.exe` (limite les alertes SmartScreen et antivirus).
- Versions compilées pour macOS, et éventuellement un installateur ; il devra garder les données à côté du jeu, dans un dossier inscriptible.
