"""Controlador del Reporte 9: Liquidación de Tasas, Comisiones & Servicios."""
from flask import Blueprint, jsonify
from . import model

reporte_09_bp = Blueprint("reporte_09_mvc", __name__, url_prefix="/arquitectura/reporte-09")

@reporte_09_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 9,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
