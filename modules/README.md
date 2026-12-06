# Módulos AutoAssembly MES

Cada módulo dispone de su carpeta MVC (`model.py`, `controller.py`, `routes.py`) y de una definición funcional de campos en `catalogo.py`.

La pantalla CRUD de cada módulo está disponible en `/modulo/<número>`. Los datos generales se almacenan en `tbl_9_mN_base`, los parámetros en `tbl_9_mN_config`, las asignaciones en `rel_9_mN_entidad` y los atributos propios en `tbl_9_mN_detalle`, enlazado por clave foránea `base_id`.

Módulos con operaciones transaccionales adicionales:
- M04: Kardex de entradas/salidas, actualización de existencias y validación de stock.
- M08: órdenes de mantenimiento y ciclo de estado de cada orden.

Los campos, tipos, obligatoriedad y opciones se mantienen en `modules/catalogo.py` para que los formularios, búsquedas y validaciones usen una sola definición consistente.
