# Arquitectura MVC y operaciones CRUD – AutoAssembly MES

Los 20 módulos cuentan con separación de responsabilidades:

- **Modelo (`model.py`)**: consulta y persiste información en SQLite.
- **Vista (`templates/index.html` y `templates/modulos/`)**: presenta listados y formularios.
- **Controlador (`controller.py` / `controllers/modulo_controller.py`)**: recibe solicitudes, valida datos y coordina modelo y vista.
- **Rutas (`routes.py`)**: publica las URL del módulo.

## Operaciones

- **Crear**: `GET/POST /modulo/<n>/nuevo`.
- **Leer**: `GET /modulo/<n>` y `GET /modulo/<n>/detalle/<id>`.
- **Editar y actualizar**: `GET/POST /modulo/<n>/editar/<id>`. El formulario carga los datos existentes y al pulsar **Actualizar registro** guarda los cambios generales y los campos específicos en SQLite.
- **Eliminar**: `POST /modulo/<n>/eliminar/<id>`.

Cada módulo 02–20 también dispone de una vista MVC propia en `/arquitectura/modulo-NN/`, conectada al mismo CRUD central para conservar validaciones, integridad y auditoría. El módulo 01 conserva sus pantallas especializadas de configuración central y parámetros, con operaciones de edición/actualización y eliminación.
