@echo off
REM Script de ayuda para ejecutar comandos comunes del proyecto
REM Uso: run.bat [comando]

if "%1%"=="" (
    echo Comandos disponibles:
    echo.
    echo   run.bat fetch       - Descarga datos de gasolineras (Fase A^)
    echo   run.bat wrangle     - Transforma datos (Fase B^)
    echo   run.bat install     - Instala dependencias
    echo   run.bat help        - Muestra esta ayuda
    echo.
    exit /b 0
)

if "%1%"=="fetch" (
    echo Descargando datos de gasolineras...
    python src/fetcher_gasolinera.py
    exit /b 0
)

if "%1%"=="wrangle" (
    echo Transformando datos...
    python src/wrangler_gasolineras.py
    exit /b 0
)

if "%1%"=="install" (
    echo Instalando dependencias...
    pip install -r requirements.txt
    exit /b 0
)

if "%1%"=="help" (
    call %0%
    exit /b 0
)

echo Comando no reconocido: %1%
call %0%
exit /b 1
