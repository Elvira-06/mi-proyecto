"""Modelo del Módulo 2: Operaciones & Procesos de Negocio.
Por ahora delega las operaciones comunes al repositorio SQLite central.
"""
from models import modulo_model as repositorio

NUMERO_MODULO = 2
NOMBRE_MODULO = 'Operaciones & Procesos de Negocio'

def listar(busqueda=""):
    return repositorio.listar_completo(NUMERO_MODULO, busqueda)

def obtener(registro_id):
    return repositorio.obtener(NUMERO_MODULO, registro_id)

def crear(codigo, descripcion, estatus_id):
    return repositorio.crear(NUMERO_MODULO, codigo, descripcion, estatus_id)

def actualizar(registro_id, codigo, descripcion, estatus_id):
    return repositorio.actualizar(NUMERO_MODULO, registro_id, codigo, descripcion, estatus_id)

def eliminar(registro_id):
    return repositorio.eliminar(NUMERO_MODULO, registro_id)


# Operaciones específicas del módulo 02, persistidas en su tabla SQLite propia.
def campos_especificos():
    return repositorio.campos_modulo(NUMERO_MODULO)

def obtener_detalle(registro_id):
    return repositorio.obtener_campos(NUMERO_MODULO, registro_id)

def crear_especifico(codigo, descripcion, estatus_id, datos):
    return repositorio.crear_completo(NUMERO_MODULO, codigo, descripcion, estatus_id, datos)

def actualizar_especifico(registro_id, codigo, descripcion, estatus_id, datos):
    return repositorio.actualizar_completo(NUMERO_MODULO, registro_id, codigo, descripcion, estatus_id, datos)
# Servicio POO del módulo 02.
from models.servicio_base import ServicioModulo
class OperacionesProcesosNegocioService(ServicioModulo):
    """Servicio orientado a objetos del módulo 02."""
    def __init__(self):
        super().__init__(__import__(__name__, fromlist=["*"]), NUMERO_MODULO, NOMBRE_MODULO)
servicio = OperacionesProcesosNegocioService()
