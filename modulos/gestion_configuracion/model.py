"""Modelo y servicio POO de Configuración."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SeccionGestion:
    nombre: str = 'Configuración'
    descripcion: str = 'Administración de parámetros y valores generales del sistema.'
    destino: str = 'core01.parametros'
    icono: str = '⚙'
    detalle: str = 'Mantén los parámetros, idioma, moneda y valores operativos del sistema.'

class ConfiguracionService:
    """Servicio de aplicación para la sección Configuración."""
    def obtener_seccion(self):
        return SeccionGestion()

servicio = ConfiguracionService()
