# -*- mode: python ; coding: utf-8 -*-
# PyInstaller : build portable "onedir" de Jumping Jack. Lancé par Compiler.bat :
#   python -m PyInstaller tools/build/JumpingJack.spec --noconfirm --clean
# Résultat : dist/JumpingJack/JumpingJack.exe, avec assets/ copié À CÔTÉ de l'exe
# (pas dans _internal/) ; les données du joueur iront dans data/, au même endroit.
import os
import shutil
import sys
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

SPEC_DIR = Path(SPECPATH).resolve()
ROOT = SPEC_DIR.parents[1]
sys.path.insert(0, str(ROOT))
from jumpingjack.version import VERSION  # noqa: E402

NAME = 'JumpingJack'
CONSOLE = os.environ.get('JJ_BUILD_CONSOLE') == '1'  # Compiler.bat --console : fenêtre de diagnostic

# Informations de version Windows, générées depuis jumpingjack/version.py.
numbers = tuple((list(int(part) for part in VERSION.split('.')[:4]) + [0, 0, 0, 0])[:4])
version_file = Path(workpath) / 'version_info.txt'
version_file.parent.mkdir(parents=True, exist_ok=True)
template = (SPEC_DIR / 'version_info.txt').read_text(encoding='utf-8')
version_file.write_text(template.replace('{numbers}', repr(numbers)).replace('{version}', VERSION), encoding='utf-8')

a = Analysis(
    [str(SPEC_DIR / 'jumpingjack_entry.py')],
    pathex=[str(ROOT)],
    binaries=[],
    # FFmpeg fourni par imageio-ffmpeg (introduction vidéo).
    datas=collect_data_files('imageio_ffmpeg', subdir='binaries'),
    # Tous les modules du jeu, y compris ceux importés à l'intérieur des fonctions.
    hiddenimports=collect_submodules('jumpingjack'),
    excludes=['tkinter', 'numpy', 'PIL'],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=NAME,
    console=CONSOLE,
    icon=str(SPEC_DIR / 'JumpingJack.ico'),
    version=str(version_file) if sys.platform == 'win32' else None,
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, name=NAME, upx=False)

# Jeu portable : assets/, README et LICENSE à côté de l'exécutable.
target = Path(DISTPATH) / NAME
shutil.copytree(ROOT / 'assets', target / 'assets', dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.md'))
for name in ('README.md', 'LICENSE'):
    shutil.copy2(ROOT / name, target / name)
