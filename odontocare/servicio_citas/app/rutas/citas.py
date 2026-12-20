"""
citas_bp — Gestió operativa de cites (el nucli d'OdontoCare).

Endpoints:
- POST   /citas        → agendar una cita (rols: admin i paciente)
- GET    /citas        → llistar cites amb filtres segons el rol
- GET    /citas/<id>   → consultar una cita
- PUT    /citas/<id>   → cancel·lar una cita (rols: secretaria i admin)
- PATCH  /citas/<id>   → reprogramar data o motiu (rols: secretaria i admin)
- DELETE /citas/<id>   → eliminar una cita (rol: admin)
"""

import datetime

from flask import Blueprint, g, jsonify, request

from ..cliente_usuarios import obtener_recurso
from ..extensiones import db
from ..modelos import (
    ESTADO_CANCELADA,
    ESTADO_PROGRAMADA,
    ESTADOS_CITA,
    FORMATO_FECHA,
    Cita,
)
from ..seguridad import requiere_rol
from ..utilidades import leer_paginacion, obtener_json, respuesta_error, validar_datos

citas_bp = Blueprint("citas", __name__, url_prefix="/citas")

ESQUEMA_CITA = {
    "fecha": {"tipo": str},  # format "AAAA-MM-DDTHH:MM" (també s'accepta un espai)
    "motivo": {"tipo": str, "min": 3, "max": 255},
    "id_doctor": {"tipo": int},
    "id_centro": {"tipo": int},
    # Si qui demana la cita és un pacient, ja el sabem pel token.
    "id_paciente": {"tipo": int, "opcional": True},
}

ESQUEMA_REPROGRAMAR = {
    "fecha": {"tipo": str, "opcional": True},
    "motivo": {"tipo": str, "min": 3, "max": 255, "opcional": True},
}

# Filtres (query params) que pot fer servir cada rol a GET /citas.
FILTROS_POR_ROL = {
    "admin": {"id_doctor", "id_centro", "fecha", "estado", "id_paciente"},
    "secretaria": {"fecha"},
    "medico": {"fecha", "estado"},  # sempre limitat a les seves cites
    "paciente": {"fecha", "estado"},  # sempre limitat a les seves cites
}
PARAMETROS_PAGINACION = {"pagina", "por_pagina"}


# --- Funcions d'ajuda -----------------------------------------------------------

def _parsear_fecha(texto):
    """Converteix "2027-01-15T10:30" o "2027-01-15 10:30" en un datetime."""
    try:
        return datetime.datetime.strptime(texto.strip().replace(" ", "T"), FORMATO_FECHA)
    except ValueError:
        return None


def _parsear_dia(texto):
    try:
        return datetime.datetime.strptime(texto.strip(), "%Y-%m-%d")
    except ValueError:
        return None


def _doctor_ocupado(id_doctor, fecha, excluir_id=None):
    """Regla de negoci: un doctor no pot tenir dues cites actives a la mateixa hora."""
    consulta = Cita.query.filter(
        Cita.id_doctor == id_doctor,
        Cita.fecha == fecha,
        Cita.estado != ESTADO_CANCELADA,
    )
    if excluir_id is not None:
        consulta = consulta.filter(Cita.id_cita != excluir_id)
    return consulta.first()


def _paciente_ocupado(id_paciente, fecha, excluir_id=None):
    """Un pacient tampoc pot estar a dos llocs alhora."""
    consulta = Cita.query.filter(
        Cita.id_paciente == id_paciente,
        Cita.fecha == fecha,
        Cita.estado != ESTADO_CANCELADA,
    )
    if excluir_id is not None:
        consulta = consulta.filter(Cita.id_cita != excluir_id)
    return consulta.first()


def _puede_ver(cita, token):
    """Els metges i els pacients només poden veure les SEVES cites."""
    rol = token.get("rol")
    if rol == "medico":
        return cita.id_doctor == token.get("id_doctor")
    if rol == "paciente":
        return cita.id_paciente == token.get("id_paciente")
    return True  # admin i secretaria


def _id_usuario_token():
    return int(g.usuario_token["sub"])


# --- Agendar cita ---------------------------------------------------------------

