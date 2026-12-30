# lógica: un test positivo comprueba que los datos buenos pasan, y uno negativo comprueba que los datos malos se rechazan.

# Herramienta que ejecuta los tests
import pytest

# ValidationError: la excepción que lanza pydantic cuando los datos no cumplen el modelo
from pydantic import ValidationError

# modelo que se quiere probar
from energy_forecasting_platform.models import SMARDIndex

# Pytest ejecuta toda función cuyo nombre empiece por "test_"
def test_indice_valido():
    # se le pasa un diccionario como el que devuelve SMARD, con datos correctos
    index = SMARDIndex.model_validate({"timestamps": [1,2,3]})

    #assert: esto debe ser verdad, si es falso el test falla
    # se comprueba que el modelo conserva la lista tal cual
    assert index.timestamps == [1,2,3]

# parametrize: ejecuta el mismo test una vez por cada valor de la lista
# metiendo cada valor en elargumento "timestamps
# con una sola función se prueba 4 casos distintos

@pytest.mark.parametrize("timestamps", [
    [], # caso 1: lista vacía: debe fallar por min_lenght = 1
    [3,1,2], # caso 2: desordenada, debe fallar por validador de orden
    [-5,1], # caso 3: un negativo, debe fallar por positiveint
    ["a", 1] # caso 4: un texto donde va un número: debe fallar por tipo int
])

def test_invalid_index(timestamps):
    # pytest.raises(x): el test PASA solo si el código de adentro lanza x
    # si el model_validate NO lanza ValidationError, el test falla
    # (significa que el modelo dejó pasar datos malos)
    with pytest.raises(ValidationError):
        SMARDIndex.model_validate({"timestamps": timestamps})


def test_clave_mal_escrita():
    # la clave dice "timestamp" (sin s) asi que el campo obligatorio es "timestamps"
    # pydantic debe quejarse de que falta un valor requerido.
    with pytest.raises(ValidationError):
        SMARDIndex.model_validate({"timestamp": [1,2]})

