"""Controlador del Reporte 10: Resumen Consolidado de KPI & Analytics."""
from flask import Blueprint, jsonify
from . import model

reporte_10_bp = Blueprint("reporte_10_mvc", __name__, url_prefix="/arquitectura/reporte-10")

@reporte_10_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 10,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
