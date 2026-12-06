"""Controlador del Reporte 1: Consolidado Ejecutivo Diario."""
from flask import Blueprint, jsonify
from . import model

reporte_01_bp = Blueprint("reporte_01_mvc", __name__, url_prefix="/arquitectura/reporte-01")

@reporte_01_bp.get("/estado")
def estado():
    datos = model.obtener_datos()
    return jsonify({
        "reporte": 1,
        "nombre": model.NOMBRE_REPORTE,
        "capa": "controlador",
        "filas_disponibles": len(datos) if datos is not None else 0
    })
