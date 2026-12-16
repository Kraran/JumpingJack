@echo off
rem ==========================================================================
rem  Compiler.bat - construit la version Windows autonome de Jumping Jack.
rem
rem  Resultat : dist\JumpingJack\JumpingJack.exe (dossier portable complet)
rem             dist\JumpingJack-<version>-windows.zip
rem             dist\JumpingJack-<version>-windows.zip.sha256
rem
rem  Options : --skip-checks  ne lance ni Ruff, ni les tests rapides, ni l'essai de l'exe
rem            --no-zip       ne cree pas l'archive .zip ni le fichier .sha256
rem            --console      exe avec console (diagnostic)
rem            --help         affiche cette aide
rem
rem  Prerequis : Python 3.10 a 3.13 (lanceur "py" ou "python" dans le PATH).
rem  Tout se passe dans ce dossier : environnement isole .venv-build\, travail
rem  dans build\, resultat dans dist\.
rem ==========================================================================
setlocal EnableExtensions
cd /d "%~dp0"

set "RUN_CHECKS=1"
set "MAKE_ZIP=1"
set "JJ_BUILD_CONSOLE="
set "VENV=%CD%\.venv-build"
set "PY=%VENV%\Scripts\python.exe"
set "APP=dist\JumpingJack"
set "SUPPORTED=import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)"
set "RECENT=import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)"

:parse
if "%~1"=="" goto :parsed
if /i "%~1"=="--skip-checks" (set "RUN_CHECKS=" & shift & goto :parse)
if /i "%~1"=="--no-zip" (set "MAKE_ZIP=" & shift & goto :parse)
if /i "%~1"=="--console" (set "JJ_BUILD_CONSOLE=1" & shift & goto :parse)
if /i "%~1"=="--help" goto :usage
if /i "%~1"=="-h" goto :usage
if "%~1"=="/?" goto :usage
echo [ERREUR] Option inconnue : %~1
echo.
call :help
set "FAIL_MSG=Option inconnue."
goto :fail

:usage
call :help
exit /b 0

:help
echo Utilisation : Compiler.bat [--skip-checks] [--no-zip] [--console] [--help]
echo   --skip-checks  saute Ruff, les tests rapides et l'essai de l'exe
echo   --no-zip       ne cree pas l'archive .zip ni le fichier .sha256
echo   --console      construit un exe avec console (pour diagnostiquer)
exit /b 0

:parsed
echo === Jumping Jack : compilation Windows ===
echo Dossier : %CD%
echo.

rem --- 1. Environnement Python isole -----------------------------------------
rem Un .venv-build cree avec un Python trop recent pour pygame est reconstruit.
if exist "%PY%" (
    "%PY%" -c "%SUPPORTED%" >nul 2>&1
    if errorlevel 1 (
        echo [INFO] .venv-build utilise une version de Python incompatible avec pygame : reconstruction.
        rmdir /s /q "%VENV%"
    )
)
if exist "%PY%" goto :venv_ready
echo [1/6] Creation de l'environnement isole .venv-build ...
rem pygame 2.6.1 fournit des paquets precompiles pour Python 3.10 a 3.13 :
rem on prefere ces versions, sinon pip tenterait de compiler pygame.
set "BASE_PY="
rem "python" peut designer une version plus recente (3.14, 3.15...) : le
rem lanceur "py" permet alors de choisir 3.13 a 3.10 explicitement.
for %%C in ("py -3.13" "py -3.12" "py -3.11" "py -3.10" "python") do if not defined BASE_PY %%~C -c "%SUPPORTED%" >nul 2>&1 && set "BASE_PY=%%~C"
if not defined BASE_PY (
    set "FAIL_MSG=Python 3.10 a 3.13 est introuvable : pygame ne s'installe pas sur une version plus recente. Installez Python 3.13 depuis https://www.python.org/downloads/ puis relancez."
    goto :fail
)
echo Python utilise :
%BASE_PY% --version
%BASE_PY% -m venv "%VENV%"
if errorlevel 1 (set "FAIL_MSG=Impossible de creer .venv-build." & goto :fail)
goto :venv_check
:venv_ready
echo [1/6] Environnement isole existant : .venv-build
:venv_check
"%PY%" -c "%RECENT%"
if errorlevel 1 (set "FAIL_MSG=.venv-build n'utilise pas Python 3.10+ : supprimez le dossier .venv-build puis relancez." & goto :fail)
"%PY%" -c "%SUPPORTED%"
if errorlevel 1 (set "FAIL_MSG=.venv-build n'utilise pas Python 3.10 a 3.13 : supprimez le dossier .venv-build puis relancez." & goto :fail)

rem --- 2. Dependances -----------------------------------------------------------
echo.
echo [2/6] Installation des dependances (jeu + outils de compilation) ...
"%PY%" -m pip install --disable-pip-version-check --quiet --upgrade pip
if errorlevel 1 (set "FAIL_MSG=Mise a jour de pip impossible (connexion Internet ?)." & goto :fail)
"%PY%" -m pip install --disable-pip-version-check --quiet -r requirements.txt -r tools\build\requirements-build.txt
if errorlevel 1 (set "FAIL_MSG=Installation des dependances impossible : connexion Internet ? Python 3.10 a 3.13 requis pour pygame (supprimez .venv-build pour changer de version)." & goto :fail)

