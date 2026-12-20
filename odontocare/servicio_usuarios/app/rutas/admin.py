"""
admin_bp — Administració de centres, pacients, doctors i usuaris.

Altes (només rol admin). Accepten un objecte JSON (alta individual) o una
llista JSON (càrrega massiva):
- POST /admin/usuario    → usuari amb rol "admin" o "secretaria"
- POST /admin/doctores   → doctor + usuari amb rol "medico"
- POST /admin/pacientes  → pacient + usuari amb rol "paciente"
- POST /admin/centros    → centre mèdic

Consultes (llista paginada i cerca per ID):
- GET /admin/usuarios[/<id>], /admin/doctores[/<id>],
  /admin/pacientes[/<id>], /admin/centros[/<id>]

Manteniment (CRUD complet, només admin):
- PUT    /admin/<doctores|pacientes|centros>/<id>  → modifica camps
- DELETE /admin/<doctores|pacientes|centros>/<id>  → elimina el registre
"""

from flask import Blueprint, jsonify, request

from ..extensiones import db
from ..modelos import ROL_SERVICIO, Centro, Doctor, Paciente, Usuario
from ..seguridad import requiere_rol
from ..servicios import (
    ESQUEMA_CENTRO,
    ESQUEMA_DOCTOR,
    ESQUEMA_PACIENTE,
    alta_centros,
    alta_doctores,
    alta_pacientes,
    alta_usuarios,
)
from ..utilidades import (
    leer_paginacion,
    limpiar,
    obtener_json,
    respuesta_error,
    respuesta_paginada,
    validar_datos,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# Qui pot CONSULTAR cada tipus de dada.
# "servicio" = el servei de cites, que ens pregunta si un doctor, pacient o
# centre existeix abans de crear una cita (comunicació entre microserveis).
LECTURA_PUBLICA = ("admin", "secretaria", "medico", "paciente", ROL_SERVICIO)
LECTURA_PACIENTES = ("admin", "secretaria", ROL_SERVICIO)

# En modificar, no deixem canviar usuari ni contrasenya des d'aquí.
CAMPOS_EDITABLES = {
    Doctor: {k: ESQUEMA_DOCTOR[k] for k in ("nombre", "especialidad")},
    Paciente: {k: ESQUEMA_PACIENTE[k] for k in ("nombre", "telefono", "estado")},
    Centro: ESQUEMA_CENTRO,
}


# --- Funcions genèriques (evitem repetir el mateix codi per a cada entitat) ----

def _listar(modelo, orden, filtros=None):
    pagina, por_pagina = leer_paginacion()
    if pagina is None:
        return respuesta_error("'pagina' y 'por_pagina' deben ser números enteros.", 400)
    consulta = db.select(modelo).order_by(orden)
    for columna, valor in (filtros or {}).items():
        if valor:
            consulta = consulta.where(columna == valor)
    paginacion = db.paginate(consulta, page=pagina, per_page=por_pagina, error_out=False)
    return respuesta_paginada(paginacion)


def _obtener(modelo, identificador, nombre):
    registro = db.session.get(modelo, identificador)
    if registro is None:
        return respuesta_error(f"{nombre} con id {identificador} no encontrado.", 404)
    return jsonify(registro.to_dict())


def _actualizar(modelo, identificador, nombre):
    registro = db.session.get(modelo, identificador)
    if registro is None:
        return respuesta_error(f"{nombre} con id {identificador} no encontrado.", 404)

    datos = obtener_json()
    if datos is None:
        return respuesta_error("El cuerpo de la petición debe ser JSON.", 400)
    esquema = CAMPOS_EDITABLES[modelo]
    errores = validar_datos(datos, esquema, parcial=True)
    if errores:
        return respuesta_error("Datos no válidos.", 400, errores)
    cambios = limpiar(datos, esquema)
    if not cambios:
        return respuesta_error("No hay ningún campo para modificar.", 400)

    # El nom d'un centre és únic.
    if modelo is Centro and "nombre" in cambios:
        otro = Centro.query.filter_by(nombre=cambios["nombre"]).first()
        if otro and otro.id_centro != registro.id_centro:
            return respuesta_error("Registro duplicado.", 409, {"nombre": "Ya existe."})

    for campo, valor in cambios.items():
        setattr(registro, campo, valor)
    db.session.commit()
    return jsonify(registro.to_dict())


def _eliminar(modelo, identificador, nombre):
    registro = db.session.get(modelo, identificador)
    if registro is None:
        return respuesta_error(f"{nombre} con id {identificador} no encontrado.", 404)
    # Si té usuari associat (doctor o pacient), també l'esborrem: sense
    # la fitxa, aquell usuari ja no té sentit i no hauria de poder entrar.
    usuario = getattr(registro, "usuario", None)
    db.session.delete(registro)
    if usuario is not None:
        db.session.delete(usuario)
    db.session.commit()
    return jsonify({"mensaje": f"{nombre} {identificador} eliminado."})


# --- Usuaris (admin / secretaria) ------------------------------------------------

@admin_bp.route("/usuario", methods=["POST"])
@requiere_rol("admin")
def crear_usuario():
    return alta_usuarios(obtener_json())


@admin_bp.route("/usuarios", methods=["GET"])
@requiere_rol("admin")
def listar_usuarios():
    return _listar(Usuario, Usuario.id_usuario, {Usuario.rol: request.args.get("rol")})


@admin_bp.route("/usuarios/<int:id_usuario>", methods=["GET"])
@requiere_rol("admin")
def obtener_usuario(id_usuario):
    return _obtener(Usuario, id_usuario, "Usuario")


# --- Doctors ---------------------------------------------------------------------

@admin_bp.route("/doctores", methods=["POST"])
@requiere_rol("admin")
def crear_doctores():
    return alta_doctores(obtener_json())


@admin_bp.route("/doctores", methods=["GET"])
@requiere_rol(*LECTURA_PUBLICA)
def listar_doctores():
    return _listar(
        Doctor, Doctor.id_doctor, {Doctor.especialidad: request.args.get("especialidad")}
    )


@admin_bp.route("/doctores/<int:id_doctor>", methods=["GET"])
@requiere_rol(*LECTURA_PUBLICA)
def obtener_doctor(id_doctor):
    return _obtener(Doctor, id_doctor, "Doctor")


@admin_bp.route("/doctores/<int:id_doctor>", methods=["PUT"])
@requiere_rol("admin")
def actualizar_doctor(id_doctor):
    return _actualizar(Doctor, id_doctor, "Doctor")


@admin_bp.route("/doctores/<int:id_doctor>", methods=["DELETE"])
@requiere_rol("admin")
def eliminar_doctor(id_doctor):
    return _eliminar(Doctor, id_doctor, "Doctor")


# --- Pacients --------------------------------------------------------------------

@admin_bp.route("/pacientes", methods=["POST"])
@requiere_rol("admin")
def crear_pacientes():
    return alta_pacientes(obtener_json())


@admin_bp.route("/pacientes", methods=["GET"])
@requiere_rol(*LECTURA_PACIENTES)
def listar_pacientes():
    return _listar(
        Paciente, Paciente.id_paciente, {Paciente.estado: request.args.get("estado")}
    )


@admin_bp.route("/pacientes/<int:id_paciente>", methods=["GET"])
@requiere_rol(*LECTURA_PACIENTES)
def obtener_paciente(id_paciente):
    return _obtener(Paciente, id_paciente, "Paciente")


@admin_bp.route("/pacientes/<int:id_paciente>", methods=["PUT"])
@requiere_rol("admin")
def actualizar_paciente(id_paciente):
    return _actualizar(Paciente, id_paciente, "Paciente")


@admin_bp.route("/pacientes/<int:id_paciente>", methods=["DELETE"])
@requiere_rol("admin")
def eliminar_paciente(id_paciente):
    return _eliminar(Paciente, id_paciente, "Paciente")


# --- Centres mèdics ----------------------------------------------------------------

@admin_bp.route("/centros", methods=["POST"])
@requiere_rol("admin")
def crear_centros():
    return alta_centros(obtener_json())


@admin_bp.route("/centros", methods=["GET"])
@requiere_rol(*LECTURA_PUBLICA)
def listar_centros():
    return _listar(Centro, Centro.id_centro)


@admin_bp.route("/centros/<int:id_centro>", methods=["GET"])
@requiere_rol(*LECTURA_PUBLICA)
def obtener_centro(id_centro):
    return _obtener(Centro, id_centro, "Centro")


@admin_bp.route("/centros/<int:id_centro>", methods=["PUT"])
@requiere_rol("admin")
def actualizar_centro(id_centro):
    return _actualizar(Centro, id_centro, "Centro")


@admin_bp.route("/centros/<int:id_centro>", methods=["DELETE"])
@requiere_rol("admin")
def eliminar_centro(id_centro):
    return _eliminar(Centro, id_centro, "Centro")
