"""
pruebas_endpoints.py — Proves d'integració i documentació dels endpoints.

Fa peticions reals als dos microserveis (que han d'estar engegats i amb les
dades de carga_inicial.py ja carregades) i, per a cada prova, comprova que el
codi HTTP és l'esperat.

Per a cada prova mostra el que demana l'enunciat:
- l'endpoint utilitzat (ruta completa del servei REST)
- el cos d'entrada en JSON
i, a més, el rol que fa la petició, el codi esperat/obtingut i la resposta.

Ús:
    python pruebas_endpoints.py
    python pruebas_endpoints.py --markdown ../docs/pruebas_endpoints.md

Si alguna prova no dona el codi esperat, el programa acaba amb codi d'error 1
(així també serveix com a test automàtic).
"""

import argparse
import datetime
import json
import os
import sys

import requests

TIMEOUT = 10

# Credencials de data/datos.csv (dades fictícies).
CREDENCIALES = {
    "admin": ("admin", "Admin1234!"),
    "secretaria": ("secretaria.marta", "Secretaria2027"),
    "medico": ("dra.puig", "DoctoraPuig2027"),
    "paciente": ("pac.garcia", "PacientGarcia1"),
}


class Probador:
    """Executa les proves i en guarda el resultat per generar la documentació."""

    def __init__(self, url_usuarios, url_citas):
        self.urls = {"usuarios": url_usuarios, "citas": url_citas}
        self.tokens = {}
        self.resultados = []

    def login(self, rol):
        username, password = CREDENCIALES[rol]
        respuesta = requests.post(
            f"{self.urls['usuarios']}/auth/login",
            json={"username": username, "password": password},
            timeout=TIMEOUT,
        )
        respuesta.raise_for_status()
        self.tokens[rol] = respuesta.json()["token"]

    def probar(self, seccion, descripcion, metodo, servicio, ruta, esperado,
               rol=None, cuerpo=None, token=None):
        """Fa una petició i compara el codi HTTP amb l'esperat."""
        url = f"{self.urls[servicio]}{ruta}"
        cabeceras = {}
        if token is not None:
            cabeceras["Authorization"] = f"Bearer {token}"
        elif rol is not None:
            cabeceras["Authorization"] = f"Bearer {self.tokens[rol]}"

        respuesta = requests.request(
            metodo, url, json=cuerpo, headers=cabeceras, timeout=TIMEOUT
        )
        try:
            datos = respuesta.json()
        except ValueError:
            datos = {"texto": respuesta.text}

        correcto = respuesta.status_code == esperado
        self.resultados.append(
            {
                "seccion": seccion,
                "descripcion": descripcion,
                "metodo": metodo,
                "url": url,
                "rol": rol or ("token falso" if token else "sin token"),
                "cuerpo": cuerpo,
                "esperado": esperado,
                "obtenido": respuesta.status_code,
                "correcto": correcto,
                "respuesta": datos,
            }
        )
        marca = "✅" if correcto else "❌"
        print(f"{marca} [{respuesta.status_code}] {metodo} {url} ({descripcion})")
        return datos


