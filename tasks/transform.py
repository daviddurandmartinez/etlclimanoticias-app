import pandas as pd
from prefect import task
from config import PALABRAS_CLAVE

URL = "https://neoauto.com/venta-de-autos-nuevos"

@task
def transform(data):

    transform_data = pd.DataFrame(data)

    # NUEVO: Forzar conversión a Datetime Esto soluciona el error 22007 al enviar objetos fecha nativos
    transform_data['fecha'] = pd.to_datetime(transform_data['fecha'], errors='coerce').dt.date 
    transform_data['fecha_extraccion'] = pd.to_datetime(transform_data['fecha_extraccion'], errors='coerce') 
    transform_data = transform_data.dropna(subset=['fecha', 'fecha_extraccion'])  # Limpiar posibles errores de conversión (filas con fechas nulas)
    
    #busqueda = '|'.join(PALABRAS_CLAVE)
    #transform_data = transform_data[transform_data['noticia'].str.contains(busqueda, case=False, na=False)]

    return transform_data