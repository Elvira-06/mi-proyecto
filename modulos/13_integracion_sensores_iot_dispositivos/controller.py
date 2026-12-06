"""Controlador MVC funcional del Módulo 13.
La vista propia presenta datos reales; crear, editar/actualizar y eliminar
usan el controlador CRUD común para mantener validaciones y auditoría uniformes.
"""
from flask import Blueprint, render_template, redirect, url_for, flash
from config import MODULOS
from . import model
model = model.servicio

modulo_13_bp = Blueprint("modulo_13_mvc", __name__, url_prefix="/arquitectura/modulo-13")

@modulo_13_bp.get("/")
def inicio():
    registros = model.listar()
    campos = model.campos_especificos()
    return render_template(
        "13_integracion_sensores_iot_dispositivos/templates/index.html",
        numero=13, nombre=MODULOS[13], registros=registros,
        campos=campos,
    )

@modulo_13_bp.get("/nuevo")
def nuevo():
    return redirect(url_for("modulos.nuevo", numero=13))

@modulo_13_bp.get("/editar/<int:registro_id>")
def editar(registro_id):
    return redirect(url_for("modulos.editar", numero=13, registro_id=registro_id))

@modulo_13_bp.post("/eliminar/<int:registro_id>")
def eliminar(registro_id):
    eliminado = model.eliminar(registro_id)
    flash("Registro eliminado correctamente." if eliminado else "El registro no existe.", "success" if eliminado else "error")
    return redirect(url_for("modulo_13_mvc.inicio"))

@modulo_13_bp.get("/actualizar/<int:registro_id>")
def actualizar(registro_id):
    # La actualización se realiza en el formulario de edición (POST),
    # donde el CRUD común valida y persiste los campos generales y específicos.
    return redirect(url_for("modulos.editar", numero=13, registro_id=registro_id))
