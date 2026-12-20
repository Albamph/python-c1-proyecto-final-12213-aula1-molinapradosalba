"""
Tests del servei de cites.

El servei de cites demana dades al servei d'usuaris per REST. En aquests tests
no engeguem l'altre servei: simulem les seves respostes amb la llibreria
"responses", que intercepta les crides de requests.

Executar des de la carpeta servicio_citas:
    python -m pytest -v
"""

import datetime

import pytest
import requests
import responses

from conftest import token

URL = "http://usuarios-test/admin"
FUTURO = (datetime.date.today() + datetime.timedelta(days=10)).isoformat()


@pytest.fixture
def usuarios_simulado():
    """Simula el servei d'usuaris: doctors 1-2, centre 1, pacients 1 (actiu) i 2 (inactiu)."""
    with responses.RequestsMock(assert_all_requests_are_fired=False) as simulador:
        for id_doctor in (1, 2):
            simulador.get(f"{URL}/doctores/{id_doctor}", json={
                "id_doctor": id_doctor, "nombre": f"Doctor {id_doctor}", "especialidad": "General"})
        simulador.get(f"{URL}/centros/1", json={
            "id_centro": 1, "nombre": "OdontoCare Sants", "direccion": "Carrer de Sants 120"})
        simulador.get(f"{URL}/pacientes/1", json={
            "id_paciente": 1, "nombre": "Anna", "estado": "ACTIVO"})
        simulador.get(f"{URL}/pacientes/2", json={
            "id_paciente": 2, "nombre": "Oriol", "estado": "INACTIVO"})
        for tipo in ("doctores", "centros", "pacientes"):
            simulador.get(f"{URL}/{tipo}/99", status=404, json={"error": True})
        yield simulador


def cita(**cambios):
    datos = {"fecha": f"{FUTURO}T10:00", "motivo": "Revisión", "id_doctor": 1,
             "id_centro": 1, "id_paciente": 1}
    datos.update(cambios)
    return datos


@pytest.fixture
def admin(app):
    return token(app, "admin")


# --- Agendar -----------------------------------------------------------------

def test_agendar_cita_correcta(client, admin, usuarios_simulado):
    respuesta = client.post("/citas", json=cita(), headers=admin)
    assert respuesta.status_code == 201
    datos = respuesta.get_json()
    assert datos["estado"] == "Programada"
    assert datos["detalle"]["centro"]["nombre"] == "OdontoCare Sants"
    # La crida al servei d'usuaris porta el token intern de rol "servicio".
    cabecera = usuarios_simulado.calls[0].request.headers["Authorization"]
    assert cabecera.startswith("Bearer ")


@pytest.mark.parametrize("cambio, codigo", [
    ({"id_doctor": 99}, 404),     # a. el doctor no existeix
    ({"id_centro": 99}, 404),     # b. el centre no existeix
    ({"id_paciente": 99}, 404),   # c. el pacient no existeix...
    ({"id_paciente": 2}, 409),    # ...o està inactiu
])
def test_validaciones_obligatorias(client, admin, usuarios_simulado, cambio, codigo):
    assert client.post("/citas", json=cita(**cambio), headers=admin).status_code == codigo


def test_doble_reserva_del_doctor(client, admin, usuarios_simulado):
    assert client.post("/citas", json=cita(), headers=admin).status_code == 201
    repetida = client.post("/citas", json=cita(id_paciente=1, motivo="Una altra"), headers=admin)
    assert repetida.status_code == 409
    assert "doble reserva" in repetida.get_json()["mensaje"]
    # Un altre doctor a la mateixa hora... el pacient ja està ocupat.
    assert client.post("/citas", json=cita(id_doctor=2), headers=admin).status_code == 409


def test_cita_cancelada_libera_la_hora(client, admin, usuarios_simulado):
    id_cita = client.post("/citas", json=cita(), headers=admin).get_json()["id_cita"]
    client.put(f"/citas/{id_cita}", headers=admin)
    assert client.post("/citas", json=cita(), headers=admin).status_code == 201


def test_datos_no_validos(client, admin):
    erronea = {"fecha": "15/01/2027", "motivo": "x", "id_doctor": "uno", "id_centro": True}
    respuesta = client.post("/citas", json=erronea, headers=admin)
    assert respuesta.status_code == 400
    assert set(respuesta.get_json()["detalles"]) >= {"fecha", "motivo", "id_doctor", "id_centro"}


def test_fecha_en_el_pasado(client, admin):
    respuesta = client.post("/citas", json=cita(fecha="2020-01-01T10:00"), headers=admin)
    assert respuesta.get_json()["detalles"]["fecha"] == "La cita debe ser en el futuro."


def test_paciente_pide_cita_para_si_mismo(client, app, usuarios_simulado):
    paciente = token(app, "paciente", id_paciente=1)
    sin_id = cita()
    del sin_id["id_paciente"]
    respuesta = client.post("/citas", json=sin_id, headers=paciente)
    assert respuesta.status_code == 201
    assert respuesta.get_json()["id_paciente"] == 1
    assert client.post("/citas", json=cita(id_paciente=2), headers=paciente).status_code == 403


