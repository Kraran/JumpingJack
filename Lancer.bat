@echo off
rem ==========================================================================
rem  Lancer.bat - lance Jumping Jack depuis les sources.
rem
rem  pygame 2.6 fournit des paquets precompiles pour Python 3.10 a 3.13 : le
rem  lanceur utilise une de ces versions, meme si "python" designe une version
rem  plus recente (3.14, 3.15...) pour laquelle pygame ne s'installe pas.
rem
rem  1. .venv\ s'il existe et utilise Python 3.10 a 3.13 (sinon il est recree) ;
rem  2. sinon un Python 3.10 a 3.13 deja equipe de pygame ;
rem  3. sinon .venv\ est cree avec Python 3.10 a 3.13 et requirements.txt y est
rem     installe (connexion Internet requise la premiere fois).
rem ==========================================================================
setlocal EnableExtensions
cd /d "%~dp0"

set "SUPPORTED=import sys; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)"
set "READY=import sys, pygame; sys.exit(0 if (3, 10) <= sys.version_info[:2] <= (3, 13) else 1)"
set "VENV=%~dp0.venv"
set "VPY=%VENV%\Scripts\python.exe"
set "CANDIDATES="py -3.13" "py -3.12" "py -3.11" "py -3.10" "python""

if exist "%VPY%" (
    "%VPY%" -c "%SUPPORTED%" >nul 2>&1
    if errorlevel 1 (
        echo [INFO] .venv utilise une version de Python incompatible avec pygame : reconstruction.
        rmdir /s /q "%VENV%"
    )
)
if exist "%VPY%" goto :venv

rem --- Pas de .venv : un Python compatible qui a deja pygame suffit ----------
set "BASE_PY="
for %%C in (%CANDIDATES%) do if not defined BASE_PY %%~C -c "%READY%" >nul 2>&1 && set "BASE_PY=%%~C"
if defined BASE_PY (
    %BASE_PY% -m jumpingjack %*
    goto :done
)

rem --- Sinon : creer .venv avec un Python compatible --------------------------
for %%C in (%CANDIDATES%) do if not defined BASE_PY %%~C -c "%SUPPORTED%" >nul 2>&1 && set "BASE_PY=%%~C"
if not defined BASE_PY (
    echo [ERREUR] Python 3.10 a 3.13 est introuvable : pygame ne s'installe pas sur une version plus recente.
    echo Installez Python 3.13 depuis https://www.python.org/downloads/ puis relancez Lancer.bat.
    pause
    exit /b 1
)
echo Creation de .venv avec :
%BASE_PY% --version
%BASE_PY% -m venv "%VENV%"
if errorlevel 1 (
    echo [ERREUR] Impossible de creer .venv.
    pause
    exit /b 1
)

:venv
"%VPY%" -c "import pygame" >nul 2>&1
if not errorlevel 1 goto :run
echo Installation des dependances du jeu dans .venv ...
"%VPY%" -m pip install --disable-pip-version-check --quiet -r requirements.txt
if errorlevel 1 (
    echo [ERREUR] Installation des dependances impossible : verifiez la connexion Internet.
    pause
    exit /b 1
)

:run
"%VPY%" -m jumpingjack %*

:done
if errorlevel 1 pause
