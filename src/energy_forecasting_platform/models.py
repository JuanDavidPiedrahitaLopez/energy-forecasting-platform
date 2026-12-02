# Modelos Pydantic para las respuestas de SMARD
from pydantic import (
    BaseModel, # modelo base
    Field, # validador de campo
    PositiveInt, # tipo para los elementos del array
    field_validator # validador personalizado
)

class SMARDIndex(BaseModel):
    # Respuesta de index_{resolution}.json - lista de timestamps disponibles
    
    # PositiveInt: rechaza ceros y negativos
    timestamps: list[PositiveInt] = Field(min_length=1)

    @field_validator("timestamps") # validador del array de timestamps
    @classmethod #metodo de clase
    def validate_order(cls, values:list[int]) -> list[int]: # función para validar orden

        # valida si el array de timestamps no está ordenado
        if values != sorted(values):
            raise ValueError("The timestamps arent sorted")

        # valida si hay timestamps repetidos
        if len(values) != len(set(values)):
            raise ValueError("There are repeated timestamps")

        return values

# Validador para el objeto que se obtiene al llamar un timestamp en específico (serie)
class SMARDSerie(BaseModel):
    # respuesta de {filtro}_{region}_{resolucion}_{timestamp}.json
    # cada punto es [timestamp_ms, valor]. El valor puede venir nulo

    # objeto que recibe la respuesta de la serie 
    series: list[tuple[PositiveInt, float | None]] = Field(min_length=1)
    # el objeto series de vuelve  un array de arrays de dos componentes: la primera es el timestamps de la observación,
    # la segunda es el valor de la serie

    @field_validator("series")
    @classmethod
    def validate_order(cls, values: list[tuple[int, float | None]]) -> list[int, float | None]:
        
        ts = [t for t, _ in values]
        if len(ts) == 0:
            raise ValueError("there is no data")

        return values
