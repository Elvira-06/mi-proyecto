"""Modelo del Reporte 3; consulta los datos del módulo de origen 3."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 3
MODULO_ORIGEN = 3

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