def test_roles_que_no_pueden_agendar(client, app):
    for rol in ("secretaria", "medico"):
        assert client.post("/citas", json=cita(), headers=token(app, rol)).status_code == 403


def test_servicio_usuarios_caido(client, admin):
    with responses.RequestsMock() as simulador:
        simulador.get(f"{URL}/doctores/1", body=requests.ConnectionError("caigut"))
        respuesta = client.post("/citas", json=cita(), headers=admin)
    assert respuesta.status_code == 503
    assert respuesta.is_json


# --- Llistar ---------------------------------------------------------------------

@pytest.fixture
def tres_citas(client, admin, usuarios_simulado):
    client.post("/citas", json=cita(), headers=admin)
    client.post("/citas", json=cita(fecha=f"{FUTURO}T11:00", id_doctor=2), headers=admin)
    otro_dia = (datetime.date.today() + datetime.timedelta(days=11)).isoformat()
    client.post("/citas", json=cita(fecha=f"{otro_dia}T09:00"), headers=admin)


def test_medico_solo_ve_sus_citas(client, app, tres_citas):
    medico = token(app, "medico", id_doctor=2)
    datos = client.get("/citas", headers=medico).get_json()
    assert [c["id_doctor"] for c in datos["elementos"]] == [2]
    assert client.get("/citas?id_doctor=1", headers=medico).status_code == 403


def test_secretaria_filtra_por_fecha(client, app, tres_citas):
    secretaria = token(app, "secretaria")
    datos = client.get(f"/citas?fecha={FUTURO}", headers=secretaria).get_json()
    assert datos["paginacion"]["total"] == 2
    assert client.get("/citas?estado=Programada", headers=secretaria).status_code == 403


def test_admin_filtra_por_todo(client, admin, tres_citas):
    assert client.get("/citas?id_doctor=1", headers=admin).get_json()["paginacion"]["total"] == 2
    filtro = f"/citas?id_doctor=1&id_centro=1&id_paciente=1&estado=Programada&fecha={FUTURO}"
    assert client.get(filtro, headers=admin).get_json()["paginacion"]["total"] == 1
    assert client.get("/citas?estado=Inventat", headers=admin).status_code == 400
    assert client.get("/citas?fecha=ahir", headers=admin).status_code == 400


def test_paginacion_de_citas(client, admin, tres_citas):
    datos = client.get("/citas?por_pagina=2&pagina=2", headers=admin).get_json()
    assert len(datos["elementos"]) == 1
    assert datos["paginacion"]["paginas"] == 2


# --- Consultar, cancel·lar, reprogramar i eliminar ----------------------------

def test_cancelar_cita(client, app, admin, usuarios_simulado):
    id_cita = client.post("/citas", json=cita(), headers=admin).get_json()["id_cita"]
    secretaria = token(app, "secretaria")
    respuesta = client.put(f"/citas/{id_cita}", headers=secretaria)
    assert respuesta.status_code == 200
    assert respuesta.get_json()["cita"]["estado"] == "Cancelada"
    assert client.put(f"/citas/{id_cita}", headers=secretaria).status_code == 409
    assert client.put("/citas/999", headers=secretaria).status_code == 404
    assert client.put(f"/citas/{id_cita}", headers=token(app, "medico")).status_code == 403


def test_ver_cita_ajena_prohibido(client, app, admin, usuarios_simulado):
    id_cita = client.post("/citas", json=cita(), headers=admin).get_json()["id_cita"]
    otro = token(app, "paciente", id_paciente=5)
    propio = token(app, "paciente", id_paciente=1)
    assert client.get(f"/citas/{id_cita}", headers=otro).status_code == 403
    assert client.get(f"/citas/{id_cita}", headers=propio).status_code == 200


def test_reprogramar_y_eliminar(client, admin, usuarios_simulado):
    id_cita = client.post("/citas", json=cita(), headers=admin).get_json()["id_cita"]
    client.post("/citas", json=cita(fecha=f"{FUTURO}T12:00", id_paciente=1, motivo="Altra"),
                headers=admin)
    # No es pot moure a una hora on el doctor ja està ocupat.
    assert client.patch(f"/citas/{id_cita}", json={"fecha": f"{FUTURO}T12:00"},
                        headers=admin).status_code == 409
    nueva = client.patch(f"/citas/{id_cita}", json={"fecha": f"{FUTURO}T13:00"}, headers=admin)
    assert nueva.get_json()["cita"]["fecha"] == f"{FUTURO}T13:00"
    assert client.delete(f"/citas/{id_cita}", headers=admin).status_code == 200
    assert client.get(f"/citas/{id_cita}", headers=admin).status_code == 404


def test_sin_token(client):
    assert client.get("/citas").status_code == 401
