"""Modelo del Reporte 1; consulta los datos del módulo de origen 1."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 1
MODULO_ORIGEN = 1

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
