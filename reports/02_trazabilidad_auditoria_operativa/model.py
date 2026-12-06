"""Modelo del Reporte 2; consulta los datos del módulo de origen 2."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 2
MODULO_ORIGEN = 2

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
