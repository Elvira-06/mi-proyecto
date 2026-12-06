"""Modelo del Reporte 7; consulta los datos del módulo de origen 7."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 7
MODULO_ORIGEN = 7

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
