"""Modelo y servicio POO de Auditoría."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SeccionGestion:
    nombre: str = 'Auditoría'
    descripcion: str = 'Consulta del historial de eventos y movimientos del sistema.'
    destino: str = 'core01.auditoria'
    icono: str = '◷'
    detalle: str = 'Revisa las acciones registradas para mantener la trazabilidad de las operaciones.'

class AuditoriaService:
    """Servicio de aplicación para la sección Auditoría."""
    def obtener_seccion(self):
        return SeccionGestion()

servicio = AuditoriaService()
