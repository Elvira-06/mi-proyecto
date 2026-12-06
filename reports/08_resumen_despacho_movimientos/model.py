"""Modelo del Reporte 8; consulta los datos del módulo de origen 8."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 8
MODULO_ORIGEN = 8

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
