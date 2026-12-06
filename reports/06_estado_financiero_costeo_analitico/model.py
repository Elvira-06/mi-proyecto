"""Modelo del Reporte 6; consulta los datos del módulo de origen 6."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 6
MODULO_ORIGEN = 6

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
