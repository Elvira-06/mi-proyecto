"""Modelo del Reporte 5; consulta los datos del módulo de origen 5."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 5
MODULO_ORIGEN = 5

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
