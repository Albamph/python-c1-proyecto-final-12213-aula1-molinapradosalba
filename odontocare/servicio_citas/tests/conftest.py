"""Configuració comuna dels tests del servei de cites (pytest + flask.testing)."""

import sys
from pathlib import Path

import pytest

# Afegim la carpeta del servei al path perquè "import app" funcioni.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
from app.config import ConfigTest  # noqa: E402
from app.extensiones import db  # noqa: E402


@pytest.fixture
def app():
    """Una aplicació nova amb base de dades en memòria per a cada test."""
    aplicacion = create_app(ConfigTest)
    yield aplicacion
    with aplicacion.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def token(app, rol, **extra):
    """Crea un token com el que generaria el servei d'usuaris en fer login."""
    import jwt
    payload = {"sub": "1", "rol": rol, **extra}
    valor = jwt.encode(payload, app.config["JWT_SECRET"], algorithm="HS256")
    return {"Authorization": f"Bearer {valor}"}
