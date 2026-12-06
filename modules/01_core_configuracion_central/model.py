from database.conexion import conectar
from models import modulo_model as repositorio

NUMERO_MODULO = 1
NOMBRE_MODULO = 'Core & Configuración Central'

def resumen():
    with conectar() as c:
        return {
            'configuraciones': c.execute('SELECT COUNT(*) FROM core_configuracion').fetchone()[0],
            'parametros': c.execute('SELECT COUNT(*) FROM core_parametros').fetchone()[0],
            'usuarios': c.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0],
            'asignaciones': c.execute('SELECT COUNT(*) FROM core_asignaciones').fetchone()[0],
            'activos': c.execute("SELECT COUNT(*) FROM core_parametros WHERE estado='Activo'").fetchone()[0],
        }

def listar_configuraciones(q=''):
    with conectar() as c:
        return c.execute('''SELECT * FROM core_configuracion
            WHERE codigo LIKE ? OR nombre_sistema LIKE ? OR empresa LIKE ? ORDER BY id DESC''',
            (f'%{q}%',f'%{q}%',f'%{q}%')).fetchall()

def obtener_configuracion(id):
    with conectar() as c: return c.execute('SELECT * FROM core_configuracion WHERE id=?',(id,)).fetchone()

def guardar_configuracion(data, id=None):
    with conectar() as c:
        if id:
            c.execute('''UPDATE core_configuracion SET codigo=?,nombre_sistema=?,empresa=?,version_sistema=?,
                zona_horaria=?,idioma=?,moneda=?,entorno=?,modo_mantenimiento=?,descripcion=?,estado=?,
                updated_at=CURRENT_TIMESTAMP WHERE id=?''', (*data,id))
            registrar('ACTUALIZAR','Configuración central',f'Actualización del registro {data[0]}',c)
        else:
            cur=c.execute('''INSERT INTO core_configuracion
                (codigo,nombre_sistema,empresa,version_sistema,zona_horaria,idioma,moneda,entorno,modo_mantenimiento,descripcion,estado)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)''',data)
            registrar('CREAR','Configuración central',f'Creación del registro {data[0]}',c)
            return cur.lastrowid

def eliminar_configuracion(id):
    with conectar() as c:
        row=c.execute('SELECT codigo FROM core_configuracion WHERE id=?',(id,)).fetchone()
        if row:
            c.execute('DELETE FROM core_configuracion WHERE id=?',(id,))
            registrar('ELIMINAR','Configuración central',f'Eliminación del registro {row[0]}',c)
            return True
        return False

def listar_parametros(q=''):
    with conectar() as c:
        return c.execute('''SELECT * FROM core_parametros WHERE codigo LIKE ? OR nombre LIKE ? OR categoria LIKE ?
            ORDER BY categoria,nombre''',(f'%{q}%',f'%{q}%',f'%{q}%')).fetchall()

def obtener_parametro(id):
    with conectar() as c: return c.execute('SELECT * FROM core_parametros WHERE id=?',(id,)).fetchone()

def guardar_parametro(data,id=None):
    with conectar() as c:
        if id:
            c.execute('''UPDATE core_parametros SET codigo=?,nombre=?,categoria=?,valor=?,version=?,descripcion=?,estado=?,
                updated_at=CURRENT_TIMESTAMP WHERE id=?''',(*data,id))
            registrar('ACTUALIZAR','Parámetro',f'Actualización del parámetro {data[0]}',c)
        else:
            cur=c.execute('''INSERT INTO core_parametros(codigo,nombre,categoria,valor,version,descripcion,estado)
                VALUES (?,?,?,?,?,?,?)''',data)
            registrar('CREAR','Parámetro',f'Creación del parámetro {data[0]}',c)
            return cur.lastrowid

def eliminar_parametro(id):
    with conectar() as c:
        row=c.execute('SELECT codigo FROM core_parametros WHERE id=?',(id,)).fetchone()
        if row:
            c.execute('DELETE FROM core_parametros WHERE id=?',(id,))
            registrar('ELIMINAR','Parámetro',f'Eliminación del parámetro {row[0]}',c)
            return True
        return False

def usuarios():
    with conectar() as c: return c.execute('SELECT id,nombre,correo,rol FROM usuarios ORDER BY nombre').fetchall()

def asignaciones():
    with conectar() as c:
        return c.execute('''SELECT r.id,r.fecha_asignacion,r.estado,u.nombre,u.correo,u.rol,b.codigo,b.nombre_sistema
            FROM core_asignaciones r LEFT JOIN usuarios u ON u.id=r.usuario_id
            LEFT JOIN core_configuracion b ON b.id=r.configuracion_id ORDER BY r.id DESC''').fetchall()

def asignar(registro_id, usuario_id, estado):
    with conectar() as c:
        c.execute('INSERT INTO core_asignaciones(configuracion_id,usuario_id,estado) VALUES (?,?,?)',(registro_id,usuario_id,estado))
        registrar('ASIGNAR','Usuarios',f'Usuario {usuario_id} asignado a la configuración {registro_id}',c)

def registros_base():
    with conectar() as c: return c.execute('SELECT id,codigo,nombre_sistema AS descripcion FROM core_configuracion ORDER BY codigo').fetchall()

def auditoria():
    with conectar() as c: return c.execute('SELECT * FROM core_auditoria ORDER BY id DESC LIMIT 30').fetchall()

def registrar(accion,entidad,detalle,c=None):
    if c is not None: c.execute('INSERT INTO core_auditoria(accion,entidad,detalle) VALUES (?,?,?)',(accion,entidad,detalle))


# Operaciones específicas del módulo 01, persistidas en su tabla SQLite propia.
def campos_especificos():
    return repositorio.campos_modulo(NUMERO_MODULO)

def obtener_detalle(registro_id):
    return repositorio.obtener_campos(NUMERO_MODULO, registro_id)

def crear_especifico(codigo, descripcion, estatus_id, datos):
    return repositorio.crear_completo(NUMERO_MODULO, codigo, descripcion, estatus_id, datos)

def actualizar_especifico(registro_id, codigo, descripcion, estatus_id, datos):
    return repositorio.actualizar_completo(NUMERO_MODULO, registro_id, codigo, descripcion, estatus_id, datos)
# Servicio POO del módulo 01.
from models.servicio_base import ServicioModulo
class CoreConfiguracionCentralService(ServicioModulo):
    """Servicio orientado a objetos para configuración central."""
    def __init__(self):
        super().__init__(__import__(__name__, fromlist=["*"]), 1, NOMBRE_MODULO)
servicio = CoreConfiguracionCentralService()
