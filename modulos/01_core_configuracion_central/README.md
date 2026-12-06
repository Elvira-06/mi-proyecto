# Módulo 01: Core & Configuración Central

Módulo especializado bajo arquitectura MVC.

- `model.py`: consultas y persistencia SQLite para configuración central, parámetros, usuarios, asignaciones y bitácora.
- `controller.py`: controlador Flask con rutas propias bajo `/modulo/1/core`.
- `routes.py`: exposición del blueprint.
- `templates/modulo01/`: vistas independientes para panel, formularios, detalle, parámetros, usuarios y auditoría.
- `static/css/modulo01.css`: identidad visual propia del módulo.

Funciones: CRUD de configuraciones y parámetros, búsqueda, detalle, confirmación de eliminación, asignación de usuarios, bitácora de operaciones e impresión de listados/fichas.
