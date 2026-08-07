import time
from datetime import datetime,timedelta
from dotenv import load_dotenv
import os

def get_sql_server_config():
    # Esto asegura que si la variable no existe, se muestre un error.
    load_dotenv()
    try:
        return {
            "DRIVER": os.getenv("DRIVER"),
            "SERVER": os.getenv("SERVER"),
            # Se usa DB_USER en lugar de USER: en Linux "USER" es una variable
            # reservada del sistema (nombre de usuario del SO) y pisa el .env.
            "USER": os.getenv("DB_USER"),    
            "PASSWORD": os.getenv("PASSWORD"),
            "DATABASE": os.getenv("DATABASE")
        }
    except Exception as e:
        print(f"Error {e}")
        return None
    
# Cargar la configuración principal
SQL_SERVER_CONFIG = get_sql_server_config()

# OBTENER FECHA Y HORA ACTUAL
FECHA_HORA = datetime.now()
FECHA_ACTUAL = datetime.now().date()
FECHA_ANTERIOR = datetime.now().date() - timedelta(days=1)
HORA_ACTUAL = time.strftime('%H:%M')

# DECLARACION DE VARIABLES URL (FUENTE: GESTION)
URL_GESTION = {
    'empresas': 'https://gestion.pe/economia/empresas/',
    'finanzas': 'https://gestion.pe/tu-dinero/finanzas-personales/',
    'ultimas_noticias': 'https://gestion.pe/ultimas-noticias/'
}

# DECLARACION DE VARIABLES URL (FUENTE: RPP)
URL_RPP = {
    'ultimas_noticias': 'https://rpp.pe/ultimas-noticias',
    'politica': 'https://rpp.pe/politica',
    'actualidad':'https://rpp.pe/actualidad'
}

# Diccionario interno de coordenadas para no alterar tu config.py
# Mapeamos el nombre de la categoría/distrito a su Latitud y Longitud
COORDENADAS_DISTRITOS = {
    'miraflores': {'lat': -12.1225, 'lon': -77.0281},
    'san isidro': {'lat': -12.0974, 'lon': -77.0347},
    'lima': {'lat': -12.0464, 'lon': -77.0428},
    'santiago de surco': {'lat': -12.1444, 'lon': -76.9747},
    'la molina': {'lat': -12.0761, 'lon': -76.9269},
    'san borja': {'lat': -12.1072, 'lon': -77.0001},
    # Agrega aquí otros distritos si los necesitas en minúsculas
}

# DECLARAMOS LISTA CON PALABRAS CLAVES DE FILTRADO
PALABRAS_CLAVE = ['huelga', 'paro','AFP','sueldo','feriado','sueldo','delincuencia','robo','temblor','lima','apuestas','aumento','Clima','robo','casino','guerra','legales']

# Definir constantes de la aplicación (usadas por app.py y database_connector.py) - Si SQL_SERVER_CONFIG falla o está incompleto, asignamos valores de error.
if SQL_SERVER_CONFIG and all(SQL_SERVER_CONFIG.values()):
    # Valores específicos proporcionados por el usuario
    TARGET_TABLE = "origen.noticia_clima" # Nombre de la tabla de destino en SQL Server
    KEY_COLUMN = "fecha,hora,distrito,tipo,fuente" # Columna(s) clave para la comparación
else:
    TARGET_TABLE = "ERROR_TABLE_CHECK_CONFIG"
    KEY_COLUMN = "ERROR_ID_CHECK_CONFIG"