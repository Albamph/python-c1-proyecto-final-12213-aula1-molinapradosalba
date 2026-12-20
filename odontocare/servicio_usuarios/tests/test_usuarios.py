"""
Tests unitaris del servei d'usuaris amb el client de proves de Flask
(flask.testing, opció que proposa l'enunciat per a les proves).

Executar des de la carpeta servicio_usuarios:
    python -m pytest -v
"""

import jwt

from conftest import cabecera

DOCTOR = {"nombre": "Laia Puig", "especialidad": "Odontologia general",
          "username": "dra.puig", "password": "DoctoraPuig2027"}
PACIENTE = {"nombre": "Anna Garcia", "telefono": "600123001",
            "username": "pac.garcia", "password": "PacientGarcia1"}
CENTRO = {"nombre": "OdontoCare Sants", "direccion": "Carrer de Sants 120"}


# --- Autenticació ------------------------------------------------------------------

def test_login_correcto_devuelve_token(client, app):
    respuesta = client.post("/auth/login", json={"username": "admin", "password": "Admin1234!"})
    assert respuesta.status_code == 200
    token = respuesta.get_json()["token"]
    payload = jwt.decode(token, app.config["JWT_SECRET"], algorithms=["HS256"])
    assert payload["rol"] == "admin"
    assert "password" not in payload  # mai informació secreta al token


def test_login_incorrecto(client):
    respuesta = client.post("/auth/login", json={"username": "admin", "password": "malament"})
    assert respuesta.status_code == 401
    assert respuesta.get_json()["error"] is True


def test_login_sin_json(client):
    respuesta = client.post("/auth/login", data="hola", content_type="text/plain")
    assert respuesta.status_code == 400


def test_sin_token_401_y_token_falso_401(client):
    assert client.get("/admin/centros").status_code == 401
    falso = {"Authorization": "Bearer abc.def.ghi"}
    assert client.get("/admin/centros", headers=falso).status_code == 401


def test_token_caducado(client, app):
    import datetime
    ahora = datetime.datetime.now(datetime.timezone.utc)
    token = jwt.encode(
        {"sub": "1", "rol": "admin", "exp": ahora - datetime.timedelta(minutes=1)},
        app.config["JWT_SECRET"], algorithm="HS256",
    )
    respuesta = client.get("/admin/centros", headers={"Authorization": f"Bearer {token}"})
    assert respuesta.status_code == 401
    assert "caducado" in respuesta.get_json()["mensaje"]


def test_password_guardada_con_hash(app):
    from app.modelos import Usuario
    with app.app_context():
        admin = Usuario.query.filter_by(username="admin").first()
        assert admin.password_hash != "Admin1234!"
        assert admin.check_password("Admin1234!")


# --- Altes -----------------------------------------------------------------------

def test_crear_doctor_crea_usuario_medico(client, admin):
    respuesta = client.post("/admin/doctores", json=DOCTOR, headers=admin)
    assert respuesta.status_code == 201
    # El doctor pot fer login i el seu token porta el rol i l'id_doctor.
    perfil = client.get("/auth/perfil", headers=cabecera(client, "dra.puig", "DoctoraPuig2027"))
    assert perfil.get_json()["rol"] == "medico"
    assert perfil.get_json()["id_doctor"] == respuesta.get_json()["id_doctor"]


def test_crear_paciente_activo_por_defecto(client, admin):
    respuesta = client.post("/admin/pacientes", json=PACIENTE, headers=admin)
    assert respuesta.status_code == 201
    assert respuesta.get_json()["estado"] == "ACTIVO"


def test_carga_masiva_de_centros(client, admin):
    lista = [CENTRO, {"nombre": "OdontoCare Gràcia", "direccion": "Gran de Gràcia 45"}]
    respuesta = client.post("/admin/centros", json=lista, headers=admin)
    assert respuesta.status_code == 201
    assert respuesta.get_json()["creados"] == 2


def test_carga_masiva_todo_o_nada(client, admin):
    lista = [CENTRO, {"nombre": "Sense adreça"}]
    respuesta = client.post("/admin/centros", json=lista, headers=admin)
    assert respuesta.status_code == 400
    assert "1" in respuesta.get_json()["detalles"]  # l'error és a la posició 1
    # No s'ha guardat cap centre.
    llista = client.get("/admin/centros", headers=admin).get_json()
    assert llista["paginacion"]["total"] == 0


