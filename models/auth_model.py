"""Acceso de autenticación. Las entradas se pasan como parámetros SQL (estilo PDO)."""
from database.conexion import conectar


def buscar_usuario_por_correo(correo):
    with conectar() as conn:
        return conn.execute(
            "SELECT id, nombre, correo, rol, password_hash, activo FROM usuarios WHERE correo = ? LIMIT 1",
            (correo,)
        ).fetchone()


def registrar_acceso(usuario_id, accion, detalle):
    with conectar() as conn:
        # La tabla de auditoría se crea durante la inicialización de la aplicación.
        conn.execute(
            "INSERT INTO core_auditoria (accion, entidad, detalle) VALUES (?, ?, ?)",
            (accion, "Autenticación", f"Usuario {usuario_id}: {detalle}")
        )
