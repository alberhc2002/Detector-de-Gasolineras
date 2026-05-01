# Estructura del Proyecto

## Datos (data/)

- **gasolineras_*.csv**: Archivos individuales por provincia (descargados en Fase A)
  - Formato: `gasolineras_[provincia].csv`
  - 50 archivos totales (provincias españolas)
  
- **gasolineras_consolidado.csv**: Archivo consolidado con todos los datos
  - Generado por la Fase B (wrangler)
  - Contiene información de todas las gasolineras
  
- **resumen_provincias.csv**: Resumen estadístico por provincia
  - Generado por la Fase B
  - Contiene: provincia, num_gasolineras, precio_medio, precio_min, precio_max

- **gasolineras_extremos.csv**: Gasolineras más baratas y caras por provincia
  - Generado por la Fase B
  - Contiene: tipo, provincia, localidad, dirección, código_postal, fecha, precio, rótulo

## Código (src/)

- **fetcher_gasolinera.py**: Script de descarga (Fase A)
  - Descarga datos del geoportal del Ministerio
  - Automatización con Selenium
  - Normalización de nombres de archivos
  
- **wrangler_gasolineras.py**: Script de transformación (Fase B)
  - Lectura y limpieza de datos
  - Consolidación de información
  - Generación de reportes y estadísticas

## Archivos de Configuración

- **.gitignore**: Especifica qué archivos ignorar en Git
- **requirements.txt**: Dependencias de Python
- **.editorconfig**: Configuración de estilo de código
- **.github/workflows/python-tests.yml**: Pipeline de CI/CD

## Documentación

- **README.md**: Descripción general del proyecto (léeme primero)
- **CONTRIBUTING.md**: Guía para contribuyentes
- **CHANGELOG.md**: Historial de cambios
- **LICENSE**: Licencia MIT
- **STRUCTURE.md**: Este archivo

## Flujo de Trabajo

1. **Fase A (Fetcher)**
   ```bash
   python src/fetcher_gasolinera.py
   # Genera: data/gasolineras_*.csv
   ```

2. **Fase B (Wrangler)**
   ```bash
   python src/wrangler_gasolineras.py
   # Genera: 
   #   - data/gasolineras_consolidado.csv
   #   - data/resumen_provincias.csv
   #   - data/gasolineras_extremos.csv
   ```
