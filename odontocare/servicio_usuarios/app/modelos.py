"""
Models de dades del servei d'usuaris (SQLAlchemy, Tema 3b del C1).

Aquest servei és el "propietari" de: Usuario, Paciente, Doctor i Centro.
El servei de cites NO pot llegir aquestes taules: ho ha de demanar per REST.
"""

from werkzeug.security import check_password_hash, generate_password_hash

from .extensiones import db

# Rols permesos al sistema (enunciat: admin, metge, secretari/a, pacient).
# "servicio" és un rol intern que només fa servir el servei de cites
# per identificar-se quan ens fa peticions (comunicació entre microserveis).
ROLES = ("admin", "medico", "secretaria", "paciente")
ROL_SERVICIO = "servicio"

ESTADOS_PACIENTE = ("ACTIVO", "INACTIVO")


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id_usuario = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    # Mai guardem la contrasenya tal qual: només el seu "hash" (empremta).
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False)

    # Relacions 1 a 1 (opcionals) amb el pacient o el doctor associat.
    paciente = db.relationship("Paciente", back_populates="usuario", uselist=False)
    doctor = db.relationship("Doctor", back_populates="usuario", uselist=False)

    def set_password(self, password):
        """Guarda el hash de la contrasenya (werkzeug fa servir scrypt + sal)."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Comprova si la contrasenya escrita coincideix amb el hash guardat."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        # La contrasenya (ni el hash) no surt mai a les respostes.
        return {
            "id_usuario": self.id_usuario,
            "username": self.username,
            "rol": self.rol,
        }


class Paciente(db.Model):
    __tablename__ = "pacientes"

    id_paciente = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(
        db.Integer, db.ForeignKey("usuarios.id_usuario"), unique=True, nullable=True
    )
    nombre = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    estado = db.Column(db.String(10), nullable=False, default="ACTIVO")

    usuario = db.relationship("Usuario", back_populates="paciente")

    def to_dict(self):
        return {
            "id_paciente": self.id_paciente,
            "id_usuario": self.id_usuario,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "estado": self.estado,
        }


class Doctor(db.Model):
    __tablename__ = "doctores"

    id_doctor = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(
        db.Integer, db.ForeignKey("usuarios.id_usuario"), unique=True, nullable=True
    )
    nombre = db.Column(db.String(120), nullable=False)
    especialidad = db.Column(db.String(120), nullable=False)

    usuario = db.relationship("Usuario", back_populates="doctor")

    def to_dict(self):
        return {
            "id_doctor": self.id_doctor,
            "id_usuario": self.id_usuario,
            "nombre": self.nombre,
            "especialidad": self.especialidad,
        }


class Centro(db.Model):
    __tablename__ = "centros"

    id_centro = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), unique=True, nullable=False)
    direccion = db.Column(db.String(200), nullable=False)

    def to_dict(self):
        return {
            "id_centro": self.id_centro,
            "nombre": self.nombre,
            "direccion": self.direccion,
        }
