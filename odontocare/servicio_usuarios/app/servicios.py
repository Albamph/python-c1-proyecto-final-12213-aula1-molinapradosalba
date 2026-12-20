"""
Lògica de negoci del servei d'usuaris, separada de les rutes.

Les rutes (blueprints) només llegeixen la petició i retornen la resposta.
Tota la feina de validar i crear registres es fa aquí. Així la mateixa lògica
serveix per a una càrrega individual (un objecte JSON) i per a una càrrega
massiva (una llista JSON), tal com demana l'enunciat per a admin_bp.
"""

from flask import jsonify

from .extensiones import db
from .modelos import ESTADOS_PACIENTE, Centro, Doctor, Paciente, Usuario
from .utilidades import limpiar, respuesta_error, validar_datos

# --- Esquemes de validació de cada tipus d'alta ---------------------------------

ESQUEMA_USUARIO = {
    "username": {"tipo": str, "min": 3, "max": 80},
    "password": {"tipo": str, "min": 8, "max": 128},
    # Per /admin/usuario només es poden crear admins i secretàries: els metges
    # i els pacients es creen amb /admin/doctores i /admin/pacientes.
    "rol": {"tipo": str, "opciones": ("admin", "secretaria")},
}

ESQUEMA_DOCTOR = {
    "nombre": {"tipo": str, "max": 120},
    "especialidad": {"tipo": str, "max": 120},
    "username": {"tipo": str, "min": 3, "max": 80},
    "password": {"tipo": str, "min": 8, "max": 128},
}

ESQUEMA_PACIENTE = {
    "nombre": {"tipo": str, "max": 120},
    "telefono": {"tipo": str, "min": 9, "max": 20, "solo_digitos": True},
    "estado": {"tipo": str, "opciones": ESTADOS_PACIENTE, "opcional": True},
    "username": {"tipo": str, "min": 3, "max": 80},
    "password": {"tipo": str, "min": 8, "max": 128},
}

ESQUEMA_CENTRO = {
    "nombre": {"tipo": str, "max": 120},
    "direccion": {"tipo": str, "max": 200},
}


# --- Funcions que creen UN registre (ja validat) -------------------------------

def _nuevo_usuario(username, password, rol):
    usuario = Usuario(username=username, rol=rol)
    usuario.set_password(password)
    db.session.add(usuario)
    return usuario


def crear_usuario(datos):
    return _nuevo_usuario(datos["username"], datos["password"], datos["rol"])


def crear_doctor(datos):
    # Un doctor sempre porta associat un usuari amb rol "medico".
    usuario = _nuevo_usuario(datos["username"], datos["password"], "medico")
    doctor = Doctor(
        nombre=datos["nombre"], especialidad=datos["especialidad"], usuario=usuario
    )
    db.session.add(doctor)
    return doctor


def crear_paciente(datos):
    # Un pacient sempre porta associat un usuari amb rol "paciente".
    usuario = _nuevo_usuario(datos["username"], datos["password"], "paciente")
    paciente = Paciente(
        nombre=datos["nombre"],
        telefono=datos["telefono"],
        estado=datos.get("estado", "ACTIVO"),
        usuario=usuario,
    )
    db.session.add(paciente)
    return paciente


def crear_centro(datos):
    centro = Centro(nombre=datos["nombre"], direccion=datos["direccion"])
    db.session.add(centro)
    return centro


# --- Comprovació de duplicats ---------------------------------------------------

def _username_ocupado(username, vistos):
    return username in vistos or Usuario.query.filter_by(username=username).first()


def _centro_ocupado(nombre, vistos):
    return nombre in vistos or Centro.query.filter_by(nombre=nombre).first()


# --- Alta individual o massiva --------------------------------------------------

def alta_registros(cuerpo, esquema, funcion_crear, clave_unica, comprobar_ocupado):
    """Dona d'alta un registre (dict) o molts (list) amb "tot o res".

    1. Valida TOTS els registres abans de guardar-ne cap.
    2. Si n'hi ha algun d'incorrecte, no es guarda res i es retornen els errors
       indicant la posició de cada registre (així és fàcil corregir el fitxer).
    3. Si tot és correcte, es guarden tots en una única transacció.
    """
    if cuerpo is None:
        return respuesta_error("El cuerpo de la petición debe ser JSON.", 400)

    es_lista = isinstance(cuerpo, list)
    registros = cuerpo if es_lista else [cuerpo]
    if not registros:
        return respuesta_error("La lista está vacía.", 400)

    errores = {}
    conflictos = {}
    vistos = set()  # per detectar duplicats dins de la mateixa càrrega
    for posicion, registro in enumerate(registros):
        problemas = validar_datos(registro, esquema)
        if problemas:
            errores[posicion] = problemas
            continue
        valor_unico = registro[clave_unica].strip()
        if comprobar_ocupado(valor_unico, vistos):
            conflictos[posicion] = {clave_unica: f"'{valor_unico}' ya existe."}
        vistos.add(valor_unico)

    if errores:
        detalles = errores if es_lista else errores[0]
        return respuesta_error("Datos no válidos.", 400, detalles)
    if conflictos:
        detalles = conflictos if es_lista else conflictos[0]
        return respuesta_error("Registro duplicado.", 409, detalles)

    creados = [funcion_crear(limpiar(registro, esquema)) for registro in registros]
    db.session.commit()

    if es_lista:
        return jsonify(
            {"creados": len(creados), "elementos": [c.to_dict() for c in creados]}
        ), 201
    return jsonify(creados[0].to_dict()), 201


def alta_usuarios(cuerpo):
    return alta_registros(cuerpo, ESQUEMA_USUARIO, crear_usuario, "username", _username_ocupado)


def alta_doctores(cuerpo):
    return alta_registros(cuerpo, ESQUEMA_DOCTOR, crear_doctor, "username", _username_ocupado)


def alta_pacientes(cuerpo):
    return alta_registros(cuerpo, ESQUEMA_PACIENTE, crear_paciente, "username", _username_ocupado)


def alta_centros(cuerpo):
    return alta_registros(cuerpo, ESQUEMA_CENTRO, crear_centro, "nombre", _centro_ocupado)


def crear_admin_inicial(username, password):
    """Crea l'administrador inicial si encara no existeix (arrencada del servei)."""
    if not Usuario.query.filter_by(username=username).first():
        _nuevo_usuario(username, password, "admin")
        db.session.commit()
