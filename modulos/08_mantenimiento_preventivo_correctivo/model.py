"""Modelo funcional de Mantenimiento Preventivo y Correctivo."""
from models import modulo_model as repositorio
from database.conexion import conectar
NUMERO_MODULO=8
NOMBRE_MODULO='Mantenimiento Preventivo & Correctivo'
def listar(busqueda=''): return repositorio.listar(NUMERO_MODULO,busqueda)
def obtener(registro_id): return repositorio.obtener(NUMERO_MODULO,registro_id)
def crear(codigo,descripcion,estatus_id,campos=None): return repositorio.crear_completo(NUMERO_MODULO,codigo,descripcion,estatus_id,campos or {})
def actualizar(registro_id,codigo,descripcion,estatus_id,campos=None): return repositorio.actualizar_completo(NUMERO_MODULO,registro_id,codigo,descripcion,estatus_id,campos or {})
def eliminar(registro_id): return repositorio.eliminar(NUMERO_MODULO,registro_id)
def ordenes(registro_id):
    with conectar() as c: return c.execute('SELECT * FROM tbl_9_m8_ordenes WHERE base_id=? ORDER BY id DESC',(registro_id,)).fetchall()
def crear_orden(registro_id,tipo,fecha,tecnico,descripcion,prioridad):
    if not all([tipo,fecha,tecnico,descripcion]): raise ValueError('Completa los campos obligatorios de la orden')
    with conectar() as c: c.execute('INSERT INTO tbl_9_m8_ordenes(base_id,tipo,fecha,tecnico,descripcion,prioridad) VALUES(?,?,?,?,?,?)',(registro_id,tipo,fecha,tecnico,descripcion,prioridad))

def actualizar_estado_orden(orden_id, estado):
    if estado not in ('Programada','En ejecución','Completada','Cancelada'):
        raise ValueError('Estado de orden no válido')
    with conectar() as c:
        return c.execute('UPDATE tbl_9_m8_ordenes SET estado=? WHERE id=?',(estado,orden_id)).rowcount


def campos_especificos():
    """Definición de campos que la vista muestra y el controlador valida."""
    return repositorio.campos_modulo(NUMERO_MODULO)
# Servicio POO del módulo 08.
from models.servicio_base import ServicioModulo
class MantenimientoPreventivoCorrectivoService(ServicioModulo):
    """Servicio orientado a objetos del módulo 08."""
    def __init__(self):
        super().__init__(__import__(__name__, fromlist=["*"]), NUMERO_MODULO, NOMBRE_MODULO)
servicio = MantenimientoPreventivoCorrectivoService()
