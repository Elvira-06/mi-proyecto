"""Modelo del Reporte 10; consulta los datos del módulo de origen 10."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 10
MODULO_ORIGEN = 10

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
