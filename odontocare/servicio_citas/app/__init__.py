"""
Servei de Gestió de Cites d'OdontoCare.

Té la seva pròpia base de dades (només cites) i es comunica amb el servei
d'usuaris exclusivament per REST.
"""

import logging

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .cliente_usuarios import ServicioUsuariosNoDisponible
from .config import Config
from .extensiones import db
from .utilidades import respuesta_error


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.json.sort_keys = False
    app.json.ensure_ascii = False

    db.init_app(app)

    from .rutas.citas import citas_bp

    app.register_blueprint(citas_bp)
    registrar_errores(app)

    @app.route("/salud", methods=["GET"])
    def salud():
        return jsonify({"servicio": "citas", "estado": "ok"})

    with app.app_context():
        db.create_all()

    return app


def registrar_errores(app):
    @app.errorhandler(ServicioUsuariosNoDisponible)
    def usuarios_caido(error):
        # Si l'altre microservei no respon, ho diem clarament (503) en lloc de petar.
        logging.warning("Servicio de usuarios no disponible: %s", error)
        return respuesta_error(
            "El servicio de usuarios no está disponible. Inténtalo más tarde.", 503
        )

    @app.errorhandler(HTTPException)
    def error_http(error):
        return respuesta_error(error.description, error.code)

    @app.errorhandler(Exception)
    def error_inesperado(error):
        db.session.rollback()
        logging.exception("Error inesperado en el servicio de citas")
        return respuesta_error("Error interno del servidor.", 500)
