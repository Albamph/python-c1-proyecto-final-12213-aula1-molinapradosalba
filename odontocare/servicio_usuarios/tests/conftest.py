"""Configuració comuna dels tests del servei d'usuaris (pytest + flask.testing)."""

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


def cabecera(client, username="admin", password="Admin1234!"):
    """Fa login i retorna la capçalera Authorization preparada."""
    respuesta = client.post("/auth/login", json={"username": username, "password": password})
    assert respuesta.status_code == 200, respuesta.get_json()
    return {"Authorization": f"Bearer {respuesta.get_json()['token']}"}


@pytest.fixture
def admin(client):
    return cabecera(client)
