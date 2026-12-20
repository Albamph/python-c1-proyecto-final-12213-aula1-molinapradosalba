"""
Client REST del servei d'usuaris (comunicació entre microserveis).

El servei de cites no pot llegir la base de dades del servei d'usuaris.
Quan necessita saber si un doctor, un pacient o un centre existeix,
fa una petició HTTP amb la llibreria requests (Tema 1c del C1), igual que
ho faria qualsevol altre client.

Per identificar-se, el servei de cites genera un token propi amb el rol
intern "servicio", de curta durada (2 minuts) i signat amb la clau compartida.
"""

import datetime

import jwt
import requests
from flask import current_app


class ServicioUsuariosNoDisponible(Exception):
    """El servei d'usuaris no respon o retorna un error inesperat."""


def _token_servicio():
    ara = datetime.datetime.now(datetime.timezone.utc)
    payload = {
        "sub": "servicio-citas",
        "rol": "servicio",
        "iat": ara,
        "exp": ara + datetime.timedelta(minutes=2),
    }
    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm=current_app.config["JWT_ALGORITMO"],
    )


def obtener_recurso(tipo, identificador):
    """Demana GET /admin/<tipo>/<id> al servei d'usuaris.

    tipo: "doctores", "pacientes" o "centros".
    Retorna el diccionari JSON si existeix, o None si l'altre servei diu 404.
    Llança ServicioUsuariosNoDisponible si no hi ha connexió o falla.
    """
    url = f"{current_app.config['USUARIOS_URL']}/admin/{tipo}/{identificador}"
    cabeceras = {"Authorization": f"Bearer {_token_servicio()}"}
    try:
        respuesta = requests.get(
            url, headers=cabeceras, timeout=current_app.config["USUARIOS_TIMEOUT"]
        )
    except requests.RequestException as error:
        raise ServicioUsuariosNoDisponible(str(error)) from error

    if respuesta.status_code == 200:
        return respuesta.json()
    if respuesta.status_code == 404:
        return None
    raise ServicioUsuariosNoDisponible(
        f"Respuesta inesperada {respuesta.status_code} de {url}"
    )
