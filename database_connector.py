from sqlalchemy import create_engine, text
from config import SQL_SERVER_CONFIG, TARGET_TABLE, KEY_COLUMN
import urllib

def create_sqlalchemy_engine():

    if not SQL_SERVER_CONFIG or not all(SQL_SERVER_CONFIG.values()):
        return None
    
    driver_name = urllib.parse.quote_plus(SQL_SERVER_CONFIG["DRIVER"].strip('{}'))
    username = SQL_SERVER_CONFIG["USER"]
    server = SQL_SERVER_CONFIG["SERVER"]
    database = SQL_SERVER_CONFIG["DATABASE"]
    password = urllib.parse.quote_plus(SQL_SERVER_CONFIG["PASSWORD"])
    
    # Encrypt=yes es obligatorio en ODBC Driver 18 y compatible con Driver 17.
    # TrustServerCertificate=yes evita errores de TLS con certificados autofirmados.
    conn_str = (
        f'mssql+pyodbc://{username}:{password}@{server}/{database}?'
        f'driver={driver_name}&Encrypt=yes&TrustServerCertificate=yes'
    )
    
    try:
        engine = create_engine(conn_str, pool_recycle=600, pool_pre_ping=True, pool_size=5, max_overflow=10)
        return engine
    except Exception as e:
        print(f"Error creando el motor: {e}")
        return None