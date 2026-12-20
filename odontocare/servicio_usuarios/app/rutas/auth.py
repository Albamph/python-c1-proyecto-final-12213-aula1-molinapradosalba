"""
auth_bp — Autenticació i gestió d'usuaris.

Endpoints:
- POST /auth/login     → comprova usuari i contrasenya i retorna un JWT
- POST /auth/registro  → registre d'usuaris autoritzats (només admin)
- GET  /auth/perfil    → retorna qui és l'usuari del token (per comprovar-lo)
"""

from flask import Blueprint, g, jsonify

from ..modelos import Usuario
from ..seguridad import crear_token, requiere_rol
from ..servicios import alta_usuarios
from ..utilidades import obtener_json, respuesta_error, validar_datos

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

ESQUEMA_LOGIN = {
    "username": {"tipo": str, "max": 80},
    "password": {"tipo": str, "max": 128},
}


@auth_bp.route("/login", methods=["POST"])
def login():
    datos = obtener_json()
    if datos is None:
        return respuesta_error("El cuerpo de la petición debe ser JSON.", 400)

    errores = validar_datos(datos, ESQUEMA_LOGIN)
    if errores:
        return respuesta_error("Datos no válidos.", 400, errores)

    usuario = Usuario.query.filter_by(username=datos["username"].strip()).first()
    # Mateix missatge si falla l'usuari o la contrasenya: així un atacant
    # no pot saber quins noms d'usuari existeixen (bona pràctica de seguretat).
    if usuario is None or not usuario.check_password(datos["password"]):
        return respuesta_error("Usuario o contraseña incorrectos.", 401)

    token, segundos = crear_token(usuario)
    return jsonify(
        {
            "token": token,
            "tipo": "Bearer",
            "expira_en_segundos": segundos,
            "usuario": usuario.to_dict(),
        }
    )


@auth_bp.route("/registro", methods=["POST"])
@requiere_rol("admin")
def registro():
    """Registre d'usuaris autoritzats (admin o secretaria). Mateixa lògica que
    POST /admin/usuario, perquè l'enunciat ho demana a tots dos mòduls."""
    return alta_usuarios(obtener_json())


@auth_bp.route("/perfil", methods=["GET"])
@requiere_rol("admin", "medico", "secretaria", "paciente")
def perfil():
    # No consultem la BD: mostrem el que diu el token (ja verificat).
    datos_token = {
        clave: valor
        for clave, valor in g.usuario_token.items()
        if clave not in ("iat", "exp")
    }
    return jsonify(datos_token)
