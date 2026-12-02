# Escritura en la capa raw
import io
import json
from datetime import date, datetime

from databricks.sdk import WorkspaceClient
from databricks.sdk.errors import NotFound

volume = '/Volumes/data_api_smard/raw/smard'

class DuplicatedLoadError(FileExistsError):
    """el archivo con la fecha de hoy ya existe"""

def _directory(folder: str) -> str:
    # carpeta particionada por la fecha de ingesta
    return f'{volume}/{folder}/fecha_ingesta={date.today().isoformat()}'

def route_raw(folder: str, name: str) -> str:
    #ruta fija del archivo de la fecha (esto solo aplica para los timestamps)
    return f"{_directory(folder)}/{name}.json"


def exist_file(w: WorkspaceClient, route: str) -> bool:
    try:
        w.files.get_metadata(route)
        return True
    except NotFound:
        return False
    
def verify_file_not_loaded(w: WorkspaceClient, route: str) -> None:
    if exist_file(w, route):
        raise DuplicatedLoadError(f"The route {route} already exists.")

def save_raw(w: WorkspaceClient, content: bytes, route: str) -> str:
    verify_file_not_loaded(w, route)
    w.files.create_directory(route.rsplit("/", 1)[0])  # carpeta del archivo
    w.files.upload(route, io.BytesIO(content), overwrite=False)
    return route


def save_log(w: WorkspaceClient, record: dict) -> str:
    # guarda el registro de la carga en logs/ (luego autoloader lo lleva a ops.ingesta_log)
    directory = _directory("_logs") # crea el directorio logs
    w.files.create_directory(directory) #
    route = f"{directory}/{record['id_load']}.json"
    content = json.dumps(record, ensure_ascii=False).encode("utf-8")
    w.files.upload(route, io.BytesIO(content), overwrite=False)
    return route