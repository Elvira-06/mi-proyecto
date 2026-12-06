"""Modelo del Reporte 4; consulta los datos del módulo de origen 4."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 4
MODULO_ORIGEN = 4

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
