# ------------------------------------------------------------
# wrangler_gasolineras.py
#
# Fase B:
#   - Leer y limpiar los CSV de gasolineras descargados del geoportal.
#   - Detectar los CSV "vacíos" (sin_datos) generados por el fetcher.
#   - Unir todos los CSV con datos en un único DataFrame grande.
#   - Guardar ese DataFrame consolidado en gasolineras_consolidado.csv
#   - Generar un resumen por provincia:
#       provincia, num_gasolineras, precio_medio, precio_min, precio_max
#   - Generar un CSV con la gasolinera más barata y la más cara por provincia:
#       tipo, provincia, localidad, direccion, codigo_postal, fecha, precio, rotulo
# ------------------------------------------------------------

import os
import pandas as pd


def es_csv_vacio(ruta_csv: str) -> bool:
    """
    Comprueba si el CSV es uno de los ficheros 'vacíos' que generamos en la Fase A.
    En ese caso la primera línea contiene la palabra 'sin_datos'.
    """
    # Abrimos el fichero en modo texto y leemos solo la primera línea
    with open(ruta_csv, "r", encoding="utf-8", errors="ignore") as f:
        primera_linea = f.readline().strip().lower()
    # Devolvemos True si encontramos 'sin_datos' en esa primera línea
    return "sin_datos" in primera_linea


def leer_y_limpiar_csv_gasolineras(ruta_csv: str) -> pd.DataFrame:
    """
    Lee un CSV del geoportal (una provincia) y devuelve un DataFrame limpio.

    - Si el fichero es un CSV vacío (sin_datos), devuelve un DataFrame vacío
      con las columnas estándar, para que no rompa el resto del proceso.
    - Si es un CSV real:
        * salta las 3 primeras líneas de metadatos
        * usa la cuarta línea como cabecera
        * limpia la columna Precio y la pasa a float
    """

    # Definimos las columnas que esperamos encontrar en los CSV del geoportal
    columnas_esperadas = [
        "Provincia",
        "Municipio",
        "Localidad",
        "Código postal",
        "Dirección",
        "Margen",
        "Toma de datos",
        "Precio",
        "Rótulo",
        "Tipo venta",
        "Rem.",
        "Horario",
        "Tipo servicio",
    ]

    # Si el fichero es uno de los 'vacíos', devolvemos un DataFrame sin filas
    if es_csv_vacio(ruta_csv):
        print(f"[INFO] El fichero {os.path.basename(ruta_csv)} es un CSV vacío (sin datos).")
        df_vacio = pd.DataFrame(columns=columnas_esperadas)
        return df_vacio

    # Si no es vacío, leemos el CSV real:
    #   - encoding latin-1 (formato típico de la administración)
    #   - separador coma
    #   - saltamos las 3 primeras líneas de metadatos
    print(f"[INFO] Leyendo CSV real: {os.path.basename(ruta_csv)}")
    df = pd.read_csv(
        ruta_csv,
        encoding="latin-1",
        sep=",",
        skiprows=3,
    )

    # Nos quedamos solo con las columnas que esperamos y que realmente existen
    columnas_presentes = [c for c in columnas_esperadas if c in df.columns]
    df = df[columnas_presentes].copy()

    # Para las columnas esperadas que no existan, las creamos vacías
    for col in columnas_esperadas:
        if col not in df.columns:
            df[col] = pd.NA

    # Normalizamos el nombre de la columna de código postal
    df.rename(columns={"Código postal": "Codigo postal"}, inplace=True)

    # Limpiamos el campo Precio, si existe
    if "Precio" in df.columns:
        # Pasamos a string, reemplazamos la coma decimal por punto
        # y eliminamos posibles espacios
        df["Precio"] = (
            df["Precio"]
            .astype(str)
            .str.replace(",", ".", regex=False)
            .str.replace(" ", "", regex=False)
        )
        # Convertimos a número, forzando NaN en valores extraños
        df["Precio"] = pd.to_numeric(df["Precio"], errors="coerce")
        # Eliminamos filas que no tienen un precio numérico válido
        df = df.dropna(subset=["Precio"])

    # Dejamos la provincia sin espacios extra
    if "Provincia" in df.columns:
        df["Provincia"] = df["Provincia"].astype(str).str.strip()

    # Devolvemos el DataFrame ya limpiado
    return df


