"""Controlador MVC funcional del Módulo 11.
La vista propia presenta datos reales; crear, editar/actualizar y eliminar
usan el controlador CRUD común para mantener validaciones y auditoría uniformes.
"""
from flask import Blueprint, render_template, redirect, url_for, flash
from config import MODULOS
from . import model
model = model.servicio

modulo_11_bp = Blueprint("modulo_11_mvc", __name__, url_prefix="/arquitectura/modulo-11")

@modulo_11_bp.get("/")
def inicio():
    registros = model.listar()
    campos = model.campos_especificos()
    return render_template(
        "11_gestion_proveedores_compras/templates/index.html",
        numero=11, nombre=MODULOS[11], registros=registros,
        campos=campos,
    )

@modulo_11_bp.get("/nuevo")
def nuevo():
    return redirect(url_for("modulos.nuevo", numero=11))

@modulo_11_bp.get("/editar/<int:registro_id>")
def editar(registro_id):
    return redirect(url_for("modulos.editar", numero=11, registro_id=registro_id))

@modulo_11_bp.post("/eliminar/<int:registro_id>")
def eliminar(registro_id):
    eliminado = model.eliminar(registro_id)
    flash("Registro eliminado correctamente." if eliminado else "El registro no existe.", "success" if eliminado else "error")
    return redirect(url_for("modulo_11_mvc.inicio"))

@modulo_11_bp.get("/actualizar/<int:registro_id>")
def actualizar(registro_id):
    # La actualización se realiza en el formulario de edición (POST),
    # donde el CRUD común valida y persiste los campos generales y específicos.
    return redirect(url_for("modulos.editar", numero=11, registro_id=registro_id))
