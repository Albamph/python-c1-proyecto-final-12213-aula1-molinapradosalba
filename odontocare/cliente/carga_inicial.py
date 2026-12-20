"""
carga_inicial.py — Client extern d'OdontoCare (llibreria requests, Tema 1c del C1).

Què fa, en ordre:
1. Llegeix i VALIDA el fitxer CSV local (per defecte data/datos.csv).
   El servidor no rep mai el CSV: el processem aquí i enviem registre a registre.
2. Fa login amb l'usuari admin que apareix al CSV.
3. Envia cada registre a l'endpoint corresponent del servei d'usuaris:
   secretaries → /admin/usuario, centres → /admin/centros,
   doctors → /admin/doctores, pacients → /admin/pacientes.
4. Crea una cita mèdica al servei de cites.
5. Imprimeix a la consola el JSON de la cita creada.

Ús:
    python carga_inicial.py
    python carga_inicial.py --csv ../../data/datos.csv \
        --usuarios http://localhost:5001 --citas http://localhost:5002
"""

import argparse
import csv
import datetime
import json
import os
import sys
from pathlib import Path

import requests

# Ruta per defecte del CSV: <arrel del repositori>/data/datos.csv
CSV_DEFECTO = Path(__file__).resolve().parents[2] / "data" / "datos.csv"
TIMEOUT = 10  # segons màxims d'espera per petició

TIPOS_VALIDOS = ("admin", "secretaria", "centro", "doctor", "paciente")
# Columnes obligatòries segons el tipus de registre.
OBLIGATORIOS = {
    "admin": ("username", "password"),
    "secretaria": ("username", "password"),
    "centro": ("nombre", "direccion"),
    "doctor": ("username", "password", "nombre", "especialidad"),
    "paciente": ("username", "password", "nombre", "telefono"),
}


# --- 1. Lectura i validació del CSV ------------------------------------------------

def validar_fila(fila):
    """Retorna una llista d'errors de la fila (buida si és correcta).

    Lliçó del B2: revisar i preparar les dades ABANS d'enviar-les.
    """
    errores = []
    tipo = fila.get("tipo", "")
    if tipo not in TIPOS_VALIDOS:
        return [f"tipo '{tipo}' no válido (opciones: {', '.join(TIPOS_VALIDOS)})"]

    for columna in OBLIGATORIOS[tipo]:
        if not fila.get(columna):
            errores.append(f"falta '{columna}'")

    if tipo == "paciente":
        telefono = fila.get("telefono", "")
        if telefono and not telefono.lstrip("+").isdigit():
            errores.append(f"teléfono '{telefono}' no válido (solo números)")
        estado = fila.get("estado") or "ACTIVO"
        if estado not in ("ACTIVO", "INACTIVO"):
            errores.append(f"estado '{estado}' no válido (ACTIVO/INACTIVO)")
    return errores


def leer_csv(ruta):
    """Llegeix el CSV i separa les files correctes de les incorrectes."""
    correctas, incorrectas = [], []
    # "utf-8-sig" també llegeix bé el CSV si s'ha desat amb Excel (que afegeix una marca BOM).
    with open(ruta, newline="", encoding="utf-8-sig") as fichero:
        lector = csv.DictReader(fichero)
        # Comencem a 2 perquè la fila 1 és la capçalera (així coincideix amb l'editor).
        for numero, fila in enumerate(lector, start=2):
            # Netegem els espais de cada valor.
            fila = {clave: (valor or "").strip() for clave, valor in fila.items()}
            errores = validar_fila(fila)
            if errores:
                incorrectas.append((numero, fila, errores))
            else:
                correctas.append(fila)
    return correctas, incorrectas


# --- 2 i 3. Login i enviament de registres -----------------------------------------

def login(url_usuarios, username, password):
    respuesta = requests.post(
        f"{url_usuarios}/auth/login",
        json={"username": username, "password": password},
        timeout=TIMEOUT,
    )
    if respuesta.status_code != 200:
        sys.exit(f"❌ Login fallido ({respuesta.status_code}): {respuesta.json()}")
    return respuesta.json()["token"]


def construir_peticion(fila):
    """Converteix una fila del CSV en (endpoint, JSON) per a l'API."""
    tipo = fila["tipo"]
    if tipo == "secretaria":
        return "/admin/usuario", {
            "username": fila["username"], "password": fila["password"], "rol": "secretaria",
        }
    if tipo == "centro":
        return "/admin/centros", {"nombre": fila["nombre"], "direccion": fila["direccion"]}
    if tipo == "doctor":
        return "/admin/doctores", {
            "nombre": fila["nombre"], "especialidad": fila["especialidad"],
            "username": fila["username"], "password": fila["password"],
        }
    # paciente
    return "/admin/pacientes", {
        "nombre": fila["nombre"], "telefono": fila["telefono"],
        "estado": fila.get("estado") or "ACTIVO",
        "username": fila["username"], "password": fila["password"],
    }


