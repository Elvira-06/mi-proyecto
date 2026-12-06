"""Controlador MVC funcional del Módulo 08.
La vista propia presenta datos reales; crear, editar/actualizar y eliminar
usan el controlador CRUD común para mantener validaciones y auditoría uniformes.
"""
from flask import Blueprint, render_template, redirect, url_for, flash
from config import MODULOS
from . import model
model = model.servicio

modulo_08_bp = Blueprint("modulo_08_mvc", __name__, url_prefix="/arquitectura/modulo-08")

@modulo_08_bp.get("/")
def inicio():
    registros = model.listar()
    campos = model.campos_especificos()
    return render_template(
        "08_mantenimiento_preventivo_correctivo/templates/index.html",
        numero=8, nombre=MODULOS[8], registros=registros,
        campos=campos,
    )

@modulo_08_bp.get("/nuevo")
def nuevo():
    return redirect(url_for("modulos.nuevo", numero=8))

@modulo_08_bp.get("/editar/<int:registro_id>")
def editar(registro_id):
    return redirect(url_for("modulos.editar", numero=8, registro_id=registro_id))

@modulo_08_bp.post("/eliminar/<int:registro_id>")
def eliminar(registro_id):
    eliminado = model.eliminar(registro_id)
    flash("Registro eliminado correctamente." if eliminado else "El registro no existe.", "success" if eliminado else "error")
    return redirect(url_for("modulo_08_mvc.inicio"))

@modulo_08_bp.get("/actualizar/<int:registro_id>")
def actualizar(registro_id):
    # La actualización se realiza en el formulario de edición (POST),
    # donde el CRUD común valida y persiste los campos generales y específicos.
    return redirect(url_for("modulos.editar", numero=8, registro_id=registro_id))