@citas_bp.route("", methods=["POST"])
@requiere_rol("admin", "paciente")
def crear_cita():
    datos = obtener_json()
    if datos is None:
        return respuesta_error("El cuerpo de la petición debe ser JSON.", 400)

    # 1. Validació del format de les dades.
    errores = validar_datos(datos, ESQUEMA_CITA)
    fecha = None
    if "fecha" not in errores:
        fecha = _parsear_fecha(datos["fecha"])
        if fecha is None:
            errores["fecha"] = "Formato no válido. Usa AAAA-MM-DDTHH:MM (ej. 2027-01-15T10:30)."
        elif fecha <= datetime.datetime.now():
            errores["fecha"] = "La cita debe ser en el futuro."

    # 2. Qui és el pacient? L'admin l'indica; un pacient només pot demanar per a ell.
    token = g.usuario_token
    if token["rol"] == "paciente":
        id_paciente_token = token.get("id_paciente")
        if id_paciente_token is None:
            return respuesta_error("Tu usuario no tiene ficha de paciente.", 403)
        if datos.get("id_paciente") not in (None, id_paciente_token):
            return respuesta_error("Un paciente solo puede pedir citas para sí mismo.", 403)
        id_paciente = id_paciente_token
    else:
        id_paciente = datos.get("id_paciente")
        if id_paciente is None and "id_paciente" not in errores:
            errores["id_paciente"] = "Campo obligatorio."

    if errores:
        return respuesta_error("Datos no válidos.", 400, errores)

    # 3. Validacions contra el servei d'usuaris (per REST, no per base de dades).
    doctor = obtener_recurso("doctores", datos["id_doctor"])
    if doctor is None:
        return respuesta_error(f"El doctor {datos['id_doctor']} no existe.", 404)

    centro = obtener_recurso("centros", datos["id_centro"])
    if centro is None:
        return respuesta_error(f"El centro {datos['id_centro']} no existe.", 404)

    paciente = obtener_recurso("pacientes", id_paciente)
    if paciente is None:
        return respuesta_error(f"El paciente {id_paciente} no existe.", 404)
    if paciente.get("estado") != "ACTIVO":
        return respuesta_error(
            f"El paciente {id_paciente} está INACTIVO y no puede pedir citas.", 409
        )

    # 4. Regles de l'agenda (consulten la NOSTRA base de dades de cites).
    if _doctor_ocupado(datos["id_doctor"], fecha):
        return respuesta_error(
            "El doctor ya tiene una cita a esa fecha y hora (doble reserva).",
            409,
            {"id_doctor": datos["id_doctor"], "fecha": fecha.strftime(FORMATO_FECHA)},
        )
    if _paciente_ocupado(id_paciente, fecha):
        return respuesta_error(
            "El paciente ya tiene otra cita a esa fecha y hora.",
            409,
            {"id_paciente": id_paciente, "fecha": fecha.strftime(FORMATO_FECHA)},
        )

    # 5. Tot correcte: guardem la cita.
    cita = Cita(
        fecha=fecha,
        motivo=datos["motivo"].strip(),
        estado=ESTADO_PROGRAMADA,
        id_paciente=id_paciente,
        id_doctor=datos["id_doctor"],
        id_centro=datos["id_centro"],
        id_usuario_registra=_id_usuario_token(),
    )
    db.session.add(cita)
    db.session.commit()

    # Afegim les dades obtingudes per REST perquè la resposta sigui més clara.
    respuesta = cita.to_dict()
    respuesta["detalle"] = {
        "doctor": {"nombre": doctor["nombre"], "especialidad": doctor["especialidad"]},
        "paciente": {"nombre": paciente["nombre"]},
        "centro": {"nombre": centro["nombre"], "direccion": centro["direccion"]},
    }
    return jsonify(respuesta), 201


# --- Llistar cites ----------------------------------------------------------------

@citas_bp.route("", methods=["GET"])
@requiere_rol("admin", "secretaria", "medico", "paciente")
def listar_citas():
    token = g.usuario_token
    rol = token["rol"]

    # Cada rol només pot fer servir els filtres que li corresponen.
    filtros_pedidos = set(request.args) - PARAMETROS_PAGINACION
    no_permitidos = filtros_pedidos - FILTROS_POR_ROL[rol]
    if no_permitidos:
        return respuesta_error(
            "Filtro no permitido para tu rol.",
            403,
            {"no_permitidos": sorted(no_permitidos),
             "permitidos": sorted(FILTROS_POR_ROL[rol])},
        )

    consulta = Cita.query
    aplicados = {}

    # Metges i pacients: sempre restringits a les seves pròpies cites.
    if rol == "medico":
        consulta = consulta.filter(Cita.id_doctor == token.get("id_doctor"))
        aplicados["id_doctor"] = token.get("id_doctor")
    elif rol == "paciente":
        consulta = consulta.filter(Cita.id_paciente == token.get("id_paciente"))
        aplicados["id_paciente"] = token.get("id_paciente")

    # Filtres numèrics (només n'hi haurà si el rol és admin).
    for campo in ("id_doctor", "id_centro", "id_paciente"):
        if campo in request.args:
            valor = request.args.get(campo)
            if not valor.isdigit():
                return respuesta_error(f"'{campo}' debe ser un número entero.", 400)
            consulta = consulta.filter(getattr(Cita, campo) == int(valor))
            aplicados[campo] = int(valor)

    if "estado" in request.args:
        estado = request.args["estado"]
        if estado not in ESTADOS_CITA:
            return respuesta_error(
                "Estado no válido.", 400, {"opciones": list(ESTADOS_CITA)}
            )
        consulta = consulta.filter(Cita.estado == estado)
        aplicados["estado"] = estado

    if "fecha" in request.args:
        dia = _parsear_dia(request.args["fecha"])
        if dia is None:
            return respuesta_error("'fecha' debe tener el formato AAAA-MM-DD.", 400)
        # Totes les cites d'aquell dia (de 00:00 fins a l'endemà a les 00:00).
        consulta = consulta.filter(
            Cita.fecha >= dia, Cita.fecha < dia + datetime.timedelta(days=1)
        )
        aplicados["fecha"] = request.args["fecha"]

    pagina, por_pagina = leer_paginacion()
    if pagina is None:
        return respuesta_error("'pagina' y 'por_pagina' deben ser números enteros.", 400)
    paginacion = consulta.order_by(Cita.fecha).paginate(
        page=pagina, per_page=por_pagina, error_out=False
    )
    return jsonify(
        {
            "filtros_aplicados": aplicados,
            "elementos": [cita.to_dict() for cita in paginacion.items],
            "paginacion": {
                "pagina": paginacion.page,
                "por_pagina": paginacion.per_page,
                "total": paginacion.total,
                "paginas": paginacion.pages,
            },
        }
    )


