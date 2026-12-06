# AutoAssembly MES

Sistema de gestión industrial desarrollado con Python, Flask, SQLite y arquitectura MVC.

## Ejecutar en Windows

1. Descomprime el archivo ZIP.
2. Abre la carpeta `AUTOASSEMBLY_MES_PRIMERA_PARTE` en Visual Studio Code.
3. En la terminal ejecuta:

```powershell
python -m pip install -r requirements.txt
python app.py
```

4. Abre `http://127.0.0.1:5000/` en tu navegador.

## Contenido

- Panel principal rediseñado con tema rosa y turquesa con fondos claros y acentos teal, banner industrial y navegación lateral.
- Indicadores del panel calculados desde SQLite: registros, usuarios, módulos con datos, actividad reciente y registros por día.
- Los accesos rápidos, tarjetas KPI, navegación, auditoría y reportes enlazan a las pantallas disponibles.
- El gráfico de actividad muestra los registros creados durante los últimos siete días; no presenta métricas de producción que todavía no existen en la base de datos.
- Navegación lateral para los 20 módulos.
- 10 reportes PDF.
- Módulo 01 Core & Configuración Central con rutas y vistas especializadas.
- Formularios, listados, detalles y operaciones CRUD de los módulos.
- Base de datos SQLite local.
- Arquitectura Modelo, Vista y Controlador (MVC).

## Nota sobre indicadores

Los gráficos del panel principal son ilustrativos. Para mostrar indicadores reales de producción, se deben conectar las métricas con los registros operativos correspondientes.

## Actualización visual – Diseño B (rosa pastel y lavanda)

Esta versión incorpora el tema visual moderno y elegante: rosa, turquesa y blanco. El panel principal conserva sus indicadores y utiliza una imagen panorámica industrial, tarjetas KPI con datos de SQLite, gráfico de actividad, accesos rápidos, bitácora, estado de módulos e información de la plataforma.

El menú lateral puede contraerse desde el botón ☰ del encabezado. Los accesos del panel enlazan con las rutas existentes de Core, usuarios, parámetros, auditoría y reportes. Los módulos conservan sus rutas y operaciones implementadas en el proyecto.

Para ejecutar en Windows:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Abrir `http://127.0.0.1:5000/`.


## Módulos especializados (versión 2)

Los 20 módulos disponen de campos propios definidos en `modules/catalogo.py`. La inicialización crea una tabla `tbl_9_mN_detalle` por módulo, relacionada mediante clave foránea con `tbl_9_mN_base`, además de sus tablas base, configuración y asignaciones indicadas en la especificación. Los formularios validan campos obligatorios, tipos numéricos, correo y opciones permitidas; el buscador incluye los campos específicos.

Operaciones especiales incluidas:
- **Módulo 4 – Logística:** artículos con SKU, almacén, ubicación, stock, mínimo, costo y proveedor; Kardex con entradas y salidas, validación de stock disponible y actualización transaccional del saldo.
- **Módulo 8 – Mantenimiento:** equipos, ubicación, tipo y frecuencia de mantenimiento, fechas, horómetro y técnico; registro de órdenes preventivas/correctivas/predictivas.
- **Módulo 2:** órdenes de producción, línea, turno y cantidades; valida que lo producido no supere lo planificado.
- **Módulo 16:** comprobantes, base imponible, IGV y total; valida la consistencia del total.

Para aplicar el esquema actualizado conserva una copia de `database/autoassembly.db` antes de reemplazar archivos del proyecto. Al iniciar, `crear_tablas()` agrega las tablas nuevas sin borrar las existentes.

## Centro de reportes (10 informes especializados)

Desde **Reportes PDF** puedes abrir cada informe, consultar datos de SQLite, filtrar por texto, estado/resultado y rango de fechas, y generar el PDF del resultado filtrado para abrirlo o imprimirlo.

1. Consolidado Ejecutivo Diario: consolida registros de los 20 módulos.
2. Trazabilidad & Auditoría Operativa: eventos y resultados del módulo 06.
3. Balance Físico & Inventario Kardex: existencias y movimientos del módulo 04.
4. Control HSEQ, Alertas e Incidencias: inspecciones y riesgos del módulo 09.
5. Certificado de Cumplimiento & Calidad: conformidad y cierres del módulo 09.
6. Estado Financiero & Costeo Analítico: costos del módulo 10.
7. Monitoreo IoT & Rendimiento de Equipos: telemetría y dispositivos de los módulos 03 y 13.
8. Resumen de Despacho & Movimientos: inventario y referencias logísticas de los módulos 04 y 11.
9. Liquidación de Tasas, Comisiones & Servicios: comprobantes del módulo 16.
10. Resumen Consolidado de KPI & Analytics: indicadores del módulo 20.

