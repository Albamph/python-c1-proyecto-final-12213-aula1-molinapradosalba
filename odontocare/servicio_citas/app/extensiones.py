"""
Extensions de Flask compartides per tots els mòduls del servei.

Es creen aquí, sense app, i després s'inicialitzen dins de create_app().
Així evitem importacions circulars entre els models i els blueprints.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
