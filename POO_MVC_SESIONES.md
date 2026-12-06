# AUTOASSEMBLY MES – MVC, POO y sesiones

## Arquitectura de tres capas
- **Modelo:** `models/` y `modules/*/model.py`; acceso a datos y servicios.
- **Vista:** plantillas HTML en `templates/` y `modules/*/templates/`.
- **Controlador:** `controllers/` y `modules/*/controller.py`; coordina solicitudes, modelo y vista.

## Programación Orientada a Objetos
Cada uno de los 20 módulos expone una clase de servicio `*Service`, con constructor `__init__`, metadatos `numero` y `nombre`, y operaciones delegadas al modelo existente. Los controladores consumen la instancia `servicio` sin cambiar las operaciones de negocio originales.

## Sesiones
`models/session_model.py` define `GestorSesion`: `iniciar`, `esta_activa`, `datos_usuario`, `actualizar_actividad`, `expirada` y `cerrar`. Se mantiene la expiración por inactividad de 30 minutos y las opciones de cookie configuradas en Flask.

## Ejecución
```powershell
python -m pip install -r requirements.txt
python app.py
```
Luego abrir `http://127.0.0.1:5000/` e iniciar sesión con una cuenta registrada.