Los PDF se construyen con los filtros seleccionados y se registra su huella SHA-256 en `tbl_9_m17_pdf_log`.


## Panel principal mejorado (v5)
- KPIs de producción (planificado, producido, pendiente, órdenes y avance) calculados desde el Módulo 02 en SQLite.
- Alertas operativas de stock mínimo, mantenimiento vencido, sensores desconectados/intermitentes y hallazgos HSEQ.
- Actividad reciente combinando auditoría, generación de PDF y altas recientes de los módulos.
- Gráfica de registros de los últimos siete días y estado de módulos existentes.
- Los indicadores no inventan cantidades: cuando no existen registros muestran cero o el estado sin alertas.


## Seguridad: sesiones Flask y SQLite parametrizado (V8)

- Inicio y cierre de sesión mediante `flask.session`; las rutas de la aplicación requieren una sesión activa.
- Sesión de 30 minutos por inactividad, cookie `HttpOnly`, `SameSite=Lax` y limpieza de sesión al autenticar/cerrar sesión.
- Contraseñas almacenadas con hash seguro de Werkzeug; nunca se guardan en texto plano.
- La base de datos se migra sin borrar los registros anteriores: se agregan `password_hash` y `activo` a `usuarios` si faltan.
- SQLite usa consultas parametrizadas con `?` para los valores, claves foráneas, espera ante bloqueos y modo WAL. Los nombres de tablas/columnas dinámicos se construyen únicamente desde el catálogo interno de módulos y se validan; no se concatenan valores enviados por el usuario.
- Esto es el equivalente funcional en Python/SQLite a consultas preparadas tipo PDO; PDO es una extensión de PHP y no se instala ni se usa en Flask.

### Primer acceso local

- Correo: `admin@autoassembly.local`
- Contraseña inicial: `AutoAssembly2026!`

Antes de usar el sistema fuera de pruebas, define variables de entorno en PowerShell:

```powershell
$env:AUTOASSEMBLY_ADMIN_PASSWORD = "UnaClaveLargaYUnica"
$env:AUTOASSEMBLY_SECRET_KEY = "genera-una-clave-secreta-larga-y-aleatoria"
# Solo si publicas el sistema detrás de HTTPS:
$env:AUTOASSEMBLY_COOKIE_SECURE = "1"
python app.py
```

El valor inicial solo se aplica a cuentas sin hash de contraseña. Si la cuenta ya tiene una contraseña configurada, cambiar la variable de entorno no la reemplaza.


## Navegación visual de los 20 módulos
La barra lateral ahora muestra una tarjeta con miniatura para cada módulo. Al pulsarla se despliegan accesos a Tabla base, Configuración, Relaciones y Gestión de registros. Las tres primeras vistas consultan las tablas físicas SQLite `tbl_9_mN_base`, `tbl_9_mN_config` y `rel_9_mN_entidad` del módulo correspondiente.


## Gestión y Control (MVC)

Las opciones Reportes PDF, Configuración, Usuarios y Auditoría cuentan con paquetes MVC independientes en `modules/gestion_*`, cada uno con `model.py`, `controller.py`, `routes.py` y servicio orientado a objetos. Sus pantallas se encuentran en `templates/gestion_control/`. Los enlaces abren las funcionalidades operativas existentes del sistema. Todas las rutas quedan protegidas por el control global de sesiones de Flask.


## Rediseño visual Rosa & Turquesa (2026)

La interfaz utiliza una identidad visual rosa y turquesa en el inicio de sesión, barra lateral, navegación de los 20 módulos, Gestión y Control, panel principal, tarjetas, tablas, formularios, reportes y estados. El rediseño se implementa como una hoja de estilos independiente (`static/css/tema_rosa_turquesa.css`) para separar presentación y lógica de negocio. No se han eliminado rutas ni operaciones CRUD.

La cuenta local de demostración se conserva: Edith (`admin@autoassembly.local`). Si la base de datos ya tenía una contraseña configurada, se mantiene; en una instalación inicial se utiliza `AutoAssembly2026!`.
