import sqlite3
from config import DATABASE_PATH, MODULOS, ESTADOS
from modules.catalogo import MODULOS_CAMPOS


def conectar():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Conexión con espera ante bloqueos y modo WAL para mejorar concurrencia.
    conn = sqlite3.connect(DATABASE_PATH, timeout=10, isolation_level="DEFERRED")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 10000")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def crear_tablas():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS estatus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                correo TEXT UNIQUE,
                rol TEXT,
                password_hash TEXT,
                activo INTEGER NOT NULL DEFAULT 1
            )
        """)
        # Migración compatible con bases de datos creadas por versiones anteriores.
        columnas_usuarios = {fila[1] for fila in conn.execute("PRAGMA table_info(usuarios)").fetchall()}
        if "password_hash" not in columnas_usuarios:
            conn.execute("ALTER TABLE usuarios ADD COLUMN password_hash TEXT")
        if "activo" not in columnas_usuarios:
            conn.execute("ALTER TABLE usuarios ADD COLUMN activo INTEGER NOT NULL DEFAULT 1")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tbl_9_m17_pdf_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reporte TEXT NOT NULL,
                hash_sha256 TEXT NOT NULL,
                fecha_generacion TEXT DEFAULT CURRENT_TIMESTAMP,
                archivo TEXT NOT NULL
            )
        """)
        for estado in ESTADOS:
            conn.execute("INSERT OR IGNORE INTO estatus(nombre) VALUES (?)", (estado,))

        # El PDF define para cada módulo una tabla base, una de configuración
        # y una tabla relacional con los campos indicados.
        for numero in MODULOS:
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS tbl_9_m{numero}_base (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    codigo TEXT NOT NULL UNIQUE,
                    descripcion TEXT NOT NULL,
                    estatus_id INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (estatus_id) REFERENCES estatus(id)
                )
            """)
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS tbl_9_m{numero}_config (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    parametro TEXT NOT NULL,
                    valor TEXT,
                    version TEXT
                )
            """)
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS rel_9_m{numero}_entidad (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    m{numero}_id INTEGER NOT NULL,
                    usuario_id INTEGER,
                    fecha_asignacion TEXT DEFAULT CURRENT_TIMESTAMP,
                    estado TEXT,
                    FOREIGN KEY (m{numero}_id)
                        REFERENCES tbl_9_m{numero}_base(id) ON DELETE CASCADE,
                    FOREIGN KEY (usuario_id)
                        REFERENCES usuarios(id)
                )
            """)

        # Tablas de detalle específicas: una por módulo, relacionadas con su tabla base.
        tipos_sql = {"text": "TEXT", "textarea": "TEXT", "email": "TEXT", "url": "TEXT", "select": "TEXT", "date": "TEXT", "number": "REAL", "decimal": "REAL"}
        for numero, campos in MODULOS_CAMPOS.items():
            columnas = []
            for campo in campos:
                nombre, etiqueta, tipo, requerido = campo[:4]
                columnas.append(f"{nombre} {tipos_sql.get(tipo, 'TEXT')}")
            definicion = ",\n                    ".join(columnas)
            conn.execute(f"""CREATE TABLE IF NOT EXISTS tbl_9_m{numero}_detalle (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                base_id INTEGER NOT NULL UNIQUE,
                {definicion},
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(base_id) REFERENCES tbl_9_m{numero}_base(id) ON DELETE CASCADE
            )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS tbl_9_m4_movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT, base_id INTEGER NOT NULL, tipo TEXT NOT NULL,
            cantidad REAL NOT NULL CHECK(cantidad > 0), stock_resultante REAL NOT NULL,
            referencia TEXT, observacion TEXT, fecha TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(base_id) REFERENCES tbl_9_m4_base(id) ON DELETE CASCADE
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS tbl_9_m8_ordenes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, base_id INTEGER NOT NULL, tipo TEXT NOT NULL,
            fecha TEXT NOT NULL, tecnico TEXT NOT NULL, descripcion TEXT NOT NULL,
            prioridad TEXT NOT NULL DEFAULT 'Media', estado TEXT NOT NULL DEFAULT 'Programada',
            fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(base_id) REFERENCES tbl_9_m8_base(id) ON DELETE CASCADE
        )""")

        # Estructura especializada del Módulo 01: configuración central.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS core_configuracion (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE,
                nombre_sistema TEXT NOT NULL,
                empresa TEXT NOT NULL,
                version_sistema TEXT NOT NULL DEFAULT '1.0.0',
                zona_horaria TEXT NOT NULL DEFAULT 'America/Lima',
                idioma TEXT NOT NULL DEFAULT 'Español',
                moneda TEXT NOT NULL DEFAULT 'PEN',
                entorno TEXT NOT NULL DEFAULT 'Producción',
                modo_mantenimiento INTEGER NOT NULL DEFAULT 0,
                descripcion TEXT,
                estado TEXT NOT NULL DEFAULT 'Activo',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS core_parametros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                categoria TEXT NOT NULL,
                valor TEXT NOT NULL,
                version TEXT NOT NULL DEFAULT '1.0',
                descripcion TEXT,
                estado TEXT NOT NULL DEFAULT 'Activo',
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS core_asignaciones (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                configuracion_id INTEGER NOT NULL,
                usuario_id INTEGER NOT NULL,
                estado TEXT NOT NULL DEFAULT 'Asignado',
                fecha_asignacion TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (configuracion_id) REFERENCES core_configuracion(id) ON DELETE CASCADE,
                FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS core_auditoria (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                accion TEXT NOT NULL,
                entidad TEXT NOT NULL,
                detalle TEXT,
                fecha TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        # Semillas de demostración para que el módulo abra con información visible.
        conn.execute("""INSERT OR IGNORE INTO core_configuracion
            (codigo,nombre_sistema,empresa,version_sistema,zona_horaria,idioma,moneda,entorno,descripcion)
            VALUES ('CORE-001','AutoAssembly MES','AutoAssembly Industrial S.A.C.','1.0.0','America/Lima','Español','PEN','Producción','Configuración general de la plataforma MES')""")
        parametros = [
            ('PAR-001','Tiempo de sesión','Seguridad','30 minutos','1.0','Duración máxima de sesión de usuario'),
            ('PAR-002','Intentos de acceso','Seguridad','5','1.0','Intentos permitidos antes del bloqueo'),
            ('PAR-003','Moneda predeterminada','Regional','PEN','1.0','Moneda base para operaciones y reportes'),
            ('PAR-004','Zona horaria','Regional','America/Lima','1.0','Zona horaria de la instalación'),
            ('PAR-005','Notificaciones del sistema','Notificaciones','Activadas','1.1','Habilita avisos internos del sistema'),
            ('PAR-006','Respaldo automático','Mantenimiento','Diario','1.0','Frecuencia programada de respaldo'),
        ]
        conn.executemany("""INSERT OR IGNORE INTO core_parametros
            (codigo,nombre,categoria,valor,version,descripcion) VALUES (?,?,?,?,?,?)""", parametros)

        # Usuario de demostración para poder probar asignaciones.
        conn.execute("""
            INSERT OR IGNORE INTO usuarios(nombre, correo, rol, activo)
            VALUES ('Edith', 'admin@autoassembly.local', 'Administradora', 1)
        """)
        # La contraseña inicial se almacena siempre como hash; puede cambiarse por variable de entorno.
        admin = conn.execute("SELECT id, password_hash FROM usuarios WHERE correo=?", ("admin@autoassembly.local",)).fetchone()
        if admin and not admin["password_hash"]:
            import os
            from werkzeug.security import generate_password_hash
            clave_inicial = os.environ.get("AUTOASSEMBLY_ADMIN_PASSWORD", "AutoAssembly2026!")
            conn.execute("UPDATE usuarios SET password_hash=?, activo=1 WHERE id=?",
                         (generate_password_hash(clave_inicial), admin["id"]))

        # Registros iniciales solo para los tres módulos de esta primera parte.
        ejemplos = {
            1: [
                ("CORE-001", "Configuración general del sistema AutoAssembly MES", 1),
                ("CORE-002", "Parámetros centrales de operación", 1),
            ],
            2: [
                ("OPS-001", "Control de orden de trabajo de ensamblaje", 1),
                ("OPS-002", "Seguimiento del proceso de producción", 2),
            ],
            3: [
                ("IOT-001", "Monitoreo de temperatura de línea de producción", 1),
                ("IOT-002", "Lectura de estado de equipo industrial", 2),
            ],
        }
        for modulo, registros in ejemplos.items():
            tabla = f"tbl_9_m{modulo}_base"
            for codigo, descripcion, estatus_id in registros:
                conn.execute(
                    f"INSERT OR IGNORE INTO {tabla}(codigo, descripcion, estatus_id) VALUES (?, ?, ?)",
                    (codigo, descripcion, estatus_id),
                )
        # Datos de demostración específicos: un registro inicial por módulo.
        from datetime import date
        for numero, campos in MODULOS_CAMPOS.items():
            codigo = f"M{numero:02d}-DEMO"
            descripcion = f"Registro de demostración para {MODULOS[numero]}"
            conn.execute(f"INSERT OR IGNORE INTO tbl_9_m{numero}_base(codigo,descripcion,estatus_id) VALUES(?,?,1)", (codigo, descripcion))
            base = conn.execute(f"SELECT id FROM tbl_9_m{numero}_base WHERE codigo=?", (codigo,)).fetchone()
            base_id = base[0]
            valores = {}
            for campo in campos:
                nombre, etiqueta, tipo, requerido = campo[:4]
                if tipo == "select": valores[nombre] = campo[4][0]
                elif tipo in ("number", "decimal"): valores[nombre] = 0
                elif tipo == "date": valores[nombre] = date.today().isoformat()
                elif tipo == "email": valores[nombre] = "admin@autoassembly.local"
                elif tipo == "url": valores[nombre] = "https://autoassembly.local"
                elif tipo == "textarea": valores[nombre] = f"Información inicial de {etiqueta.lower()}"
                else: valores[nombre] = f"Demo {etiqueta}"
            nombres = list(valores)
            conn.execute(f"INSERT OR IGNORE INTO tbl_9_m{numero}_detalle(base_id,{','.join(nombres)}) VALUES({','.join(['?']*(len(nombres)+1))})", [base_id]+[valores[n] for n in nombres])
        # Ajustes de muestra para inventario y mantenimiento con valores realistas.
        conn.execute("UPDATE tbl_9_m4_detalle SET stock=125, stock_minimo=20, costo_unitario=18.50 WHERE base_id=(SELECT id FROM tbl_9_m4_base WHERE codigo='M04-DEMO')")
        conn.execute("UPDATE tbl_9_m8_detalle SET horometro=1250 WHERE base_id=(SELECT id FROM tbl_9_m8_base WHERE codigo='M08-DEMO')")
        conn.execute("""INSERT INTO tbl_9_m4_movimientos(base_id,tipo,cantidad,stock_resultante,referencia,observacion)
            SELECT id,'Entrada',125,125,'SALDO-INICIAL','Carga inicial de inventario' FROM tbl_9_m4_base WHERE codigo='M04-DEMO'
            AND NOT EXISTS(SELECT 1 FROM tbl_9_m4_movimientos WHERE referencia='SALDO-INICIAL')""")
        conn.execute("""INSERT INTO tbl_9_m8_ordenes(base_id,tipo,fecha,tecnico,descripcion,prioridad)
            SELECT b.id,'Preventivo',date('now','+7 day'),'Técnico de mantenimiento','Inspección preventiva inicial','Media'
            FROM tbl_9_m8_base b WHERE b.codigo='M08-DEMO'
            AND NOT EXISTS(SELECT 1 FROM tbl_9_m8_ordenes o WHERE o.base_id=b.id)""")

