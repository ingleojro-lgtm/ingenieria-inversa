@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Khan Academy - Prototipo

echo.
echo  Khan Academy - Prototipo
echo  ========================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    py --version >nul 2>&1
    if errorlevel 1 (
        echo  ERROR: No se encontro Python. Instalalo desde https://www.python.org/downloads/
        pause
        exit /b 1
    )
    set PY=py
) else (
    set PY=python
)

echo  Comprobando Flask...
%PY% -c "import flask" >nul 2>&1
if errorlevel 1 (
    echo  Instalando dependencias...
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo  ERROR al instalar. Revisa tu conexion a internet.
        pause
        exit /b 1
    )
)

echo  Iniciando servidor...
echo.
%PY% abrir.py
pause
