"""Controlador del Reporte 2: Trazabilidad & Auditoría Operativa."""
from flask import Blueprint, jsonify
from . import model

reporte_02_bp = Blueprint("reporte_02_mvc", __name__, url_prefix="/arquitectura/reporte-02")

@reporte_02_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 2,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
