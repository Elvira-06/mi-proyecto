from database.conexion import conectar
from config import MODULOS
import re


def _validar(numero):
    if not isinstance(numero, int) or numero not in MODULOS:
        raise ValueError("Número de módulo inválido.")


def _identificador(nombre):
    """Valida nombres SQL dinámicos; nunca usar entradas del formulario como identificadores."""
    if not isinstance(nombre, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nombre):
        raise ValueError("Identificador SQL no permitido.")
    return '"' + nombre + '"'


def _tabla(numero, sufijo):
    _validar(numero)
    if sufijo not in {"base", "detalle", "config"}:
        raise ValueError("Tabla no permitida.")
    return _identificador(f"tbl_9_m{numero}_{sufijo}")


def listar(numero, busqueda=""):
    _validar(numero)
    tabla = _tabla(numero, "base")
    with conectar() as conn:
        return conn.execute(f"""
            SELECT b.id, b.codigo, b.descripcion, b.estatus_id,
                   b.created_at, e.nombre AS estado
            FROM {tabla} b
            LEFT JOIN estatus e ON e.id = b.estatus_id
            WHERE b.codigo LIKE ? OR b.descripcion LIKE ?
            ORDER BY b.id DESC
        """, (f"%{busqueda}%", f"%{busqueda}%")).fetchall()


def obtener(numero, registro_id):
    _validar(numero)
    with conectar() as conn:
        return conn.execute(
            f"SELECT * FROM {_tabla(numero, 'base')} WHERE id = ?",
            (registro_id,),
        ).fetchone()


def crear(numero, codigo, descripcion, estatus_id):
    _validar(numero)
    with conectar() as conn:
        cursor = conn.execute(
            f"""INSERT INTO {_tabla(numero, 'base')}
                (codigo, descripcion, estatus_id) VALUES (?, ?, ?)""",
            (codigo, descripcion, estatus_id),
        )
        return cursor.lastrowid


def actualizar(numero, registro_id, codigo, descripcion, estatus_id):
    _validar(numero)
    with conectar() as conn:
        cursor = conn.execute(
            f"""UPDATE {_tabla(numero, 'base')}
                SET codigo = ?, descripcion = ?, estatus_id = ?
                WHERE id = ?""",
            (codigo, descripcion, estatus_id, registro_id),
        )
        return cursor.rowcount


def eliminar(numero, registro_id):
    _validar(numero)
    with conectar() as conn:
        cursor = conn.execute(
            f"DELETE FROM {_tabla(numero, 'base')} WHERE id = ?",
            (registro_id,),
        )
        return cursor.rowcount


def estados():
    with conectar() as conn:
        return conn.execute("SELECT id, nombre FROM estatus ORDER BY id").fetchall()


def configuraciones(numero):
    _validar(numero)
    with conectar() as conn:
        return conn.execute(
            f"SELECT * FROM {_tabla(numero, 'config')} ORDER BY id DESC"
        ).fetchall()


def guardar_configuracion(numero, parametro, valor, version):
    _validar(numero)
    with conectar() as conn:
        conn.execute(
            f"""INSERT INTO {_tabla(numero, 'config')}(parametro, valor, version)
                VALUES (?, ?, ?)""",
            (parametro, valor, version),
        )


def usuarios():
    with conectar() as conn:
        return conn.execute("SELECT id, nombre, correo, rol FROM usuarios ORDER BY nombre").fetchall()


def asignar_usuario(numero, registro_id, usuario_id, estado):
    _validar(numero)
    with conectar() as conn:
        conn.execute(
            f"""INSERT INTO rel_9_m{numero}_entidad
                (m{numero}_id, usuario_id, estado) VALUES (?, ?, ?)""",
            (registro_id, usuario_id, estado),
        )


def asignaciones(numero, registro_id):
    _validar(numero)
    with conectar() as conn:
        return conn.execute(
            f"""SELECT r.id, r.fecha_asignacion, r.estado,
                       u.nombre AS usuario, u.correo
                FROM rel_9_m{numero}_entidad r
                LEFT JOIN usuarios u ON u.id = r.usuario_id
                WHERE r.m{numero}_id = ?
                ORDER BY r.id DESC""",
            (registro_id,),
        ).fetchall()


# Operaciones extendidas para los campos particulares de cada módulo.
def campos_modulo(numero):
    from modules.catalogo import campos_de
    return campos_de(numero)

def obtener_campos(numero, registro_id):
    _validar(numero)
    with conectar() as conn:
        fila = conn.execute(f"SELECT * FROM {_tabla(numero, 'detalle')} WHERE base_id=?", (registro_id,)).fetchone()
        return dict(fila) if fila else {}

def guardar_campos(numero, registro_id, valores):
    _validar(numero)
    campos = campos_modulo(numero)
    nombres_raw = [c[0] for c in campos]
    nombres_sql = [_identificador(n) for n in nombres_raw]
    limpios = {n: valores.get(n) for n in nombres_raw}
    with conectar() as conn:
        existe = conn.execute(f"SELECT id FROM {_tabla(numero, 'detalle')} WHERE base_id=?", (registro_id,)).fetchone()
        if existe:
            asignacion = ", ".join(f"{_identificador(n)}=?" for n in nombres_raw)
            conn.execute(f"UPDATE {_tabla(numero, 'detalle')} SET {asignacion}, updated_at=CURRENT_TIMESTAMP WHERE base_id=?", [limpios[n] for n in nombres_raw]+[registro_id])
        else:
            cols = ", ".join(["base_id"] + nombres_sql)
            marks = ", ".join(["?"] * (len(nombres_raw)+1))
            conn.execute(f"INSERT INTO {_tabla(numero, 'detalle')} ({cols}) VALUES ({marks})", [registro_id]+[limpios[n] for n in nombres_raw])

def crear_completo(numero, codigo, descripcion, estatus_id, valores):
    registro_id = crear(numero, codigo, descripcion, estatus_id)
    guardar_campos(numero, registro_id, valores)
    return registro_id

def actualizar_completo(numero, registro_id, codigo, descripcion, estatus_id, valores):
    cantidad = actualizar(numero, registro_id, codigo, descripcion, estatus_id)
    if cantidad:
        guardar_campos(numero, registro_id, valores)
    return cantidad

def listar_completo(numero, busqueda=""):
    _validar(numero)
    campos = campos_modulo(numero)
    tabla = _tabla(numero, "base")
    detalle = _tabla(numero, "detalle")
    filtros = ["b.codigo LIKE ?", "b.descripcion LIKE ?"]
    parametros = [f"%{busqueda}%", f"%{busqueda}%"]
    for campo in campos:
        filtros.append(f"CAST(d.{_identificador(campo[0])} AS TEXT) LIKE ?")
        parametros.append(f"%{busqueda}%")
    with conectar() as conn:
        filas = conn.execute(f"""SELECT b.id,b.codigo,b.descripcion,b.estatus_id,b.created_at,e.nombre AS estado,d.*
            FROM {tabla} b LEFT JOIN estatus e ON e.id=b.estatus_id
            LEFT JOIN {detalle} d ON d.base_id=b.id
            WHERE {' OR '.join(filtros)} ORDER BY b.id DESC""", parametros).fetchall()
        return [dict(fila) for fila in filas]
