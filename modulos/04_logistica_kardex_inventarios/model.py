"""Modelo funcional de Logística, Kardex e Inventarios."""
from models import modulo_model as repositorio
from database.conexion import conectar
NUMERO_MODULO=4
NOMBRE_MODULO='Logística, Kardex & Inventarios'
def listar(busqueda=''): return repositorio.listar(NUMERO_MODULO,busqueda)
def obtener(registro_id): return repositorio.obtener(NUMERO_MODULO,registro_id)
def crear(codigo,descripcion,estatus_id,campos=None): return repositorio.crear_completo(NUMERO_MODULO,codigo,descripcion,estatus_id,campos or {})
def actualizar(registro_id,codigo,descripcion,estatus_id,campos=None): return repositorio.actualizar_completo(NUMERO_MODULO,registro_id,codigo,descripcion,estatus_id,campos or {})
def eliminar(registro_id): return repositorio.eliminar(NUMERO_MODULO,registro_id)
def movimientos(registro_id):
    with conectar() as c: return c.execute('SELECT * FROM tbl_9_m4_movimientos WHERE base_id=? ORDER BY id DESC',(registro_id,)).fetchall()
def registrar_movimiento(registro_id,tipo,cantidad,referencia,observacion=''):
    if tipo not in ('Entrada','Salida'): raise ValueError('Selecciona Entrada o Salida')
    if not referencia.strip(): raise ValueError('La referencia del movimiento es obligatoria')
    cantidad=float(cantidad)
    if cantidad<=0: raise ValueError('La cantidad debe ser mayor que cero')
    with conectar() as c:
        row=c.execute('SELECT stock FROM tbl_9_m4_detalle WHERE base_id=?',(registro_id,)).fetchone()
        if not row: raise ValueError('No existe el artículo')
        stock=float(row['stock'] or 0)
        if tipo=='Salida' and cantidad>stock: raise ValueError('Stock insuficiente para la salida')
        nuevo=stock+cantidad if tipo=='Entrada' else stock-cantidad
        c.execute('UPDATE tbl_9_m4_detalle SET stock=? WHERE base_id=?',(nuevo,registro_id))
        c.execute('INSERT INTO tbl_9_m4_movimientos(base_id,tipo,cantidad,stock_resultante,referencia,observacion) VALUES(?,?,?,?,?,?)',(registro_id,tipo,cantidad,nuevo,referencia,observacion))
    return nuevo


def campos_especificos():
    """Definición de campos que la vista muestra y el controlador valida."""
    return repositorio.campos_modulo(NUMERO_MODULO)
# Servicio POO del módulo 04.
from models.servicio_base import ServicioModulo
class LogisticaKardexInventariosService(ServicioModulo):
    """Servicio orientado a objetos del módulo 04."""
    def __init__(self):
        super().__init__(__import__(__name__, fromlist=["*"]), NUMERO_MODULO, NOMBRE_MODULO)
servicio = LogisticaKardexInventariosService()
