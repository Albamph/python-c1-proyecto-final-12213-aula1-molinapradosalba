"""
Autenticació (qui ets?) i autorització (què pots fer?) amb JWT.

Basat en el Tema 3c del C1:
- El token viatja a la capçalera "Authorization: Bearer <token>".
- Si el token falta o no és vàlid → 401 Unauthorized.
- Si el token és vàlid però el rol no té permís → 403 Forbidden.
- Fem servir un decorador amb paràmetres (Tema 3c del B2) per no repetir codi.
"""

import datetime
from functools import wraps

import jwt
from flask import current_app, g, request

from .utilidades import respuesta_error


def crear_token(usuario):
    """Genera un JWT per a l'usuari que ha fet login.

    Al payload hi posem el rol i, si n'hi ha, l'id de doctor o de pacient.
    Així el servei de cites sap qui és l'usuari sense haver de consultar
    la nostra base de dades. Mai hi posem la contrasenya: el payload es pot llegir.
    """
    ara = datetime.datetime.now(datetime.timezone.utc)
    minutos = current_app.config["JWT_MINUTOS_VALIDEZ"]
    payload = {
        "sub": str(usuario.id_usuario),  # PyJWT exigeix que "sub" sigui text
        "username": usuario.username,
        "rol": usuario.rol,
        "iat": ara,
        "exp": ara + datetime.timedelta(minutes=minutos),
    }
    if usuario.doctor is not None:
        payload["id_doctor"] = usuario.doctor.id_doctor
    if usuario.paciente is not None:
        payload["id_paciente"] = usuario.paciente.id_paciente

    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm=current_app.config["JWT_ALGORITMO"],
    )
    return token, minutos * 60


def leer_token():
    """Extreu i verifica el token de la capçalera.

    Retorna (payload, None) si tot va bé, o (None, resposta_error) si falla.
    """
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
    """Decorador: la ruta només s'executa si el token és vàlid i el rol hi és.

    Ús:
        @admin_bp.route("/centros", methods=["POST"])
        @requiere_rol("admin")
        def crear_centro(): ...
    """

    def decorador(funcion):
        @wraps(funcion)  # imprescindible a Flask (si no, totes es dirien "wrapper")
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
            # Guardem el payload a "g" perquè la ruta sàpiga qui fa la petició.
            g.usuario_token = payload
            return funcion(*args, **kwargs)

        return envoltorio

    return decorador
