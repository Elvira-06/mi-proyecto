"""Controlador MVC de Reportes PDF."""
from flask import Blueprint, render_template, url_for
from .model import servicio

blueprint = Blueprint("gestion_reportes_pdf", __name__, url_prefix="/gestion-control/reportes-pdf")

@blueprint.get("/")
def inicio():
    seccion = servicio.obtener_seccion()
    return render_template("gestion_control/seccion.html", seccion=seccion, destino=url_for(seccion.destino), seccion_actual='reportes_pdf')