def ejecutar_pruebas(p):
    """Totes les proves, en l'ordre en què es documenten."""
    for rol in CREDENCIALES:
        p.login(rol)

    # Dies de les cites de prova: d'aquí a 7 i 8 dies (no xoquen amb carga_inicial).
    dia1 = datetime.date.today() + datetime.timedelta(days=7)
    dia2 = datetime.date.today() + datetime.timedelta(days=8)
    hora = lambda dia, hh, mm=0: f"{dia.isoformat()}T{hh:02d}:{mm:02d}"  # noqa: E731

    # ---------------------------------------------------------------- AUTENTICACIÓ
    s = "1. Autenticación (auth_bp)"
    p.probar(s, "Login correcto de admin", "POST", "usuarios", "/auth/login", 200,
             cuerpo={"username": "admin", "password": "Admin1234!"})
    p.probar(s, "Login con contraseña incorrecta", "POST", "usuarios", "/auth/login", 401,
             cuerpo={"username": "admin", "password": "incorrecta"})
    p.probar(s, "Login sin campos obligatorios", "POST", "usuarios", "/auth/login", 400,
             cuerpo={"username": "admin"})
    p.probar(s, "Ruta protegida sin token", "GET", "usuarios", "/auth/perfil", 401)
    p.probar(s, "Ruta protegida con token falso", "GET", "usuarios", "/auth/perfil", 401,
             token="token.falso.inventado")
    p.probar(s, "Perfil del médico (datos del token)", "GET", "usuarios", "/auth/perfil",
             200, rol="medico")
    p.probar(s, "Registro de usuario autorizado (admin)", "POST", "usuarios",
             "/auth/registro", 201, rol="admin",
             cuerpo={"username": "secretaria.jordi", "password": "Secretaria2028",
                     "rol": "secretaria"})
    p.probar(s, "Registro con rol no permitido", "POST", "usuarios", "/auth/registro", 400,
             rol="admin",
             cuerpo={"username": "intrus", "password": "Contrasenya1", "rol": "superadmin"})

    # ------------------------------------------------------------- ADMINISTRACIÓ
    s = "2. Administración (admin_bp)"
    p.probar(s, "Crear usuario secretaria", "POST", "usuarios", "/admin/usuario", 201,
             rol="admin",
             cuerpo={"username": "secretaria.eva", "password": "Secretaria2029",
                     "rol": "secretaria"})
    p.probar(s, "Crear centro (alta individual)", "POST", "usuarios", "/admin/centros", 201,
             rol="admin",
             cuerpo={"nombre": "OdontoCare Badalona", "direccion": "Carrer del Mar 3, Badalona"})
    p.probar(s, "Crear centros (carga masiva JSON)", "POST", "usuarios", "/admin/centros",
             201, rol="admin",
             cuerpo=[{"nombre": "OdontoCare Girona", "direccion": "Plaça Catalunya 1, Girona"},
                     {"nombre": "OdontoCare Lleida", "direccion": "Rambla Ferran 8, Lleida"}])
    p.probar(s, "Carga masiva con un registro incorrecto (no se guarda nada)", "POST",
             "usuarios", "/admin/centros", 400, rol="admin",
             cuerpo=[{"nombre": "OdontoCare Reus", "direccion": "Raval 5, Reus"},
                     {"nombre": "OdontoCare Vic"}])
    p.probar(s, "Crear doctor (crea también usuario 'medico')", "POST", "usuarios",
             "/admin/doctores", 201, rol="admin",
             cuerpo={"nombre": "Marta Riera", "especialidad": "Implantologia",
                     "username": "dra.riera", "password": "DoctoraRiera2027"})
    p.probar(s, "Crear paciente (crea también usuario 'paciente')", "POST", "usuarios",
             "/admin/pacientes", 201, rol="admin",
             cuerpo={"nombre": "Joan Prat", "telefono": "600123099", "estado": "ACTIVO",
                     "username": "pac.prat", "password": "PacientPrat1"})
    p.probar(s, "Crear paciente con datos no válidos", "POST", "usuarios",
             "/admin/pacientes", 400, rol="admin",
             cuerpo={"nombre": "Sense Telèfon", "telefono": "abc", "estado": "DE BAIXA",
                     "username": "pac.x", "password": "123"})
    p.probar(s, "Crear paciente con username repetido", "POST", "usuarios",
             "/admin/pacientes", 409, rol="admin",
             cuerpo={"nombre": "Anna Garcia 2", "telefono": "600123001",
                     "username": "pac.garcia", "password": "PacientGarcia1"})
    p.probar(s, "Secretaria intenta crear un centro", "POST", "usuarios", "/admin/centros",
             403, rol="secretaria", cuerpo={"nombre": "Centre pirata", "direccion": "?"})
    p.probar(s, "Listar doctores con paginación", "GET", "usuarios",
             "/admin/doctores?pagina=1&por_pagina=2", 200, rol="secretaria")
    p.probar(s, "Consultar doctor por ID", "GET", "usuarios", "/admin/doctores/1", 200,
             rol="admin")
    p.probar(s, "Consultar paciente inexistente", "GET", "usuarios", "/admin/pacientes/9999",
             404, rol="admin")
    p.probar(s, "Un paciente no puede ver la lista de pacientes", "GET", "usuarios",
             "/admin/pacientes", 403, rol="paciente")
    p.probar(s, "Listar usuarios filtrando por rol", "GET", "usuarios",
             "/admin/usuarios?rol=medico", 200, rol="admin")
    inactivos = p.probar(s, "Listar pacientes INACTIVOS", "GET", "usuarios",
                         "/admin/pacientes?estado=INACTIVO", 200, rol="admin")
    id_inactivo = inactivos["elementos"][0]["id_paciente"]
    p.probar(s, "Modificar el teléfono de un paciente", "PUT", "usuarios",
             "/admin/pacientes/2", 200, rol="admin", cuerpo={"telefono": "611222333"})

    # ------------------------------------------------------------------- CITES
    s = "3. Citas (citas_bp) — se comunica con el servicio de usuarios por REST"
    cita = p.probar(s, "Agendar cita (admin)", "POST", "citas", "/citas", 201, rol="admin",
                    cuerpo={"fecha": hora(dia1, 9), "motivo": "Limpieza dental",
                            "id_doctor": 1, "id_centro": 1, "id_paciente": 2})
    id_cita = cita.get("id_cita")
    p.probar(s, "Doble reserva: mismo doctor, misma fecha y hora", "POST", "citas", "/citas",
             409, rol="admin",
             cuerpo={"fecha": hora(dia1, 9), "motivo": "Revisión",
                     "id_doctor": 1, "id_centro": 2, "id_paciente": 3})
    p.probar(s, "Doctor inexistente", "POST", "citas", "/citas", 404, rol="admin",
             cuerpo={"fecha": hora(dia1, 10), "motivo": "Revisión",
                     "id_doctor": 999, "id_centro": 1, "id_paciente": 3})
    p.probar(s, "Centro inexistente", "POST", "citas", "/citas", 404, rol="admin",
             cuerpo={"fecha": hora(dia1, 10), "motivo": "Revisión",
                     "id_doctor": 1, "id_centro": 999, "id_paciente": 3})
    p.probar(s, "Paciente INACTIVO", "POST", "citas", "/citas", 409, rol="admin",
             cuerpo={"fecha": hora(dia1, 10), "motivo": "Revisión",
                     "id_doctor": 1, "id_centro": 1, "id_paciente": id_inactivo})
    p.probar(s, "Datos no válidos (fecha pasada, motivo corto)", "POST", "citas", "/citas",
             400, rol="admin",
             cuerpo={"fecha": "2020-01-01T10:00", "motivo": "x",
                     "id_doctor": 1, "id_centro": 1, "id_paciente": 3})
    cita_paciente = p.probar(
        s, "El paciente pide cita para sí mismo", "POST", "citas", "/citas", 201,
        rol="paciente",
        cuerpo={"fecha": hora(dia1, 11), "motivo": "Me duele una muela",
                "id_doctor": 2, "id_centro": 1})
    p.probar(s, "El paciente intenta pedir cita para otra persona", "POST", "citas",
             "/citas", 403, rol="paciente",
             cuerpo={"fecha": hora(dia1, 12), "motivo": "Revisión",
                     "id_doctor": 2, "id_centro": 1, "id_paciente": 3})
    p.probar(s, "La secretaria no puede agendar (rol no permitido)", "POST", "citas",
             "/citas", 403, rol="secretaria",
             cuerpo={"fecha": hora(dia1, 12), "motivo": "Revisión",
                     "id_doctor": 2, "id_centro": 1, "id_paciente": 3})
    p.probar(s, "Agendar otra cita (admin)", "POST", "citas", "/citas", 201, rol="admin",
             cuerpo={"fecha": hora(dia2, 16, 30), "motivo": "Ortodoncia: control",
                     "id_doctor": 2, "id_centro": 2, "id_paciente": 4})

    p.probar(s, "Médico: solo ve sus propias citas", "GET", "citas", "/citas", 200,
             rol="medico")
    p.probar(s, "Médico intenta filtrar por otro doctor", "GET", "citas", "/citas?id_doctor=2",
             403, rol="medico")
    p.probar(s, "Secretaria: filtra por fecha", "GET", "citas",
             f"/citas?fecha={dia1.isoformat()}", 200, rol="secretaria")
    p.probar(s, "Secretaria intenta filtrar por doctor", "GET", "citas", "/citas?id_doctor=1",
             403, rol="secretaria")
    p.probar(s, "Admin: filtra por doctor y estado", "GET", "citas",
             "/citas?id_doctor=2&estado=Programada", 200, rol="admin")
    p.probar(s, "Admin: filtra por centro, paciente y fecha", "GET", "citas",
             f"/citas?id_centro=2&id_paciente=4&fecha={dia2.isoformat()}", 200, rol="admin")
    p.probar(s, "Paciente: ve sus citas", "GET", "citas", "/citas", 200, rol="paciente")
    p.probar(s, "Paciente intenta ver una cita ajena", "GET", "citas", f"/citas/{id_cita}",
             403, rol="paciente")
    p.probar(s, "Consultar una cita por ID (secretaria)", "GET", "citas", f"/citas/{id_cita}",
             200, rol="secretaria")
    p.probar(s, "Reprogramar una cita (cambiar hora)", "PATCH", "citas", f"/citas/{id_cita}",
             200, rol="secretaria", cuerpo={"fecha": hora(dia1, 9, 30)})
    p.probar(s, "Cancelar cita (secretaria)", "PUT", "citas", f"/citas/{id_cita}", 200,
             rol="secretaria")
    p.probar(s, "Cancelar una cita ya cancelada", "PUT", "citas", f"/citas/{id_cita}", 409,
             rol="secretaria")
    p.probar(s, "Cancelar una cita inexistente", "PUT", "citas", "/citas/9999", 404,
             rol="admin")
    p.probar(s, "Un médico no puede cancelar citas", "PUT", "citas",
             f"/citas/{cita_paciente.get('id_cita')}", 403, rol="medico")
    p.probar(s, "Eliminar una cita (admin)", "DELETE", "citas",
             f"/citas/{cita_paciente.get('id_cita')}", 200, rol="admin")
    p.probar(s, "Ruta inexistente (error también en JSON)", "GET", "citas", "/no-existe", 404,
             rol="admin")


