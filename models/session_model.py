"""Gestión orientada a objetos de la sesión de usuario de Flask."""
from datetime import datetime
from flask import session
class GestorSesion:
    """Administra inicio, consulta, actividad y cierre de sesión."""
    def iniciar(self, usuario):
        session.clear(); session.permanent=True
        session["user_id"]=usuario["id"]
        session["user_name"]=usuario["nombre"]
        session["user_email"]=usuario["correo"]
        session["user_role"]=usuario["rol"] or "Usuario"
        session["last_activity"]=datetime.utcnow().timestamp()
    def esta_activa(self): return bool(session.get("user_id"))
    def usuario_id(self): return session.get("user_id")
    def datos_usuario(self):
        return {"id":session.get("user_id"),"nombre":session.get("user_name"),"correo":session.get("user_email"),"rol":session.get("user_role")}
    def actualizar_actividad(self): session["last_activity"]=datetime.utcnow().timestamp()
    def expirada(self, tiempo_maximo):
        ahora=datetime.utcnow().timestamp(); ultima=session.get("last_activity",ahora)
        return ahora-ultima>tiempo_maximo
    def cerrar(self): session.clear()
gestor_sesion=GestorSesion()
