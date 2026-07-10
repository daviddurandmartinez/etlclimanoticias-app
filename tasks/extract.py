from prefect import task
from PIL import Image
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from config import FECHA_ACTUAL,FECHA_ANTERIOR,FECHA_HORA,HORA_ACTUAL,URL_RPP,URL_GESTION,KEY_COLUMN,COORDENADAS_DISTRITOS

# 1. PASO CRUCIAL: Añadir cabeceras para parecer un navegador humano
headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.8,en-US;q=0.5,en;q=0.3",
    }

def get_fecha_hora(hora):
    hora_web = datetime.strptime(hora[0:5],'%H:%M').time()
    hora_actual = datetime.now().time()
    if hora_actual >= hora_web:
        return FECHA_ACTUAL
    else:
        return FECHA_ANTERIOR
    
def get_gestion_content(url):
    response = requests.get(url, headers=headers) #Solicitud http y obtener contenido
    if response.status_code == 200: #Si la respuesta es exitosa
        content = response.text #Obtenemos contenido del maquetadao
        soup = BeautifulSoup(content,'html.parser') #Pasar el contenido HTML a objeto soup
        return soup
    else:
        return None

@task    
def extract():
    LISTA_GESTION_CLIMA = []

    #FUENTE: RPP (NOTICIAS)
    for categoria, url in URL_RPP.items():
        soup = get_gestion_content(url)
        noticias = soup.find_all('div', class_='news__data') 
        for noticia in noticias:
            try:
                titulo = noticia.find('h2', class_='news__title').find('a').get_text(strip=True)
                hora = noticia.find('div', class_='news__info').find('time').get_text(strip=True)
                hora_noticia = datetime.strptime(hora[0:5],'%H:%M').strftime('%H:%M')
                fecha_noticia = get_fecha_hora(hora)
            except AttributeError:
                titulo = None 
                
            if titulo != None:
                    LISTA_GESTION_CLIMA.append({
                         'fecha': fecha_noticia,
                         'hora': hora_noticia,
                         'noticia': titulo,
                         'temperatura': "S/E",
                         'distrito': "S/E",
                         'tipo':categoria,
                         'fuente':'rpp',
                         'fecha_extraccion': FECHA_HORA
                         })   

    #FUENTE: GESTION (NOTICIAS)
    for categoria, url in URL_GESTION.items():
        soup = get_gestion_content(url)
        noticias = soup.find_all('div', class_='story-item__bottom flex lg:pb-15')
        for noticia in noticias:
            try:
                titulo = noticia.find('div', class_='story-item__information-box w-full').find('a').get_text(strip=True)
                fecha = noticia.find('div', class_='story-item__top flex items-center md:flex-col md:items-start').find('p').get_text(strip=True)
                hora_noticia = datetime.strptime(fecha[-5:],'%H:%M').strftime('%H:%M')
                fecha_noticia = datetime.strptime(fecha[:10],'%d/%m/%Y').date()
            except ValueError:
                titulo = None
                hora_noticia = HORA_ACTUAL
                fecha_noticia = FECHA_ACTUAL

            if titulo != None:
                LISTA_GESTION_CLIMA.append({
                            'fecha': fecha_noticia,
                            'hora': hora_noticia,
                            'noticia': titulo,
                            'temperatura': "S/E",
                            'distrito': "S/E",
                            'tipo': categoria,
                            'fuente':'gestion',
                            'fecha_extraccion': FECHA_HORA
                            })

    # FUENTE: CLIMA (Iteramos directamente sobre el diccionario de coordenadas)
    for distrito, coordenadas in COORDENADAS_DISTRITOS.items():
        try:
            # Formateamos el nombre original para mantener consistencia visual en el DataFrame (ej. "Miraflores")
            categoria = distrito.title()
            
            lat = coordenadas['lat']
            lon = coordenadas['lon']

            # Consulta directa a la API meteorológica limpia
            api_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m&timezone=America/Lima"
            response = requests.get(api_url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                lista_tiempos = data['hourly']['time']
                lista_temps = data['hourly']['temperature_2m']
                
                # Encontrar la hora actual del sistema para saber desde dónde empezar ("Ahora")
                hora_actual_sistema = datetime.now().hour
                es_primero = True
                
                for timestamp, temp in zip(lista_tiempos, lista_temps):
                    dt = datetime.fromisoformat(timestamp)
                    
                    # 1. Filtrar solo para el día de hoy
                    if dt.date() != datetime.now().date():
                        continue
                    
                    # 2. Filtrar para que empiece desde la hora actual hacia adelante (Rango: "Ahora" hasta las 23:00)
                    if dt.hour < hora_actual_sistema:
                        continue
                        
                    hora_str = dt.strftime('%H:%M')
                    
                    # Mantener tu estructura original de "Ahora"
                    hora_web = "Ahora" if es_primero else hora_str
                    es_primero = False
                    
                    LISTA_GESTION_CLIMA.append({
                        'fecha': FECHA_ACTUAL,
                        'hora_web': hora_web,
                        'hora': hora_str,
                        'noticia': f'Clima en {categoria}',
                        'temperatura': f"{round(temp)}°",
                        'distrito': categoria,
                        'tipo': 'clima',
                        'fuente': 'weather',  # Identificador para tu trazabilidad
                        'fecha_extraccion': FECHA_HORA
                    })
                        
        except Exception as e:
            print(f"Error procesando el clima de {categoria}: {e}")
            continue

    # Construcción y retorno del DataFrame estructurado
    if LISTA_GESTION_CLIMA:
        extract_data = pd.DataFrame(LISTA_GESTION_CLIMA,columns=['fecha','hora','noticia','temperatura','distrito','tipo','fuente','fecha_extraccion'])
    else:
        extract_data = pd.DataFrame(columns=['fecha', 'hora', 'noticia', 'temperatura', 'distrito', 'tipo', 'fuente', 'fecha_extraccion'])
        
    return extract_data