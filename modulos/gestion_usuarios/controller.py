"""Controlador MVC de Usuarios."""
from flask import Blueprint, render_template, url_for
from .model import servicio

blueprint = Blueprint("gestion_usuarios", __name__, url_prefix="/gestion-control/usuarios")

@blueprint.get("/")
def inicio():
    seccion = servicio.obtener_seccion()
    return render_template("gestion_control/seccion.html", seccion=seccion, destino=url_for(seccion.destino), seccion_actual='usuarios')
