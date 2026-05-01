#!/bin/bash
# Script de ayuda para ejecutar comandos comunes del proyecto
# Uso: ./run.sh [comando]

case "${1:-help}" in
    fetch)
        echo "Descargando datos de gasolineras..."
        python src/fetcher_gasolinera.py
        ;;
    wrangle)
        echo "Transformando datos..."
        python src/wrangler_gasolineras.py
        ;;
    install)
        echo "Instalando dependencias..."
        pip install -r requirements.txt
        ;;
    *)
        echo "Comandos disponibles:"
        echo ""
        echo "  ./run.sh fetch       - Descarga datos de gasolineras (Fase A)"
        echo "  ./run.sh wrangle     - Transforma datos (Fase B)"
        echo "  ./run.sh install     - Instala dependencias"
        echo "  ./run.sh help        - Muestra esta ayuda"
        echo ""
        ;;
esac