# --- Documentació en Markdown --------------------------------------------------

def _acortar_tokens(datos):
    """Escurça els tokens perquè la documentació sigui llegible."""
    if isinstance(datos, dict):
        return {
            k: (v[:25] + "..." if k == "token" and isinstance(v, str) else _acortar_tokens(v))
            for k, v in datos.items()
        }
    if isinstance(datos, list):
        return [_acortar_tokens(v) for v in datos]
    return datos


def generar_markdown(resultados, ruta):
    correctas = sum(r["correcto"] for r in resultados)
    lineas = [
        "# Pruebas de endpoints — OdontoCare",
        "",
        "Documento generado automáticamente por `odontocare/cliente/pruebas_endpoints.py` "
        f"el {datetime.datetime.now():%d/%m/%Y %H:%M}.",
        "",
        "Para cada prueba se indica el **endpoint** (ruta completa del servicio REST), "
        "el **cuerpo de entrada en JSON**, el rol que hace la petición, "
        "el código HTTP esperado y el obtenido, y la respuesta del servidor.",
        "",
        f"**Resultado: {correctas} de {len(resultados)} pruebas correctas.**",
        "",
        "- Servicio de usuarios: `http://localhost:5001`",
        "- Servicio de citas: `http://localhost:5002`",
        "- Todas las rutas protegidas reciben la cabecera `Authorization: Bearer <token>`.",
        "",
        "## Índice",
        "",
        "| # | Prueba | Petición | Rol | Esperado | Obtenido |",
        "|---|---|---|---|---|---|",
    ]
    for n, r in enumerate(resultados, start=1):
        ruta_corta = r["url"].split(":", 2)[-1].split("/", 1)[-1]
        marca = "✅" if r["correcto"] else "❌"
        lineas.append(
            f"| {n} | {r['descripcion']} | `{r['metodo']} /{ruta_corta}` | {r['rol']} "
            f"| {r['esperado']} | {r['obtenido']} {marca} |"
        )

    seccion_actual = None
    for n, r in enumerate(resultados, start=1):
        if r["seccion"] != seccion_actual:
            seccion_actual = r["seccion"]
            lineas += ["", f"## {seccion_actual}"]
        lineas += [
            "",
            f"### {n}. {r['descripcion']}",
            "",
            f"- **Endpoint:** `{r['metodo']} {r['url']}`",
            f"- **Rol:** {r['rol']}",
            f"- **Código esperado / obtenido:** {r['esperado']} / {r['obtenido']} "
            f"{'✅' if r['correcto'] else '❌'}",
            "",
            "**Entrada (JSON):**",
            "",
            "```json",
            json.dumps(r["cuerpo"], indent=2, ensure_ascii=False)
            if r["cuerpo"] is not None else "(sin cuerpo)",
            "```",
            "",
            "**Respuesta:**",
            "",
            "```json",
            json.dumps(_acortar_tokens(r["respuesta"]), indent=2, ensure_ascii=False),
            "```",
        ]
    with open(ruta, "w", encoding="utf-8") as fichero:
        fichero.write("\n".join(lineas) + "\n")
    print(f"\n📝 Documentación guardada en {ruta}")


def main():
    parser = argparse.ArgumentParser(description="Pruebas de integración de OdontoCare")
    parser.add_argument(
        "--usuarios", default=os.environ.get("USUARIOS_URL", "http://localhost:5001")
    )
    parser.add_argument("--citas", default=os.environ.get("CITAS_URL", "http://localhost:5002"))
    parser.add_argument("--markdown", help="Ruta donde guardar la documentación en Markdown")
    args = parser.parse_args()

    probador = Probador(args.usuarios, args.citas)
    try:
        ejecutar_pruebas(probador)
    except requests.ConnectionError:
        sys.exit("❌ No se puede conectar con los servicios. ¿Están arrancados?")

    fallidas = [r for r in probador.resultados if not r["correcto"]]
    print(f"\nResultado: {len(probador.resultados) - len(fallidas)} de "
          f"{len(probador.resultados)} pruebas correctas.")
    if args.markdown:
        generar_markdown(probador.resultados, args.markdown)
    sys.exit(1 if fallidas else 0)


if __name__ == "__main__":
    main()