def cargar_todos_los_csv(data_dir: str) -> pd.DataFrame:
    """
    Recorre la carpeta 'data_dir', lee y limpia todos los CSV de gasolineras,
    y devuelve un único DataFrame con todas las estaciones.
    """
    dfs = []

    # Recorremos todos los ficheros de la carpeta de datos
    for nombre_fichero in os.listdir(data_dir):
        # Nos aseguramos de procesar solo ficheros con extensión .csv
        if not nombre_fichero.lower().endswith(".csv"):
            continue

        ruta_csv = os.path.join(data_dir, nombre_fichero)
        print(f"\n[INFO] Procesando fichero: {nombre_fichero}")

        # Leemos y limpiamos el CSV de esa ruta
        df = leer_y_limpiar_csv_gasolineras(ruta_csv)

        # Solo añadimos el DataFrame si tiene filas
        if not df.empty:
            dfs.append(df)
        else:
            print(f"[INFO] El fichero {nombre_fichero} no aporta filas (vacío o sin datos).")

    # Si no hemos leído ningún CSV con datos, devolvemos un DataFrame vacío
    if not dfs:
        print("\n[ADVERTENCIA] No se ha encontrado ningún CSV con datos en la carpeta.")
        return pd.DataFrame()

    # Concatenamos todos los DataFrames en uno solo
    df_total = pd.concat(dfs, ignore_index=True)
    return df_total


def generar_resumen_provincias(df_total: pd.DataFrame, data_dir: str) -> None:
    """
    A partir del DataFrame consolidado, genera un CSV de resumen por provincia:

        provincia, num_gasolineras, precio_medio, precio_min, precio_max
    """
    # Comprobamos que tenemos las columnas básicas para agrupar
    if "Provincia" not in df_total.columns or "Precio" not in df_total.columns:
        print("[ERROR] Faltan columnas 'Provincia' o 'Precio' en el DataFrame consolidado.")
        return

    # Agrupamos por provincia y calculamos:
    #   - número de estaciones
    #   - precio medio
    #   - precio mínimo
    #   - precio máximo
    agrupado = df_total.groupby("Provincia")["Precio"].agg(["count", "mean", "min", "max"]).reset_index()

    # Renombramos las columnas al formato que pide la práctica
    agrupado.rename(
        columns={
            "Provincia": "provincia",
            "count": "num_gasolineras",
            "mean": "precio_medio",
            "min": "precio_min",
            "max": "precio_max",
        },
        inplace=True,
    )

    # Redondeamos las columnas de precio a 3 decimales para mayor claridad
    agrupado["precio_medio"] = agrupado["precio_medio"].round(3)
    agrupado["precio_min"] = agrupado["precio_min"].round(3)
    agrupado["precio_max"] = agrupado["precio_max"].round(3)

    # Guardamos el resumen en la carpeta data
    ruta_resumen = os.path.join(data_dir, "resumen_provincias.csv")
    agrupado.to_csv(ruta_resumen, index=False, encoding="utf-8")

    print(f"\n[OK] Resumen por provincia guardado en:\n  {ruta_resumen}")
    print(f"Número de provincias en el resumen: {len(agrupado)}")