def enviar_registros(url_usuarios, cabeceras, filas):
    """Envia els registres d'un en un i en compta el resultat."""
    resumen = {"creados": 0, "ya_existian": 0, "errores": 0}
    # Ordre lògic: primer usuaris i centres, després doctors i pacients.
    orden = {"secretaria": 0, "centro": 1, "doctor": 2, "paciente": 3}
    for fila in sorted(filas, key=lambda f: orden[f["tipo"]]):
        endpoint, cuerpo = construir_peticion(fila)
        respuesta = requests.post(
            f"{url_usuarios}{endpoint}", json=cuerpo, headers=cabeceras, timeout=TIMEOUT
        )
        nombre = cuerpo.get("nombre") or cuerpo.get("username")
        if respuesta.status_code == 201:
            resumen["creados"] += 1
            print(f"   ✅ POST {endpoint} → 201 {fila['tipo']}: {nombre}")
        elif respuesta.status_code == 409:
            # Si tornem a executar el script, els registres ja hi són: no és un error.
            resumen["ya_existian"] += 1
            print(f"   ↩️  POST {endpoint} → 409 ya existía: {nombre}")
        else:
            resumen["errores"] += 1
            print(f"   ❌ POST {endpoint} → {respuesta.status_code}: {respuesta.json()}")
    return resumen


# --- 4. Creació d'una cita -------------------------------------------------------

def primer_elemento(url, cabeceras, parametros=None):
    respuesta = requests.get(url, headers=cabeceras, params=parametros, timeout=TIMEOUT)
    respuesta.raise_for_status()
    elementos = respuesta.json()["elementos"]
    if not elementos:
        sys.exit(f"❌ No hay datos en {url} para crear la cita.")
    return elementos[0]


def crear_cita(url_usuarios, url_citas, cabeceras):
    """Crea una cita per demà a les 10:00 amb el primer doctor, centre i pacient actiu.

    Si el doctor ja té aquella hora ocupada (per exemple, si executem el script
    dues vegades), provem la franja de 30 minuts següent.
    """
    doctor = primer_elemento(f"{url_usuarios}/admin/doctores", cabeceras)
    centro = primer_elemento(f"{url_usuarios}/admin/centros", cabeceras)
    paciente = primer_elemento(
        f"{url_usuarios}/admin/pacientes", cabeceras, {"estado": "ACTIVO"}
    )

    manana = datetime.date.today() + datetime.timedelta(days=1)
    fecha = datetime.datetime.combine(manana, datetime.time(10, 0))
    for _ in range(16):  # fins a 8 hores de franges
        cuerpo = {
            "fecha": fecha.strftime("%Y-%m-%dT%H:%M"),
            "motivo": "Revisión general (carga inicial)",
            "id_doctor": doctor["id_doctor"],
            "id_centro": centro["id_centro"],
            "id_paciente": paciente["id_paciente"],
        }
        respuesta = requests.post(
            f"{url_citas}/citas", json=cuerpo, headers=cabeceras, timeout=TIMEOUT
        )
        if respuesta.status_code == 201:
            return respuesta.json()
        if respuesta.status_code != 409:
            sys.exit(f"❌ No se pudo crear la cita ({respuesta.status_code}): {respuesta.json()}")
        fecha += datetime.timedelta(minutes=30)
    sys.exit("❌ No se ha encontrado ninguna franja libre para la cita.")


# --- Programa principal ----------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Carga inicial de datos de OdontoCare")
    parser.add_argument("--csv", default=str(CSV_DEFECTO), help="Ruta del fichero CSV")
    parser.add_argument(
        "--usuarios", default=os.environ.get("USUARIOS_URL", "http://localhost:5001"),
        help="URL del servicio de usuarios",
    )
    parser.add_argument(
        "--citas", default=os.environ.get("CITAS_URL", "http://localhost:5002"),
        help="URL del servicio de citas",
    )
    args = parser.parse_args()

    print(f"📄 1. Leyendo y validando {args.csv}")
    filas, incorrectas = leer_csv(args.csv)
    for numero, fila, errores in incorrectas:
        print(f"   ⚠️  Fila {numero} descartada ({fila.get('tipo')}): {'; '.join(errores)}")
    print(f"   {len(filas)} filas correctas, {len(incorrectas)} descartadas.")

    admins = [fila for fila in filas if fila["tipo"] == "admin"]
    if not admins:
        sys.exit("❌ El CSV no contiene ningún usuario admin para hacer login.")

    print(f"\n🔐 2. Login como '{admins[0]['username']}' en {args.usuarios}")
    try:
        token = login(args.usuarios, admins[0]["username"], admins[0]["password"])
    except requests.ConnectionError:
        sys.exit("❌ No se puede conectar con el servicio de usuarios. ¿Está arrancado?")
    cabeceras = {"Authorization": f"Bearer {token}"}
    print("   Token recibido correctamente.")

    print("\n📤 3. Enviando registros uno a uno")
    a_enviar = [fila for fila in filas if fila["tipo"] != "admin"]
    resumen = enviar_registros(args.usuarios, cabeceras, a_enviar)
    print(f"   Resumen: {resumen}")

    print(f"\n📅 4. Creando una cita en {args.citas}")
    try:
        cita = crear_cita(args.usuarios, args.citas, cabeceras)
    except requests.ConnectionError:
        sys.exit("❌ No se puede conectar con el servicio de citas. ¿Está arrancado?")

    print("\n✅ 5. Cita creada:")
    print(json.dumps(cita, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
