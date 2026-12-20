"""
Autenticació i autorització al servei de cites.

Aquest servei NO fa login: els tokens els genera el servei d'usuaris.
Aquí només els verifiquem amb la mateixa clau secreta compartida (JWT_SECRET).
Com que el rol i l'id de doctor/pacient van dins del token, no cal preguntar
a l'altre servei "qui és aquest usuari" a cada petició.
"""

from functools import wraps

import jwt
from flask import current_app, g, request

from .utilidades import respuesta_error


def leer_token():
    """Extreu i verifica el token. Retorna (payload, None) o (None, error)."""
    cabecera = request.headers.get("Authorization", "")
    partes = cabecera.split()
    if len(partes) != 2 or partes[0].lower() != "bearer":
        return None, respuesta_error(
            "Falta el token. Envía la cabecera 'Authorization: Bearer <token>'.", 401
        )
    try:
        payload = jwt.decode(
            partes[1],
            current_app.config["JWT_SECRET"],
            algorithms=[current_app.config["JWT_ALGORITMO"]],
        )
    except jwt.ExpiredSignatureError:
        return None, respuesta_error("El token ha caducado. Vuelve a hacer login.", 401)
    except jwt.InvalidTokenError:
        return None, respuesta_error("Token inválido.", 401)
    return payload, None


def requiere_rol(*roles_permitidos):
    """Decorador: només deixa passar tokens vàlids amb un dels rols indicats."""

    def decorador(funcion):
        @wraps(funcion)
        def envoltorio(*args, **kwargs):
            payload, error = leer_token()
            if error:
                return error
            if payload.get("rol") not in roles_permitidos:
                return respuesta_error(
                    "No tienes permiso para esta operación.",
                    403,
                    {"rol": payload.get("rol"), "roles_permitidos": list(roles_permitidos)},
                )
            g.usuario_token = payload
            return funcion(*args, **kwargs)

        return envoltorio

    return decorador
