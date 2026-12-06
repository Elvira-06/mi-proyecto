"""Controlador del Reporte 6: Estado Financiero & Costeo Analítico."""
from flask import Blueprint, jsonify
from . import model

reporte_06_bp = Blueprint("reporte_06_mvc", __name__, url_prefix="/arquitectura/reporte-06")

@reporte_06_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 6,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
