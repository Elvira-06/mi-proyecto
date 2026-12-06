"""Controlador MVC funcional del Módulo 09.
La vista propia presenta datos reales; crear, editar/actualizar y eliminar
usan el controlador CRUD común para mantener validaciones y auditoría uniformes.
"""
from flask import Blueprint, render_template, redirect, url_for, flash
from config import MODULOS
from . import model
model = model.servicio

modulo_09_bp = Blueprint("modulo_09_mvc", __name__, url_prefix="/arquitectura/modulo-09")

@modulo_09_bp.get("/")
def inicio():
    registros = model.listar()
    campos = model.campos_especificos()
    return render_template(
        "09_calidad_inocuidad_seguridad_hseq/templates/index.html",
        numero=9, nombre=MODULOS[9], registros=registros,
        campos=campos,
    )

@modulo_09_bp.get("/nuevo")
def nuevo():
    return redirect(url_for("modulos.nuevo", numero=9))

@modulo_09_bp.get("/editar/<int:registro_id>")
def editar(registro_id):
    return redirect(url_for("modulos.editar", numero=9, registro_id=registro_id))

@modulo_09_bp.post("/eliminar/<int:registro_id>")
def eliminar(registro_id):
    eliminado = model.eliminar(registro_id)
    flash("Registro eliminado correctamente." if eliminado else "El registro no existe.", "success" if eliminado else "error")
    return redirect(url_for("modulo_09_mvc.inicio"))

@modulo_09_bp.get("/actualizar/<int:registro_id>")
def actualizar(registro_id):
    # La actualización se realiza en el formulario de edición (POST),
    # donde el CRUD común valida y persiste los campos generales y específicos.
    return redirect(url_for("modulos.editar", numero=9, registro_id=registro_id))
