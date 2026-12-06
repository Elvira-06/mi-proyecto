"""Controlador del Reporte 5: Certificado de Cumplimiento & Calidad."""
from flask import Blueprint, jsonify
from . import model

reporte_05_bp = Blueprint("reporte_05_mvc", __name__, url_prefix="/arquitectura/reporte-05")

@reporte_05_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 5,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
