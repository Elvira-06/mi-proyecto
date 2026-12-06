from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from models import auth_model
from models.session_model import gestor_sesion


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    return redirect(url_for("inicio"))
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        clave = request.form.get("password", "")
        usuario = auth_model.buscar_usuario_por_correo(correo)
        if usuario and usuario["activo"] and usuario["password_hash"] and check_password_hash(usuario["password_hash"], clave):
            gestor_sesion.iniciar(usuario)
            auth_model.registrar_acceso(usuario["id"], "INICIO DE SESIÓN", "Acceso correcto")
            return redirect(url_for("inicio"))
        flash("Correo o contraseña incorrectos, o usuario inactivo.", "error")
    return render_template("auth/login.html")


@auth_bp.post("/logout")
def logout():
    usuario_id = gestor_sesion.usuario_id()
    if usuario_id:
        auth_model.registrar_acceso(usuario_id, "CIERRE DE SESIÓN", "Sesión cerrada")
    gestor_sesion.cerrar()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("auth.login"))
