"""
Model de dades del servei de cites (SQLAlchemy).

Fixa't que id_paciente, id_doctor, id_centro i id_usuario_registra NO són
claus foranes de veritat (ForeignKey): aquelles taules viuen a la base de dades
d'un altre microservei, i aquí no hi tenim accés. Per això, abans de guardar
una cita, comprovem per REST que existeixen (vegeu cliente_usuarios.py).
"""

import datetime

from .extensiones import db

ESTADO_PROGRAMADA = "Programada"
ESTADO_CANCELADA = "Cancelada"
ESTADOS_CITA = (ESTADO_PROGRAMADA, ESTADO_CANCELADA)

FORMATO_FECHA = "%Y-%m-%dT%H:%M"


class Cita(db.Model):
    __tablename__ = "citas"

    id_cita = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, nullable=False, index=True)
    motivo = db.Column(db.String(255), nullable=False)
    estado = db.Column(db.String(20), nullable=False, default=ESTADO_PROGRAMADA)

    # Identificadors que pertanyen al servei d'usuaris.
    id_paciente = db.Column(db.Integer, nullable=False, index=True)
    id_doctor = db.Column(db.Integer, nullable=False, index=True)
    id_centro = db.Column(db.Integer, nullable=False, index=True)
    id_usuario_registra = db.Column(db.Integer, nullable=False)

    # Traçabilitat: quan s'ha creat i quan s'ha modificat per última vegada.
    creada_en = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.datetime.now()
    )
    actualizada_en = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.datetime.now(),
        onupdate=lambda: datetime.datetime.now(),
    )

    def to_dict(self):
        return {
            "id_cita": self.id_cita,
            "fecha": self.fecha.strftime(FORMATO_FECHA),
            "motivo": self.motivo,
            "estado": self.estado,
            "id_paciente": self.id_paciente,
            "id_doctor": self.id_doctor,
            "id_centro": self.id_centro,
            "id_usuario_registra": self.id_usuario_registra,
            "creada_en": self.creada_en.strftime("%Y-%m-%dT%H:%M:%S"),
            "actualizada_en": self.actualizada_en.strftime("%Y-%m-%dT%H:%M:%S"),
        }
