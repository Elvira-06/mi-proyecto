"""Modelo y servicio POO de Reportes PDF."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SeccionGestion:
    nombre: str = 'Reportes PDF'
    descripcion: str = 'Generación, consulta y descarga de reportes administrativos en PDF.'
    destino: str = 'reportes.listado_reportes'
    icono: str = '▤'
    detalle: str = 'Explora los reportes disponibles, aplica filtros y genera documentos PDF.'

class ReportesPdfService:
    """Servicio de aplicación para la sección Reportes PDF."""
    def obtener_seccion(self):
        return SeccionGestion()

servicio = ReportesPdfService()
