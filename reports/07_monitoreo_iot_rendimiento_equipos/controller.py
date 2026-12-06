"""Controlador del Reporte 7: Monitoreo IoT & Rendimiento de Equipos."""
from flask import Blueprint, jsonify
from . import model

reporte_07_bp = Blueprint("reporte_07_mvc", __name__, url_prefix="/arquitectura/reporte-07")

@reporte_07_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 7,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
