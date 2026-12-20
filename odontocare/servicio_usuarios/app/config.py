"""
Configuració del servei d'usuaris.

Tots els valors es llegeixen de variables d'entorn (Tema 3b del C1: mai posar
claus secretes directament al codi). Si una variable no existeix, es fa servir
un valor per defecte pensat NOMÉS per a proves en local.
"""

import os


class Config:
    # Clau per signar els tokens JWT. Ha de ser la MATEIXA al servei de cites,
    # perquè aquell servei pugui verificar els tokens que generem aquí.
    JWT_SECRET = os.environ.get(
        "JWT_SECRET", "clau-de-desenvolupament-NOMES-per-a-proves-locals-canvia-la"
    )
    JWT_ALGORITMO = "HS256"
    # Minuts que dura un token abans de caducar.
    JWT_MINUTOS_VALIDEZ = int(os.environ.get("JWT_MINUTOS_VALIDEZ", "60"))

    # Base de dades SQLite pròpia d'aquest servei (no es comparteix amb ningú).
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///usuarios.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Usuari administrador inicial. Es crea automàticament si no existeix,
    # perquè algú pugui fer el primer login i donar d'alta la resta de dades.
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin1234!")

    # Paginació per defecte de les llistes.
    POR_PAGINA_DEFECTO = 10
    POR_PAGINA_MAXIMO = 100

    # Flask: mantenir l'ordre de les claus i els accents tal qual al JSON.
    JSON_SORT_KEYS = False


class ConfigTest(Config):
    """Configuració per als tests: base de dades en memòria."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET = "clau-de-test-de-com-a-minim-32-caracters"
