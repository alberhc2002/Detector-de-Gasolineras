# Análisis de Gasolineras en España

Proyecto de adquisición, transformación y análisis de datos sobre gasolineras en España. Extrae información de precios de Diésel renovable desde el geoportal del Ministerio para la Transición Ecológica y el Reto Demográfico.

## 📋 Descripción

Este proyecto consta de dos fases principales:

### Fase A: Fetcher (Adquisición)
- **Archivo**: `src/fetcher_gasolinera.py`
- Descarga automáticamente CSVs con información de gasolineras por cada provincia española
- Utiliza Selenium para automatizar la navegación en el geoportal
- Maneja errores y crea archivos vacíos para provincias sin datos
- Normaliza los nombres de archivos según convenciones de proyecto

### Fase B: Wrangler (Transformación)
- **Archivo**: `src/wrangler_gasolineras.py`
- Lee y limpia los CSVs descargados en la Fase A
- Consolida datos de todas las provincias en un único archivo
- Genera estadísticas por provincia (media, mínimo, máximo de precios)
- Identifica las gasolineras más baratas y más caras por provincia

## 📁 Estructura del Proyecto

```
.
├── data/                          # Carpeta de datos
│   ├── gasolineras_*.csv         # CSVs descargados por provincia (50 provincias)
│   ├── gasolineras_consolidado.csv   # Archivo consolidado (salida Fase B)
│   └── resumen_provincias.csv    # Resumen de estadísticas por provincia
├── src/                           # Código fuente
│   ├── fetcher_gasolinera.py     # Fase A: Descarga de datos
│   └── wrangler_gasolineras.py   # Fase B: Transformación de datos
├── README.md                      # Este archivo
├── .gitignore                     # Configuración de Git
└── requirements.txt               # Dependencias del proyecto
```

## 🚀 Requisitos

- Python 3.7+
- Google Chrome instalado (para Selenium)
- ChromeDriver compatible con tu versión de Chrome

## 📦 Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/alberhc2002/Detector-de-Gasolineras.git
cd Detector-de-Gasolineras
```

2. Crea un entorno virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instala las dependencias:
```bash
pip install -r requirements.txt
```

## 🔧 Uso

### Fase A: Descargar datos
```bash
python src/fetcher_gasolinera.py
```

Los archivos CSV se guardarán en la carpeta `data/`.

### Fase B: Transformar y consolidar datos
```bash
python src/wrangler_gasolineras.py
```

Genera:
- `data/gasolineras_consolidado.csv` - Datos consolidados
- `data/resumen_provincias.csv` - Resumen de estadísticas

## 📊 Datos

El proyecto descarga información sobre gasolineras en las 50 provincias españolas, incluyendo:
- Provincia y municipio
- Localidad y dirección
- Código postal
- Precio del Diésel renovable
- Marca/Rótulo

## ⚙️ Configuración

La carpeta de salida para los datos está configurada en:
```
C:\Users\User\Desktop\Master Big Data\Adquisición y transformación\Práctica\Práctica 7\data
```

Puedes modificar esta ruta directamente en los scripts si es necesario.

## 📝 Notas Técnicas

- Los CSVs se descargan directamente del geoportal del Ministerio
- Si una provincia no tiene datos disponibles, se crea un archivo vacío con marcador "sin_datos"
- La limpieza de datos incluye normalización de precios y eliminación de filas vacías
- Los nombres de archivos usan snake_case para consistencia

## ⚖️ Licencia

Este proyecto es de carácter educativo realizado como parte del Master en Big Data.

## 👤 Autor

Proyecto educativo - Master Big Data

## 🤝 Contribuciones

Las contribuciones y mejoras son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## ❓ Soporte

Para preguntas o problemas, por favor abre un issue en el repositorio.
