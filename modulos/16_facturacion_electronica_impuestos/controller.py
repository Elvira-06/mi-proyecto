"""Controlador MVC funcional del Módulo 16.
La vista propia presenta datos reales; crear, editar/actualizar y eliminar
usan el controlador CRUD común para mantener validaciones y auditoría uniformes.
"""
from flask import Blueprint, render_template, redirect, url_for, flash, flash
from config import MODULOS
from . import model
model = model.servicio

modulo_16_bp = Blueprint("modulo_16_mvc", __name__, url_prefix="/arquitectura/modulo-16")

@modulo_16_bp.get("/")
def inicio():
    registros = model.listar()
    campos = model.campos_especificos()
    return render_template(
        "16_facturacion_electronica_impuestos/templates/index.html",
        numero=16, nombre=MODULOS[16], registros=registros,
        campos=campos,
    )

@modulo_16_bp.get("/nuevo")
def nuevo():
    return redirect(url_for("modulos.nuevo", numero=16))

@modulo_16_bp.get("/editar/<int:registro_id>")
def editar(registro_id):
    return redirect(url_for("modulos.editar", numero=16, registro_id=registro_id))

@modulo_16_bp.post("/eliminar/<int:registro_id>")
def eliminar(registro_id):
    eliminado = model.eliminar(registro_id)
    flash("Registro eliminado correctamente." if eliminado else "El registro no existe.", "success" if eliminado else "error")
    return redirect(url_for("modulo_16_mvc.inicio"))

@modulo_16_bp.get("/actualizar/<int:registro_id>")
def actualizar(registro_id):
    # La actualización se realiza en el formulario de edición (POST),
    # donde el CRUD común valida y persiste los campos generales y específicos.
    return redirect(url_for("modulos.editar", numero=16, registro_id=registro_id))