# --- Consultar, cancel·lar, reprogramar i eliminar ---------------------------------

def _buscar_cita(id_cita):
    cita = db.session.get(Cita, id_cita)
    if cita is None:
        return None, respuesta_error(f"La cita {id_cita} no existe.", 404)
    return cita, None


@citas_bp.route("/<int:id_cita>", methods=["GET"])
@requiere_rol("admin", "secretaria", "medico", "paciente")
def obtener_cita(id_cita):
    cita, error = _buscar_cita(id_cita)
    if error:
        return error
    if not _puede_ver(cita, g.usuario_token):
        return respuesta_error("No puedes ver citas de otras personas.", 403)
    return jsonify(cita.to_dict())


@citas_bp.route("/<int:id_cita>", methods=["PUT"])
@requiere_rol("secretaria", "admin")
def cancelar_cita(id_cita):
    cita, error = _buscar_cita(id_cita)
    if error:
        return error
    if cita.estado == ESTADO_CANCELADA:
        return respuesta_error(f"La cita {id_cita} ya estaba cancelada.", 409)

    cita.estado = ESTADO_CANCELADA
    db.session.commit()
    return jsonify(
        {"mensaje": f"La cita {id_cita} se ha cancelado correctamente.",
         "cita": cita.to_dict()}
    )


@citas_bp.route("/<int:id_cita>", methods=["PATCH"])
@requiere_rol("secretaria", "admin")
def reprogramar_cita(id_cita):
    cita, error = _buscar_cita(id_cita)
    if error:
        return error
    if cita.estado == ESTADO_CANCELADA:
        return respuesta_error("No se puede modificar una cita cancelada.", 409)

    datos = obtener_json()
    if datos is None:
        return respuesta_error("El cuerpo de la petición debe ser JSON.", 400)
    errores = validar_datos(datos, ESQUEMA_REPROGRAMAR, parcial=True)
    if not errores and not ({"fecha", "motivo"} & set(datos)):
        errores["cuerpo"] = "Indica 'fecha' y/o 'motivo'."

    nueva_fecha = None
    if "fecha" in datos and "fecha" not in errores:
        nueva_fecha = _parsear_fecha(datos["fecha"])
        if nueva_fecha is None:
            errores["fecha"] = "Formato no válido. Usa AAAA-MM-DDTHH:MM."
        elif nueva_fecha <= datetime.datetime.now():
            errores["fecha"] = "La cita debe ser en el futuro."
    if errores:
        return respuesta_error("Datos no válidos.", 400, errores)

    if nueva_fecha is not None:
        # Mateixes regles que en crear-la, sense comptar la pròpia cita.
        if _doctor_ocupado(cita.id_doctor, nueva_fecha, excluir_id=cita.id_cita):
            return respuesta_error("El doctor ya tiene una cita a esa fecha y hora.", 409)
        if _paciente_ocupado(cita.id_paciente, nueva_fecha, excluir_id=cita.id_cita):
            return respuesta_error("El paciente ya tiene otra cita a esa fecha y hora.", 409)
        cita.fecha = nueva_fecha
    if "motivo" in datos:
        cita.motivo = datos["motivo"].strip()

    db.session.commit()
    return jsonify({"mensaje": f"La cita {id_cita} se ha actualizado.", "cita": cita.to_dict()})


@citas_bp.route("/<int:id_cita>", methods=["DELETE"])
@requiere_rol("admin")
def eliminar_cita(id_cita):
    cita, error = _buscar_cita(id_cita)
    if error:
        return error
    db.session.delete(cita)
    db.session.commit()
    return jsonify({"mensaje": f"La cita {id_cita} se ha eliminado."})
