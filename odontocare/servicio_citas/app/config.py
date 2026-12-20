"""
Configuració del servei de cites (variables d'entorn, Tema 3b del C1).
"""

import os


class Config:
    # Ha de ser la MATEIXA clau que fa servir el servei d'usuaris: així podem
    # verificar aquí els tokens que genera aquell servei en fer login.
    JWT_SECRET = os.environ.get(
        "JWT_SECRET", "clau-de-desenvolupament-NOMES-per-a-proves-locals-canvia-la"
    )
    JWT_ALGORITMO = "HS256"

    # Base de dades SQLite PRÒPIA del servei de cites. No conté pacients,
    # doctors ni centres: només en guarda els identificadors.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///citas.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Adreça del servei d'usuaris. Dins de Docker Compose, el nom del servei
    # ("servicio-usuarios") funciona com a nom de màquina a la xarxa interna.
    USUARIOS_URL = os.environ.get("USUARIOS_URL", "http://localhost:5001")
    # Segons màxims d'espera quan cridem l'altre servei.
    USUARIOS_TIMEOUT = float(os.environ.get("USUARIOS_TIMEOUT", "5"))

    POR_PAGINA_DEFECTO = 10
    POR_PAGINA_MAXIMO = 100


class ConfigTest(Config):
    """Configuració per als tests: base de dades en memòria."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET = "clau-de-test-de-com-a-minim-32-caracters"
    USUARIOS_URL = "http://usuarios-test"
