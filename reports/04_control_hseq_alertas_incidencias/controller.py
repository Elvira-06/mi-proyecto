"""Controlador del Reporte 4: Control HSEQ, Alertas e Incidencias."""
from flask import Blueprint, jsonify
from . import model

reporte_04_bp = Blueprint("reporte_04_mvc", __name__, url_prefix="/arquitectura/reporte-04")

@reporte_04_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 4,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