for /f "usebackq delims=" %%V in (`call "%PY%" -c "from jumpingjack.version import VERSION; print(VERSION)"`) do set "VERSION=%%V"
if not defined VERSION (set "FAIL_MSG=Version du jeu illisible (jumpingjack\version.py)." & goto :fail)
echo Version : %VERSION%

rem --- 3. Verifications rapides -------------------------------------------------
echo.
if not defined RUN_CHECKS (echo [3/6] Verifications sautees ^(--skip-checks^). & goto :build)
echo [3/6] Verifications rapides : Ruff, tests, demarrage sans fenetre ...
"%PY%" -m ruff check .
if errorlevel 1 (set "FAIL_MSG=Ruff signale des erreurs (relancez avec --skip-checks pour passer outre)." & goto :fail)
"%PY%" -m unittest -q tests.test_frozen tests.test_portable_data tests.test_packaging
if errorlevel 1 (set "FAIL_MSG=Les tests rapides echouent (relancez avec --skip-checks pour passer outre)." & goto :fail)
"%PY%" -m jumpingjack --headless --frames 2
if errorlevel 1 (set "FAIL_MSG=Le jeu ne demarre pas depuis les sources." & goto :fail)

rem --- 4. PyInstaller -------------------------------------------------------------
:build
echo.
echo [4/6] Compilation PyInstaller (mode dossier) ...
if exist "%APP%\data\" (
    echo Les donnees de joueur de %APP%\data sont mises de cote dans dist\ avant la reconstruction.
    "%PY%" -c "import shutil, time; shutil.move(r'%APP%\data', r'dist\data-sauvegarde-' + time.strftime('%%Y%%m%%d-%%H%%M%%S'))"
    if errorlevel 1 (set "FAIL_MSG=Impossible de deplacer %APP%\data : fermez le jeu puis relancez." & goto :fail)
)
"%PY%" -m PyInstaller tools\build\JumpingJack.spec --noconfirm --clean --distpath dist --workpath build\pyinstaller --log-level WARN
if errorlevel 1 (set "FAIL_MSG=PyInstaller a echoue (voir les messages ci-dessus ; fermez JumpingJack.exe s'il tourne)." & goto :fail)
if not exist "%APP%\JumpingJack.exe" (set "FAIL_MSG=%APP%\JumpingJack.exe est absent apres la compilation." & goto :fail)
if not exist "%APP%\assets\" (set "FAIL_MSG=%APP%\assets est absent apres la compilation." & goto :fail)

rem --- 5. Essai de l'exe ----------------------------------------------------------
echo.
if not defined RUN_CHECKS (echo [5/6] Essai de l'exe saute ^(--skip-checks^). & goto :zip)
echo [5/6] Essai de l'exe compile (2 images sans fenetre) ...
start "" /wait "%APP%\JumpingJack.exe" --headless --frames 2
if errorlevel 1 (set "FAIL_MSG=JumpingJack.exe ne demarre pas : voir %APP%\data\logs." & goto :fail)
rem L'essai a cree data\logs : le dossier livre doit rester vierge.
if exist "%APP%\data\" rmdir /s /q "%APP%\data"

rem --- 6. Archive .zip et empreinte SHA-256 ------------------------------------
:zip
echo.
set "ZIP=dist\JumpingJack-%VERSION%-windows.zip"
if not defined MAKE_ZIP (echo [6/6] Archive et empreinte sautees ^(--no-zip^). & goto :done)
echo [6/6] Creation de %ZIP% (plusieurs minutes, ~800 Mo) ...
if exist "%ZIP%" del /q "%ZIP%"
if exist "%ZIP%.sha256" del /q "%ZIP%.sha256"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; Compress-Archive -Path '%APP%' -DestinationPath '%ZIP%' -CompressionLevel Optimal -Force"
if errorlevel 1 (set "FAIL_MSG=Creation de l'archive impossible." & goto :fail)
if not exist "%ZIP%" (set "FAIL_MSG=%ZIP% est absent." & goto :fail)
rem Format sha256sum : <hex minuscule>  <nom du zip> (deux espaces).
echo Calcul de l'empreinte SHA-256 ...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $zip = Get-Item -LiteralPath '%ZIP%'; try { $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip.FullName).Hash } catch { $hash = ((certutil -hashfile $zip.FullName SHA256 | Select-Object -Skip 1 -First 1) -replace '\s','') }; if ($hash -notmatch '^[0-9A-Fa-f]{64}$') { throw 'Empreinte SHA-256 illisible' }; $hash = $hash.ToLowerInvariant(); Set-Content -LiteralPath ($zip.FullName + '.sha256') -Value ($hash + '  ' + $zip.Name) -Encoding ascii"
if errorlevel 1 (set "FAIL_MSG=Calcul de l'empreinte SHA-256 impossible." & goto :fail)
if not exist "%ZIP%.sha256" (set "FAIL_MSG=%ZIP%.sha256 est absent." & goto :fail)

:done
echo.
echo === Compilation terminee ===
echo Jeu    : %CD%\%APP%\JumpingJack.exe
if defined MAKE_ZIP (
    echo Archive: %CD%\%ZIP%
    echo SHA-256 : %CD%\%ZIP%.sha256
    type "%ZIP%.sha256"
)
echo Copiez le dossier %APP% (ou l'archive) ou vous voulez : il est autonome.
echo Ne jouez pas depuis dist\ : il est recree a chaque compilation.
endlocal
exit /b 0

:fail
echo.
echo [ERREUR] %FAIL_MSG%
echo La compilation est interrompue.
if not defined CI pause
endlocal
exit /b 1