def test_validacion_de_datos(client, admin):
    erroneo = {"nombre": "X", "telefono": "abc", "estado": "DE BAIXA",
               "username": "a", "password": "1", "edad": 30}
    detalles = client.post("/admin/pacientes", json=erroneo, headers=admin).get_json()["detalles"]
    assert set(detalles) >= {"telefono", "estado", "username", "password", "campos_desconocidos"}


def test_username_duplicado_409(client, admin):
    client.post("/admin/pacientes", json=PACIENTE, headers=admin)
    assert client.post("/admin/pacientes", json=PACIENTE, headers=admin).status_code == 409


def test_crear_usuario_solo_admin_o_secretaria(client, admin):
    ok = {"username": "secretaria.marta", "password": "Secretaria2027", "rol": "secretaria"}
    assert client.post("/admin/usuario", json=ok, headers=admin).status_code == 201
    malo = dict(ok, username="otro", rol="medico")
    assert client.post("/admin/usuario", json=malo, headers=admin).status_code == 400


# --- Permisos per rol ----------------------------------------------------------

def test_secretaria_no_puede_crear(client, admin):
    client.post("/admin/usuario", headers=admin,
                json={"username": "secretaria.marta", "password": "Secretaria2027",
                      "rol": "secretaria"})
    secretaria = cabecera(client, "secretaria.marta", "Secretaria2027")
    assert client.post("/admin/centros", json=CENTRO, headers=secretaria).status_code == 403
    assert client.get("/admin/pacientes", headers=secretaria).status_code == 200


def test_paciente_no_ve_otros_pacientes(client, admin):
    client.post("/admin/pacientes", json=PACIENTE, headers=admin)
    paciente = cabecera(client, "pac.garcia", "PacientGarcia1")
    assert client.get("/admin/pacientes", headers=paciente).status_code == 403
    assert client.get("/admin/doctores", headers=paciente).status_code == 200


def test_rol_servicio_puede_consultar(client, app, admin):
    """El servei de cites s'identifica amb un token de rol 'servicio'."""
    client.post("/admin/pacientes", json=PACIENTE, headers=admin)
    token = jwt.encode({"sub": "servicio-citas", "rol": "servicio"},
                       app.config["JWT_SECRET"], algorithm="HS256")
    servicio = {"Authorization": f"Bearer {token}"}
    assert client.get("/admin/pacientes/1", headers=servicio).status_code == 200
    # ...però no pot crear res.
    assert client.post("/admin/centros", json=CENTRO, headers=servicio).status_code == 403


# --- Consultes, paginació, modificació i eliminació ----------------------------

def test_consulta_por_id_y_404(client, admin):
    client.post("/admin/centros", json=CENTRO, headers=admin)
    assert client.get("/admin/centros/1", headers=admin).get_json()["nombre"] == CENTRO["nombre"]
    assert client.get("/admin/centros/99", headers=admin).status_code == 404


def test_paginacion(client, admin):
    centros = [{"nombre": f"Centre {i}", "direccion": "Adreça"} for i in range(5)]
    client.post("/admin/centros", json=centros, headers=admin)
    pagina2 = client.get("/admin/centros?pagina=2&por_pagina=2", headers=admin).get_json()
    assert [c["nombre"] for c in pagina2["elementos"]] == ["Centre 2", "Centre 3"]
    assert pagina2["paginacion"] == {"pagina": 2, "por_pagina": 2, "total": 5, "paginas": 3}
    assert client.get("/admin/centros?pagina=abc", headers=admin).status_code == 400


def test_actualizar_estado_paciente(client, admin):
    client.post("/admin/pacientes", json=PACIENTE, headers=admin)
    respuesta = client.put("/admin/pacientes/1", json={"estado": "INACTIVO"}, headers=admin)
    assert respuesta.get_json()["estado"] == "INACTIVO"
    filtrado = client.get("/admin/pacientes?estado=INACTIVO", headers=admin).get_json()
    assert filtrado["paginacion"]["total"] == 1


def test_eliminar_doctor_elimina_su_usuario(client, admin):
    client.post("/admin/doctores", json=DOCTOR, headers=admin)
    assert client.delete("/admin/doctores/1", headers=admin).status_code == 200
    login = client.post("/auth/login", json={"username": "dra.puig", "password": "DoctoraPuig2027"})
    assert login.status_code == 401


def test_errores_siempre_en_json(client, admin):
    respuesta = client.get("/no-existe")
    assert respuesta.status_code == 404 and respuesta.is_json
    respuesta = client.delete("/admin/usuario", headers=admin)
    assert respuesta.status_code == 405 and respuesta.is_json
