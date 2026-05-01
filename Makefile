.PHONY: help install install-dev fetch wrangle clean clean-data clean-cache test

help:
	@echo "Comandos disponibles:"
	@echo "  make install       - Instala las dependencias"
	@echo "  make install-dev   - Instala las dependencias de desarrollo"
	@echo "  make fetch         - Ejecuta la Fase A (descarga de datos)"
	@echo "  make wrangle       - Ejecuta la Fase B (transformación de datos)"
	@echo "  make test          - Ejecuta las pruebas"
	@echo "  make clean         - Limpia archivos generados"
	@echo "  make clean-data    - Limpia datos generados (csvs)"
	@echo "  make clean-cache   - Limpia caché de Python"

install:
	python -m pip install --upgrade pip
	pip install -r requirements.txt

install-dev:
	python -m pip install --upgrade pip
	pip install -r requirements.txt

fetch:
	@echo "Descargando datos de gasolineras..."
	python src/fetcher_gasolinera.py

wrangle:
	@echo "Transformando datos..."
	python src/wrangler_gasolineras.py

test:
	@echo "Verificando sintaxis de Python..."
	python -m py_compile src/fetcher_gasolinera.py
	python -m py_compile src/wrangler_gasolineras.py
	@echo "Pruebas completadas!"

clean: clean-cache clean-data
	@echo "Limpieza completada!"

clean-data:
	@echo "Eliminando archivos de datos generados..."
	-rm -f data/gasolineras_consolidado.csv
	-rm -f data/resumen_provincias.csv
	-rm -f data/gasolineras_extremos.csv

clean-cache:
	@echo "Eliminando caché de Python..."
	-find . -type d -name __pycache__ -exec rm -rf {} +
	-find . -type f -name "*.pyc" -delete
	-find . -type d -name "*.egg-info" -exec rm -rf {} +
