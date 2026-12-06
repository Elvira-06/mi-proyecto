"""Modelo del Reporte 9; consulta los datos del módulo de origen 9."""
from models import reporte_model as repositorio

NUMERO_REPORTE = 9
MODULO_ORIGEN = 9

def obtener_datos():
    return repositorio.datos_reporte(MODULO_ORIGEN)
