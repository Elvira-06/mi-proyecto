"""Controlador del Reporte 3: Balance Físico & Inventario Kardex."""
from flask import Blueprint, jsonify
from . import model

reporte_03_bp = Blueprint("reporte_03_mvc", __name__, url_prefix="/arquitectura/reporte-03")

@reporte_03_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 3,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
