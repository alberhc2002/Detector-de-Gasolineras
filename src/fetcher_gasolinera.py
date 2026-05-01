# ------------------------------------------------------------
# fetcher_gasolineras.py
#
# Descarga un CSV por provincia para Diésel renovable.
# Lee automáticamente todas las provincias del desplegable.
# Guarda los CSV en:
#   C:\Users\User\Desktop\Master Big Data\Adquisición y transformación\Práctica\Práctica 7\data
#
# Si alguna provincia da error o no devuelve CSV, crea un CSV vacío
# para esa provincia (para que existan las 50).
# ------------------------------------------------------------

import os
import time
import unicodedata

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException


def normalizar_provincia(nombre: str) -> str:
    """Normaliza la provincia para usarla en el nombre del fichero."""
    # Pasamos el nombre a minúsculas para tener un formato homogéneo
    s = nombre.lower()
    # Reemplazamos algunos símbolos que no queremos en el nombre del archivo
    for ch in ["/", "(", ")", ","]:
        s = s.replace(ch, " ")
    # Reducimos dobles espacios para que luego no se conviertan en dobles guiones bajos
    while "  " in s:
        s = s.replace("  ", " ")
    # Sustituimos espacios por guiones bajos para tener nombres tipo snake_case
    s = s.replace(" ", "_")

    # Eliminamos acentos y caracteres no ASCII para evitar problemas en el sistema de archivos
    s = (
        unicodedata.normalize("NFKD", s)
        .encode("ascii", "ignore")
        .decode("ascii")
    )

    # Limpiamos posibles dobles guiones bajos
    while "__" in s:
        s = s.replace("__", "_")
    # Quitamos guiones bajos sobrantes al principio o al final
    s = s.strip("_")
    return s


def esperar_nuevo_csv(download_dir: str, conocidos: set, timeout: int = 60) -> str | None:
    """Espera a que aparezca un nuevo .csv en download_dir."""
    # Calculamos el momento límite hasta el que vamos a esperar
    fin = time.time() + timeout

    # Bucle de espera hasta que aparezca el nuevo fichero o se alcance el timeout
    while time.time() < fin:
        # Si la carpeta de descarga no existe todavía, esperamos un poco
        if not os.path.isdir(download_dir):
            time.sleep(2)
            continue

        # Listamos todos los CSV actuales (ignorando temporales .crdownload)
        actuales = [
            f
            for f in os.listdir(download_dir)
            if f.lower().endswith(".csv") and not f.lower().endswith(".crdownload")
        ]

        # Buscamos los CSV que no estuvieran antes (los nuevos)
        nuevos = [f for f in actuales if f not in conocidos]

        # Si hay alguno nuevo, devolvemos la ruta del más reciente
        if nuevos:
            rutas = [os.path.join(download_dir, f) for f in nuevos]
            rutas.sort(key=os.path.getmtime, reverse=True)
            return rutas[0]

        # Si todavía no hay nada nuevo, esperamos un segundo y volvemos a comprobar
        time.sleep(2)

    # Si hemos salido del bucle, significa que no ha aparecido ningún CSV nuevo
    return None


def crear_csv_vacio(download_dir: str, provincia: str) -> str:
    """Crea un CSV vacío para la provincia indicada y devuelve su ruta."""
    # Normalizamos el nombre de la provincia para construir el nombre del archivo
    nombre_normal = normalizar_provincia(provincia)
    nombre_final = f"gasolineras_{nombre_normal}.csv"
    ruta_final = os.path.join(download_dir, nombre_final)

    # Creamos un CSV mínimo con una línea informativa
    with open(ruta_final, "w", encoding="utf-8") as f:
        f.write("sin_datos\n")

    # Mostramos por pantalla la información de lo que hemos creado
    print(f"Se ha creado un CSV vacío para la provincia {provincia}:")
    print(f"  {ruta_final}\n")
    return ruta_final


