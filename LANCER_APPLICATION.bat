@echo off
setlocal
cd /d "%~dp0" || goto :echec
set "G11_CACHE=%LOCALAPPDATA%\G11-Simulateur"
set "G11_PYTHON="
if exist "%G11_CACHE%\python-path.txt" set /p "G11_PYTHON="<"%G11_CACHE%\python-path.txt"
if defined G11_PYTHON if not exist "%G11_PYTHON%" set "G11_PYTHON="
if not defined G11_PYTHON for /f "delims=" %%P in ('py -3.12 -c "import sys; print(sys.executable)" 2^>nul') do set "G11_PYTHON=%%P"
if not defined G11_PYTHON for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "G11_PYTHON=%%P"
if not defined G11_PYTHON (
    echo Installez Python 3.12 depuis https://www.python.org/downloads/ puis relancez.
    goto :echec
)
"%G11_PYTHON%" -c "import sys; sys.exit(sys.version_info[:2] != (3, 12))"
if errorlevel 1 (
    echo Le simulateur a ete verifie avec Python 3.12.
    goto :echec
)
set "PYTHONDONTWRITEBYTECODE=1"
set "STREAMLIT_GLOBAL_DEVELOPMENT_MODE=false"
set "PYTHONPATH=%G11_CACHE%\packages;%PYTHONPATH%"
"%G11_PYTHON%" -c "from importlib.metadata import version; from pathlib import Path; import sys; exigences=[l.strip().split('==') for l in Path('requirements.txt').read_text().splitlines() if l.strip()]; sys.exit(any(version(n).lower()!=v.lower() for n,v in exigences))" >nul 2>&1
if errorlevel 1 (
    echo Installation des dependances du simulateur. Connexion Internet requise au premier lancement.
    "%G11_PYTHON%" -m pip install --upgrade --target "%G11_CACHE%\packages" -r requirements.txt
    if errorlevel 1 goto :echec
)
echo Le simulateur va ouvrir votre navigateur.
"%G11_PYTHON%" -m streamlit run GUI/app.py --server.address 127.0.0.1 %*
if errorlevel 1 goto :echec
exit /b 0

:echec
echo Le lancement a echoue. Consultez README.md.
pause
exit /b 1
