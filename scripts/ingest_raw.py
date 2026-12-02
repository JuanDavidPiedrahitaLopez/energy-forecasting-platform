"""
SMARD - plataforma de información de la agencia federal de redes
sobre el mercado eléctrico aleman
Los datos se solicitan mediante una petición GET siumple, los resultados
se filtran mediante parámetros de ruta (query params)
filtros
Parámetro:resolución
- 'hour': cada hora
- 'quarterhour': cada 15 min
- 'day': cada día
- 'week': cada semana
- 'month': cada mes
- 'year': cada año 

Posibles códigos para filtrar (valor igual para filtercopy):

- '1223': generación de electricidad: lignito
- '1224': generación de electricidad: energía nuclear
- '1225': generación de electricidad: eólica marina
- '1226': generación de electricidad: hidroeléctrica
- '1227': generación de electricidad: otra convencional
- '1228': generación de electricidad: otras energías renovables
- '4066': generación de electricidad: biomasa
- '4067': generación de electricidad: eólica terrestre
- '4068': generación de electricidad: fotovoltaica
- '4069': generación de electricidad: hulla
- '4070': generación de electricidad: almacenamiento por bombeo
- '4071': generación de electricidad: gas natural 
- '410': consumo de energía total (carga de la red) 
- '4359': consumo de energía total: carga residual
- '4387': consumo de energía: almacenamiento bombeado

 Parámetro: región (el parámetro regioCopy debe coincidir con el de region)
 País / zona regulatoria / área de mercado
 - DE - Alemania
 - AT - Austria
 - LU - Luxemburgo 
 - DE-LU - Zona de mercado: DE/LU (desde el 01/10/2018) 
 - DE-AT-LU - Zona de mercado DE/AT/LU (Hasta el 30/09/2018)
 - 50Hertz - zona de control (DE): 50Hertz
 - Zona de control 'Amprion' (DE): Amprion
 - 'TenneT' - Zona de control (DE): TenneT
 - 'TransnetBW' - Zona de control (DE): TransnetBW
 - 'APG' - Zona de control (AT): APG
 - 'Creos' - Zona de control (LU): Creos
"""

# Se importan las librerías
import requests # para manejar las solicitudes HTTP
from pydantic import (
    BaseModel, # para instanciar el validador
    field_validator, # validador personalizado
    ValidationError # excepción de validación
)
from datetime import datetime, date
import io
import uuid
from databricks.sdk import WorkspaceClient
from dotenv import load_dotenv
import json

# se define el validador para verificar que los datos obtenidos por 
# la API si sean enteros
# se evalua el tipado (el campo se llama igual a como viene 
# de la respuesta de la API)
# validador para los datos de la petición de la url 1
class SMARDIndex_timestamps(BaseModel):
    timestamps: list[int] # lista de enteros

    @field_validator("timestamps") # validador del campo de timestamps
    @classmethod
    def validate_timestamps(cls, values:list[int] -> list[int]):
        # si no hay valores, devuelve error de valores  
        if not values: 
            raise ValueError("The call has returned an empty list")

        # valida si algun indice de los devueltos es negativo o cero
        if any(v <= 0 for v in values):
            raise ValueError("exists negative times")

        # valida si la lista de timestamps no está ordenada
        if values != sorted(values):
            raise ValueError("The timestamps isn't ordered")

        return values


    