def main():
    print("Iniciando fetcher de gasolineras (todas las provincias)...\n")

    # Carpeta donde se guardarán todos los CSV de la práctica
    download_dir = r"C:\Users\User\Desktop\Master Big Data\Adquisición y transformación\Práctica\Práctica 7\data"
    os.makedirs(download_dir, exist_ok=True)
    print(f"Los CSV se guardarán en:\n  {download_dir}\n")

    # Configuramos opciones de Chrome (por ejemplo, abrir maximizado)
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")

    # Preferencias del navegador para controlar la carpeta de descarga
    prefs = {
        "download.default_directory": download_dir,   # Carpeta de descargas
        "download.prompt_for_download": False,        # No pedir confirmación al descargar
        "download.directory_upgrade": True,           # Actualizar si ya existía una config previa
        "safebrowsing.enabled": True,                 # Mantener navegación segura activada
    }
    chrome_options.add_experimental_option("prefs", prefs)

    # Inicializamos el driver de Chrome con las opciones definidas
    driver = webdriver.Chrome(options=chrome_options)

    try:
        # Forzar ruta de descarga (Chrome nuevo) usando DevTools
        try:
            driver.execute_cdp_cmd(
                "Page.setDownloadBehavior",
                {"behavior": "allow", "downloadPath": download_dir},
            )
        except Exception:
            # Si esta parte falla no es crítico, simplemente seguimos con la configuración básica
            pass

        # URL del geoportal que vamos a automatizar
        url = "https://geoportalgasolineras.es/geoportal-instalaciones/Inicio"
        print(f"Abriendo la página: {url}")
        driver.get(url)

        # ID del loader que aparece mientras la página está cargando
        loader_id = "loader-wrapper"

        print("Esperando a que desaparezca el loader inicial...")
        # Esperamos a que el loader deje de ser visible antes de tocar nada
        WebDriverWait(driver, 30).until(
            EC.invisibility_of_element((By.ID, loader_id))
        )
        print("Loader inicial desaparecido.\n")

        # Seleccionamos el tipo de búsqueda: Estaciones de servicio
        print("Seleccionando 'Estaciones de servicio'...")
        select_tipo_busqueda = Select(driver.find_element(By.ID, "tipoBusqueda"))
        select_tipo_busqueda.select_by_visible_text("Estaciones de servicio")
        time.sleep(2)

        # Seleccionamos el carburante: Diésel renovable
        print("Seleccionando carburante: Diésel renovable...")
        select_carburante = Select(driver.find_element(By.ID, "tiposcombustible_select_id"))
        select_carburante.select_by_visible_text("Diésel renovable")
        time.sleep(2)

        # Leer todas las provincias del desplegable de forma dinámica
        select_provincia = Select(driver.find_element(By.ID, "provincias_select_id"))
        provincias = [
            opt.text.strip()
            for opt in select_provincia.options
            if opt.text.strip() and opt.text.strip().upper() != "SELECCIONE"
        ]

        # Mostramos por pantalla las provincias detectadas para tener trazabilidad
        print("Provincias detectadas en el desplegable:")
        for p in provincias:
            print(" -", p)
        print()

        # Bucle principal: recorremos una a una todas las provincias
        for provincia in provincias:
            print("=" * 60)
            print(f"Descargando datos para provincia: {provincia}")
            print("=" * 60)

            try:
                # Reobtenemos el select de provincias por si el DOM ha cambiado
                select_provincia = Select(driver.find_element(By.ID, "provincias_select_id"))
                select_provincia.select_by_visible_text(provincia)
                time.sleep(1)

                # Guardamos el listado de CSV que ya existen antes de descargar uno nuevo
                existentes = set(
                    f
                    for f in os.listdir(download_dir)
                    if f.lower().endswith(".csv")
                )

                # ---- Pulsar BUSCAR con gestión del modal de errores ----------
                print("Pulsando botón Buscar...")

                exito_click_buscar = False

                # Intentamos hacer clic en Buscar, gestionando posibles interceptaciones por el modal de errores
                for intento in range(2):
                    try:
                        # Primer intento de clic normal sobre el botón Buscar
                        driver.find_element(By.ID, "botonBuscar").click()
                        exito_click_buscar = True
                        break
                    except ElementClickInterceptedException:
                        # Si el clic es interceptado, intentamos cerrar/ocultar el modal de errores
                        try:
                            modal = driver.find_element(By.ID, "modalErrores")
                            # Buscamos posibles botones dentro del modal (por ejemplo, "Cerrar" o "Aceptar")
                            botones_modal = modal.find_elements(By.TAG_NAME, "button")
                            if botones_modal:
                                # Si hay botón, clicamos el primero
                                botones_modal[0].click()
                            else:
                                # Si no hay botón, ocultamos el modal por JavaScript
                                driver.execute_script(
                                    "arguments[0].style.display='none'; arguments[0].classList.remove('in');",
                                    modal,
                                )
                            time.sleep(1)
                        except Exception:
                            # Si no se encuentra el modal, no podemos hacer mucho más en este intento
                            break

                # Si después de los intentos no hemos podido pulsar Buscar, creamos CSV vacío
                if not exito_click_buscar:
                    print("No se ha podido pulsar Buscar. Se crea CSV vacío para esta provincia.\n")
                    crear_csv_vacio(download_dir, provincia)
                    continue

                # Esperamos a que termine el loader de resultados tras pulsar Buscar
                print("Esperando a que carguen los resultados...")
                try:
                    WebDriverWait(driver, 40).until(
                        EC.invisibility_of_element((By.ID, loader_id))
                    )
                except TimeoutException:
                    # Si el loader no desaparece a tiempo, asumimos problema y generamos CSV vacío
                    print("Timeout esperando al loader. Se crea CSV vacío para esta provincia.\n")
                    crear_csv_vacio(download_dir, provincia)
                    continue

                print("Resultados cargados.")

                # ---- Botón CSV ----------------------------------------------
                csv_id = "linkDescargaCSVEstaciones"
                print("Esperando a que aparezca el botón CSV...")

                # Esperamos a que el botón CSV esté presente en el DOM
                try:
                    WebDriverWait(driver, 40).until(
                        EC.presence_of_element_located((By.ID, csv_id))
                    )
                except TimeoutException:
                    # Si no aparece el botón, creamos un CSV vacío para esta provincia
                    print("No se encontró el botón CSV. Se crea CSV vacío para esta provincia.\n")
                    crear_csv_vacio(download_dir, provincia)
                    continue

                # Localizamos el botón CSV
                boton_csv = driver.find_element(By.ID, csv_id)

                # Hacemos scroll hasta el botón para asegurar que está en pantalla
                driver.execute_script("arguments[0].scrollIntoView(true);", boton_csv)
                time.sleep(1)

                # Esperamos a que el botón esté realmente clicable
                WebDriverWait(driver, 20).until(
                    EC.element_to_be_clickable((By.ID, csv_id))
                )

                print("Pulsando el botón CSV...")
                # Usamos JavaScript para hacer clic en el botón
                driver.execute_script("arguments[0].click();", boton_csv)

                print("Esperando a que se descargue el CSV...")
                # Esperamos a que aparezca un nuevo CSV en la carpeta de descargas
                ruta_nueva = esperar_nuevo_csv(download_dir, existentes, timeout=60)

                # Si no se ha descargado nada nuevo, creamos CSV vacío
                if ruta_nueva is None:
                    print(f"No se ha encontrado CSV nuevo para {provincia}. Se crea CSV vacío.\n")
                    crear_csv_vacio(download_dir, provincia)
                    continue

                # Renombrar CSV descargado con el nombre normalizado de la provincia
                nombre_normal = normalizar_provincia(provincia)
                nombre_final = f"gasolineras_{nombre_normal}.csv"
                destino_final = os.path.join(download_dir, nombre_final)

                # Si ya existía un archivo con ese nombre, lo eliminamos para sobrescribir de forma limpia
                if os.path.exists(destino_final):
                    os.remove(destino_final)

                # Movemos/renombramos el archivo descargado a su nombre definitivo
                os.replace(ruta_nueva, destino_final)
                print(f"CSV guardado como:\n  {destino_final}\n")

            except Exception as e:
                # Si ocurre cualquier error imprevisto en esta provincia, lo mostramos
                print(f"Error procesando provincia {provincia}: {e}")
                print("Se crea CSV vacío y se continúa con la siguiente.\n")
                crear_csv_vacio(download_dir, provincia)
                continue

        # Al terminar el bucle, habremos generado un CSV (real o vacío) para cada provincia
        print("\nProceso completado para todas las provincias (cada una con su CSV).")

    except Exception as e:
        # Capturamos cualquier error global del proceso principal
        print("\nHa ocurrido un error general durante la ejecución:")
        print(e)

    finally:
        # Cerramos el navegador siempre, ocurra lo que ocurra
        print("\nCerrando navegador...")
        driver.quit()
        print("Navegador cerrado correctamente.")


if __name__ == "__main__":
    # Punto de entrada del script
    main()
