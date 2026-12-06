import os
from importlib import import_module
from datetime import timedelta, datetime
from flask import Flask, render_template, redirect, url_for, request, session, flash
from config import SECRET_KEY, MODULOS, REPORTES
from database.conexion import crear_tablas
from models.session_model import gestor_sesion


def crear_aplicacion():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("AUTOASSEMBLY_SECRET_KEY", SECRET_KEY)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("AUTOASSEMBLY_COOKIE_SECURE", "0") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        SESSION_REFRESH_EACH_REQUEST=True,
    )

    crear_tablas()

    from controllers.auth_controller import auth_bp
    app.register_blueprint(auth_bp)

    @app.before_request
    def proteger_sesion():
        endpoint = request.endpoint or ""
        # Acceso directo para demostración: crear una sesión administrativa
        # automáticamente al abrir el enlace, sin pantalla de login.
        if not gestor_sesion.esta_activa():
            gestor_sesion.iniciar({
                "id": 0,
                "nombre": "Administradora",
                "correo": "acceso.directo@autoassembly.local",
                "rol": "Administradora",
            })
        if endpoint in ("auth.login", "auth.logout", "static"):
            if endpoint == "auth.login":
                return redirect(url_for("inicio"))
            return None
        if gestor_sesion.expirada(app.config["PERMANENT_SESSION_LIFETIME"].total_seconds()):
            gestor_sesion.cerrar()
            flash("Tu sesión expiró por inactividad. Ingresa nuevamente.", "error")
            return redirect(url_for("auth.login"))
        gestor_sesion.actualizar_actividad()
        return None

    from controllers.modulo_controller import modulo_bp
    from controllers.reporte_controller import reporte_bp
    app.register_blueprint(modulo_bp)
    app.register_blueprint(reporte_bp)
    # Secciones independientes MVC de Gestión y Control (cada una con modelo,
    # controlador, rutas y vista; la protección de sesión es global).
    for seccion in ("reportes_pdf", "configuracion", "usuarios", "auditoria"):
        blueprint = import_module(f"modules.gestion_{seccion}.routes").blueprint
        app.register_blueprint(blueprint)
    core01_blueprint = import_module("modules.01_core_configuracion_central.routes").blueprint
    app.register_blueprint(core01_blueprint)
    # Registrar las capas MVC de los 20 módulos (modelo, controlador, rutas y vista).
    for numero in range(2, 21):
        carpeta = {
            2: "02_operaciones_procesos_negocio", 3: "03_telemetria_monitoreo_tiempo_real",
            4: "04_logistica_kardex_inventarios", 5: "05_gestion_usuarios_control_accesos",
            6: "06_auditoria_trazabilidad_transaccional", 7: "07_planificacion_programacion_operativa",
            8: "08_mantenimiento_preventivo_correctivo", 9: "09_calidad_inocuidad_seguridad_hseq",
            10: "10_finanzas_operativas_costeo_analitico", 11: "11_gestion_proveedores_compras",
            12: "12_crm_venta_atencion_clientes", 13: "13_integracion_sensores_iot_dispositivos",
            14: "14_gestion_documental_expedientes_digitales", 15: "15_automatizacion_flujos_trabajo",
            16: "16_facturacion_electronica_impuestos", 17: "17_generacion_reportes_pdf_administrativos",
            18: "18_impresion_termica_esc_pos_vouchers", 19: "19_trazabilidad_qr_validacion_criptografica",
            20: "20_analytics_dashboards_exportacion"
        }[numero]
        blueprint = import_module(f"modules.{carpeta}.routes").blueprint
        app.register_blueprint(blueprint)

    @app.context_processor
    def contexto_global():
        return {"modulos": MODULOS, "reportes": REPORTES,
                "usuario_sesion": gestor_sesion.datos_usuario().get("nombre") or "Administración",
                "rol_sesion": gestor_sesion.datos_usuario().get("rol") or "Administradora"}

    @app.route("/")
    def inicio():
        from datetime import datetime
        from models.dashboard_model import obtener_resumen
        return render_template("dashboard.html", resumen=obtener_resumen(), now=datetime.now())

    @app.route("/modulos")
    def todos_modulos():
        return redirect(url_for("inicio"))

    @app.errorhandler(404)
    def no_encontrado(error):
        return render_template("404.html"), 404

    return app


app = crear_aplicacion()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("FLASK_DEBUG", "0") == "1")