def generar_extremos_provincias(df_total: pd.DataFrame, data_dir: str) -> None:
    """
    A partir del DataFrame consolidado, genera un CSV con dos filas por provincia:
    la gasolinera más barata y la más cara.

    Columnas de salida:
        tipo (barata/cara)
        provincia
        localidad
        direccion
        codigo_postal
        fecha
        precio
        rotulo
    """
    # Comprobamos que tenemos todas las columnas necesarias para construir la salida
    columnas_necesarias = ["Provincia", "Localidad", "Codigo postal", "Dirección", "Toma de datos", "Precio", "Rótulo"]
    for col in columnas_necesarias:
        if col not in df_total.columns:
            print(f"[ERROR] Falta la columna '{col}' en el DataFrame consolidado.")
            return

    filas_extremos = []

    # Recorremos cada provincia de forma independiente
    for provincia, grupo in df_total.groupby("Provincia"):
        # Obtenemos el índice de la fila con el precio mínimo en esa provincia
        idx_min = grupo["Precio"].idxmin()
        fila_min = df_total.loc[idx_min]

        # Obtenemos el índice de la fila con el precio máximo en esa provincia
        idx_max = grupo["Precio"].idxmax()
        fila_max = df_total.loc[idx_max]

        # Creamos el registro para la gasolinera más barata
        filas_extremos.append({
            "tipo": "barata",
            "provincia": provincia,
            "localidad": fila_min["Localidad"],
            "direccion": fila_min["Dirección"],
            "codigo_postal": fila_min["Codigo postal"],
            "fecha": fila_min["Toma de datos"],
            "precio": fila_min["Precio"],
            "rotulo": fila_min["Rótulo"],
        })

        # Creamos el registro para la gasolinera más cara
        filas_extremos.append({
            "tipo": "cara",
            "provincia": provincia,
            "localidad": fila_max["Localidad"],
            "direccion": fila_max["Dirección"],
            "codigo_postal": fila_max["Codigo postal"],
            "fecha": fila_max["Toma de datos"],
            "precio": fila_max["Precio"],
            "rotulo": fila_max["Rótulo"],
        })

    # Construimos el DataFrame final con los extremos de todas las provincias
    df_extremos = pd.DataFrame(filas_extremos)

    # Guardamos el CSV de extremos en la carpeta data
    ruta_extremos = os.path.join(data_dir, "gasolineras_extremos.csv")
    df_extremos.to_csv(ruta_extremos, index=False, encoding="utf-8")

    print(f"\n[OK] CSV de gasolineras más baratas y más caras guardado en:\n  {ruta_extremos}")
    print(f"Número de filas en extremos: {len(df_extremos)}")


def main():
    """
    Fase B completa:
    - Leer y limpiar TODOS los CSV de la carpeta data.
    - Unirlos en un único DataFrame grande.
    - Guardar el resultado como gasolineras_consolidado.csv
    - Generar el resumen por provincia y guardarlo en resumen_provincias.csv
    - Generar el CSV con la gasolinera más barata y más cara por provincia.
    """

    # Ruta base de la práctica (se ajusta a tu estructura actual)
    base_dir = r"C:\Users\User\Desktop\Master Big Data\Adquisición y transformación\Práctica\Práctica 7"
    # Carpeta donde están todos los CSV descargados por la Fase A
    data_dir = os.path.join(base_dir, "data")

    # Comprobamos que la carpeta de datos existe
    if not os.path.isdir(data_dir):
        print(f"[ERROR] La carpeta de datos no existe:\n  {data_dir}")
        return

    # Cargamos todos los CSV de gasolineras en un único DataFrame consolidado
    df_total = cargar_todos_los_csv(data_dir)

    # Si el DataFrame está vacío, no podemos seguir
    if df_total.empty:
        print("\n[ADVERTENCIA] El DataFrame consolidado está vacío. Revisa los CSV de la carpeta data.")
        return

    # Mostramos un pequeño resumen por pantalla para revisar el resultado
    print("\n--- Resumen del DataFrame consolidado ---")
    print(f"Número de filas totales: {len(df_total)}")
    print("Columnas:", list(df_total.columns))

    # Guardamos el DataFrame consolidado en un CSV
    ruta_consolidado = os.path.join(data_dir, "gasolineras_consolidado.csv")
    df_total.to_csv(ruta_consolidado, index=False, encoding="utf-8")
    print(f"\n[OK] CSV consolidado guardado en:\n  {ruta_consolidado}")

    # Generamos el resumen estadístico por provincia
    generar_resumen_provincias(df_total, data_dir)

    # Generamos el CSV con la gasolinera más barata y más cara por provincia
    generar_extremos_provincias(df_total, data_dir)


if __name__ == "__main__":
    # Punto de entrada del script
    main()
