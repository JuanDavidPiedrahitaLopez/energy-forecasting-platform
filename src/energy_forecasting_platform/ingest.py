# orquesta la ingesta de SMARD: verifica - descarga - almacena en raw - valida
import uuid
from datetime import datetime, timezone

import requests
from databricks.sdk import WorkspaceClient
from pydantic import ValidationError

from energy_forecasting_platform.models import SMARDIndex
from energy_forecasting_platform.raw import (
    DuplicatedLoadError,
    route_raw,
    save_log,
    save_raw,
    verify_file_not_loaded
)
from energy_forecasting_platform.smard_client import (
    Resolution, 
    download, 
    url_index
)

# inserta registro de ejecución en la tabla de registros
def _record(w: WorkspaceClient, id_load: str, url: str, status: str,
            message: str = "", raw_file: str | None = None, n_records: int = 0) -> None:
    save_log(
        w, {
            "id_load": id_load, # id de carga (dentificador único)
            "excecution_date": datetime.now(timezone.utc).isoformat(), #fecha de carga
            "url": url, #url del archivo
            "raw_file": raw_file, # archivo
            "status": status, # estado de la carga
            "message": message, # mensaje
            "n_records": n_records, # número de registros
        })

def load_index(w: WorkspaceClient, filter_code: str = "410", region: str ="DE",
               resolution: Resolution = "day") -> SMARDIndex:

    id_load = str(uuid.uuid4()) # identificador punico
    url = url_index(filter_code, region, resolution) # url para datos en un timestamp
    route = route_raw("indexes", f"index_{filter_code}_{region}_{resolution}") # ruta de raw para almacenar

    # 1. Validación de carga de archivo de hoy
    try:
        response = download(url)
    except requests.RequestException as e:
        _record(w, id_load, url, "error_http", str(e))
        raise RuntimeError(f"Download failed: {url}") from e

    # 2. guardar los bytes originales
    save_raw(w, response.content, route)

    # 3. Validar
    try:
        index = SMARDIndex.model_validate_json(response.content)
    except ValidationError as e:
        _record(w, id_load, url, "error_validaton", str(e), route)
        raise

    #4. registrar con éxito
    _record(w, id_load, url, "ok", raw_file=route, n_records=len(index.timestamps))
    return index

def main() -> None:
    # en local se carga en .env, en databricks se omite
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    w = WorkspaceClient()
    index = load_index(w)
    print(f"{len(index.timestamps)} valid timestamps")

if __name__ == "__main__":
    main()