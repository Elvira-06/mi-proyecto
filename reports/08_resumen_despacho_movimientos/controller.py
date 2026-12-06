"""Controlador del Reporte 8: Resumen de Despacho & Movimientos."""
from flask import Blueprint, jsonify
from . import model

reporte_08_bp = Blueprint("reporte_08_mvc", __name__, url_prefix="/arquitectura/reporte-08")

@reporte_08_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 8,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
