"""Base de servicios orientados a objetos para los módulos del sistema."""
class ServicioModulo:
    """Fachada POO que expone las operaciones del modelo."""
    def __init__(self, modelo, numero=None, nombre=None):
        self._modelo = modelo
        self.numero = numero if numero is not None else getattr(modelo, "NUMERO_MODULO", None)
        self.nombre = nombre if nombre is not None else getattr(modelo, "NOMBRE_MODULO", modelo.__name__)
    def __getattr__(self, nombre):
        atributo = getattr(self._modelo, nombre, None)
        if atributo is None:
            raise AttributeError(f"{type(self).__name__} no tiene la operación {nombre!r}")
        return atributo
