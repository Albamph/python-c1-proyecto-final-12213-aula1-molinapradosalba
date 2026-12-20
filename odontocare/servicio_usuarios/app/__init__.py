"""
Servei d'Usuaris i Registre Administratiu d'OdontoCare.

Patró "application factory" (create_app): crea i configura l'aplicació Flask,
registra els blueprints (Tema 2f del C1) i prepara la base de dades.
"""

import logging

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .config import Config
from .extensiones import db
from .servicios import crear_admin_inicial
from .utilidades import respuesta_error


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Respostes JSON amb l'ordre de claus que escrivim i amb accents llegibles.
    app.json.sort_keys = False
    app.json.ensure_ascii = False

    db.init_app(app)

    # Importem aquí els blueprints per evitar importacions circulars.
    from .rutas.admin import admin_bp
    from .rutas.auth import auth_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)

    registrar_errores(app)

    @app.route("/salud", methods=["GET"])
    def salud():
        """Endpoint públic perquè Docker comprovi que el servei està viu."""
        return jsonify({"servicio": "usuarios", "estado": "ok"})

    # Creem les taules (si no existeixen) i l'administrador inicial.
    with app.app_context():
        db.create_all()
        crear_admin_inicial(app.config["ADMIN_USERNAME"], app.config["ADMIN_PASSWORD"])

    return app


def registrar_errores(app):
    """Qualsevol error (404, 405, 500...) també es respon en JSON (Tema 2d del C1)."""

    @app.errorhandler(HTTPException)
    def error_http(error):
        return respuesta_error(error.description, error.code)

    @app.errorhandler(Exception)
    def error_inesperado(error):
        # Desfem qualsevol canvi a mitges i deixem constància al log.
        db.session.rollback()
        logging.exception("Error inesperado en el servicio de usuarios")
        return respuesta_error("Error interno del servidor.", 500)
