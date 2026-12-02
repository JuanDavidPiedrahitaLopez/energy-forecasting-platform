# cliente HTTP para smard: arma las urls y descarga

from typing import Literal
import requests

base_url = "https://www.smard.de/app/chart_data"

# solo son validas esta resoluciones: Pylance avisa si se escribe otra
Resolution = Literal["hour", "quarterhour", "day", "week", "month", "year"]

def url_index(filter_code: str, region: str, resolution: Resolution) -> str:
    return f"{base_url}/{filter_code}/{region}/index_{resolution}.json"

def url_series(filter_code: str, region:str, resolution: Resolution, timestamp: int) -> str:
    # url del bloque de datos que empieza en ese timestamp
    return (
        f"{base_url}/{filter_code}/{region}/"
        f"{filter_code}_{region}_{resolution}_{timestamp}.json"
    )

def download(url: str, timeout: int = 20) -> requests.Response:
    # GET a SMARD, lanza requests.RequestsException si algo falla
    response = requests.get(url, timeout=timeout)
    response.raise_for_status() # convierte los errores 4xx y 5xx en HTTPError
    return response