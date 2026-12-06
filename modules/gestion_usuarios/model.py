"""Modelo y servicio POO de Usuarios."""
from dataclasses import dataclass

@dataclass(frozen=True)
class SeccionGestion:
    nombre: str = 'Usuarios'
    descripcion: str = 'Administración de usuarios, roles y control de accesos.'
    destino: str = 'core01.usuarios'
    icono: str = '♙'
    detalle: str = 'Consulta usuarios y administra las asignaciones de acceso disponibles.'

class UsuariosService:
    """Servicio de aplicación para la sección Usuarios."""
    def obtener_seccion(self):
        return SeccionGestion()

servicio = UsuariosService()
