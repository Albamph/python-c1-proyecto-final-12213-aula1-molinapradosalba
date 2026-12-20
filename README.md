# OdontoCare — Projecte final Python C1

**Alumna:** Alba Molina-Prados Hinojosa · **Usuari de GitHub:** Albamph
**Aula:** 12.213 - Python C1 - Aula 1 · Escola de Programació (UOC)

Backend per a una xarxa de clíniques dentals que gestiona **pacients, doctors, centres i cites**. Està format per **dos microserveis** Flask independents, cadascun amb la seva base de dades SQLite i el seu contenidor Docker, que només es comuniquen per **REST**. Tot l'accés està protegit amb **tokens JWT**.

> L'enunciat original és als PDF de l'arrel del repositori (`Exercici Final - Python C1 - 20252-CAT.pdf` i la versió en castellà).

---

## Índex

1. [Arquitectura](#1-arquitectura)
2. [Estructura del repositori](#2-estructura-del-repositori)
3. [Com executar-ho](#3-com-executar-ho)
4. [Usuaris i rols](#4-usuaris-i-rols)
5. [Endpoints](#5-endpoints)
6. [Regles de negoci de les cites](#6-regles-de-negoci-de-les-cites)
7. [Proves](#7-proves)
8. [Decisions de disseny i relació amb els apunts](#8-decisions-de-disseny-i-relació-amb-els-apunts)
9. [Vídeo](#9-vídeo)

---

## 1. Arquitectura

```mermaid
flowchart LR
    C["Client<br/>carga_inicial.py<br/>pruebas_endpoints.py"]
    CSV[("data/datos.csv")]
    subgraph Docker["Docker Compose · xarxa odontocare-red"]
        U["servicio-usuarios :5001<br/>auth_bp + admin_bp"]
        DBU[("usuarios.db")]
        CI["servicio-citas :5002<br/>citas_bp"]
        DBC[("citas.db")]
    end
    CSV -->|llegeix i valida| C
    C -->|"POST /auth/login<br/>POST /admin/..."| U
    C -->|"POST/GET/PUT /citas"| CI
    CI -->|"GET /admin/doctores/&lt;id&gt;<br/>GET /admin/centros/&lt;id&gt;<br/>GET /admin/pacientes/&lt;id&gt;"| U
    U --- DBU
    CI --- DBC
```

| Microservei | Responsabilitat | Base de dades | Port |
|---|---|---|---|
| **servicio-usuarios** | Login i tokens (`auth_bp`), altes i consultes de usuaris, doctors, pacients i centres (`admin_bp`) | `usuarios.db` (Usuario, Paciente, Doctor, Centro) | 5001 |
| **servicio-citas** | Agendar, llistar, cancel·lar, reprogramar i eliminar cites (`citas_bp`) | `citas.db` (Cita) | 5002 |

**Com es comuniquen**
- El servei de cites **no pot llegir** la base de dades d'usuaris. Abans de guardar una cita, pregunta per REST (`requests`) si el doctor, el centre i el pacient existeixen i si el pacient és actiu.
- Per fer aquestes consultes, el servei de cites s'identifica amb un **token intern** de rol `servicio` (dura 2 minuts).
- Els dos serveis comparteixen la clau `JWT_SECRET`. Així, el servei de cites pot **verificar** els tokens que genera el servei d'usuaris sense haver-li de preguntar a cada petició. El rol i l'`id_doctor` o l'`id_paciente` ja viatgen dins del token.
- Si el servei d'usuaris no respon, el de cites contesta **503** en JSON, en lloc de fallar.

---

## 2. Estructura del repositori

```
├── data/
│   ├── datos.csv                  # dades fictícies per a la càrrega inicial
│   └── datos_con_errores.csv      # CSV amb errors per demostrar la validació
├── odontocare/
│   ├── docker-compose.yml         # engega els dos microserveis
│   ├── .env.example               # plantilla de variables d'entorn (secrets)
│   ├── servicio_usuarios/
│   │   ├── Dockerfile · .dockerignore · requirements.txt · run.py
│   │   ├── app/
│   │   │   ├── __init__.py        # create_app(): blueprints, errors JSON, admin inicial
│   │   │   ├── config.py          # configuració per variables d'entorn
│   │   │   ├── extensiones.py     # objecte db (Flask-SQLAlchemy)
│   │   │   ├── modelos.py         # Usuario, Paciente, Doctor, Centro
│   │   │   ├── seguridad.py       # JWT + decorador @requiere_rol
│   │   │   ├── servicios.py       # lògica d'altes (individuals i massives)
│   │   │   ├── utilidades.py      # errors JSON, validació, paginació
│   │   │   └── rutas/
│   │   │       ├── auth.py        # auth_bp
│   │   │       └── admin.py       # admin_bp
│   │   └── tests/                 # 21 tests (pytest + flask.testing)
│   ├── servicio_citas/
│   │   ├── Dockerfile · .dockerignore · requirements.txt · run.py
│   │   ├── app/
│   │   │   ├── __init__.py · config.py · extensiones.py · utilidades.py
│   │   │   ├── modelos.py         # Cita
│   │   │   ├── seguridad.py       # verificació de JWT + @requiere_rol
│   │   │   ├── cliente_usuarios.py# crides REST al servei d'usuaris
│   │   │   └── rutas/citas.py     # citas_bp
│   │   └── tests/                 # 20 tests (simulen el servei d'usuaris amb "responses")
│   ├── cliente/
│   │   ├── carga_inicial.py       # client: login + càrrega del CSV + crea una cita
│   │   ├── pruebas_endpoints.py   # 50 proves d'integració + genera la documentació
│   │   └── requirements.txt
│   └── docs/
│       ├── pruebas_endpoints.md   # documentació de cada endpoint provat (generada)
│       └── guion_video.md         # guió del vídeo de 5 minuts
├── video/                         # vídeo explicatiu
├── requirements.txt               # tot el necessari per treballar en local
└── setup.cfg                      # configuració de flake8 (PEP 8)
```

---

## 3. Com executar-ho

### Opció A — Amb Docker (recomanada)

Cal tenir **Docker Desktop** engegat. Des de la carpeta `odontocare`:

```bash
cd odontocare
docker compose up --build -d     # construeix les imatges i engega els dos serveis
docker compose ps                # tots dos han de sortir "running" (usuarios: "healthy")
```

Comprovació ràpida: http://localhost:5001/salud i http://localhost:5002/salud

**Càrrega inicial** (en una altra terminal, amb Python 3.13):

```bash
python -m pip install -r cliente/requirements.txt
python cliente/carga_inicial.py
```

Per aturar-ho: `docker compose down` (les dades es conserven als volums). Per començar de zero: `docker compose down -v`.

**Secrets:** per defecte es fan servir valors de desenvolupament. Per canviar-los, copia `.env.example` com a `.env` i edita'l. El `.env` no es puja a GitHub.

### Opció B — En local, sense Docker

```bash
python -m pip install -r requirements.txt

# Terminal 1
cd odontocare/servicio_usuarios
python run.py                    # http://localhost:5001

# Terminal 2
cd odontocare/servicio_citas
python run.py                    # http://localhost:5002

# Terminal 3
cd odontocare
python cliente/carga_inicial.py
```

### Què fa `carga_inicial.py`

1. Llegeix `data/datos.csv` i **valida cada fila** (tipus, camps obligatoris, telèfon, estat). Les files incorrectes es descarten i s'indica el número de fila i el motiu. Es pot provar amb `--csv ../data/datos_con_errores.csv`.
2. Fa **login** amb l'usuari `admin` del CSV.
3. Envia els registres **un per un** (`/admin/usuario`, `/admin/centros`, `/admin/doctores`, `/admin/pacientes`). El servidor no rep mai el CSV.
4. Crea una **cita** per a l'endemà a les 10:00. Si aquella hora ja està ocupada, prova la franja següent de 30 minuts.
5. **Imprimeix el JSON** de la cita creada.

Es pot executar més d'una vegada: els registres que ja existeixen es detecten (409) i no es dupliquen.

---

## 4. Usuaris i rols

| Rol | Què pot fer |
|---|---|
| `admin` | Tot: altes, consultes, modificacions i eliminacions; agendar cites; filtrar cites per doctor, centre, data, estat o pacient |
| `secretaria` | Consultar doctors, pacients i centres; llistar cites **filtrant per data**; cancel·lar i reprogramar cites |
| `medico` | Consultar doctors i centres; veure **només les seves** cites (filtres: data i estat) |
| `paciente` | Consultar doctors i centres; **agendar cites per a si mateix**; veure només les seves cites |
| `servicio` | Rol intern del servei de cites: només consulta doctors, pacients i centres |

**Usuaris del CSV (dades fictícies):**

| Rol | Usuari | Contrasenya |
|---|---|---|
| admin | `admin` | `Admin1234!` |
| secretaria | `secretaria.marta` | `Secretaria2027` |
| medico | `dra.puig` | `DoctoraPuig2027` |
| paciente | `pac.garcia` | `PacientGarcia1` |

---

## 5. Endpoints

Totes les respostes són **JSON**, també els errors, amb aquest format:

```json
{"error": true, "codigo": 404, "mensaje": "La cita 99 no existe."}
```

Les rutes protegides necessiten la capçalera `Authorization: Bearer <token>`.

### Servei d'usuaris (`http://localhost:5001`)

| Mètode | Ruta | Rols | Descripció |
|---|---|---|---|
| GET | `/salud` | públic | Estat del servei |
| POST | `/auth/login` | públic | Retorna el token JWT |
| POST | `/auth/registro` | admin | Registra un usuari autoritzat (admin/secretaria) |
| GET | `/auth/perfil` | tots | Dades de l'usuari del token |
| POST | `/admin/usuario` | admin | Crea usuari `admin` o `secretaria` |
| POST | `/admin/doctores` | admin | Crea doctor + usuari `medico` |
| POST | `/admin/pacientes` | admin | Crea pacient + usuari `paciente` |
| POST | `/admin/centros` | admin | Crea centre mèdic |
| GET | `/admin/usuarios[/<id>]` | admin | Llista (filtre `rol`) o consulta per ID |
| GET | `/admin/doctores[/<id>]` | tots + servicio | Llista (filtre `especialidad`) o per ID |
| GET | `/admin/pacientes[/<id>]` | admin, secretaria, servicio | Llista (filtre `estado`) o per ID |
| GET | `/admin/centros[/<id>]` | tots + servicio | Llista o per ID |
| PUT | `/admin/<doctores\|pacientes\|centros>/<id>` | admin | Modifica camps |
| DELETE | `/admin/<doctores\|pacientes\|centros>/<id>` | admin | Elimina el registre (i el seu usuari) |

Els `POST` d'`/admin` accepten **un objecte** (alta individual) o **una llista** (càrrega massiva en JSON). La càrrega massiva és de **"tot o res"**: si un registre és incorrecte, no se'n guarda cap i es retorna la posició de cada error.

### Servei de cites (`http://localhost:5002`)

| Mètode | Ruta | Rols | Descripció |
|---|---|---|---|
| GET | `/salud` | públic | Estat del servei |
| POST | `/citas` | admin, paciente | Agendar una cita |
| GET | `/citas` | tots | Llistar cites amb filtres segons el rol |
| GET | `/citas/<id>` | tots (metge i pacient, només les seves) | Consultar una cita |
| PUT | `/citas/<id>` | secretaria, admin | **Cancel·lar** la cita |
| PATCH | `/citas/<id>` | secretaria, admin | Reprogramar data i/o motiu |
| DELETE | `/citas/<id>` | admin | Eliminar la cita |

Exemple de cos per a `POST /citas`:

```json
{"fecha": "2027-01-15T10:30", "motivo": "Revisión", "id_doctor": 1, "id_centro": 1, "id_paciente": 2}
```

**Paginació:** totes les llistes accepten `?pagina=1&por_pagina=10` (màxim 100) i retornen:

```json
{"elementos": [...], "paginacion": {"pagina": 1, "por_pagina": 10, "total": 23, "paginas": 3}}
```

---

## 6. Regles de negoci de les cites

En agendar (`POST /citas`) es comprova, en aquest ordre:

1. El format de les dades: `fecha` amb format `AAAA-MM-DDTHH:MM` i futura, `motivo` de 3 a 255 caràcters, i identificadors enters → **400**
2. Un pacient només pot demanar cita **per a si mateix** → **403**
3. **El doctor existeix** (consulta REST) → **404**
4. **El centre existeix** (consulta REST) → **404**
5. **El pacient existeix** (REST) → **404**, i **està ACTIU** → **409**
6. **El doctor no té una altra cita a la mateixa data i hora** (doble reserva) → **409**
7. El pacient tampoc no té una altra cita a la mateixa hora → **409**

Les cites **cancel·lades no compten** per a la doble reserva: si se'n cancel·la una, aquella hora queda lliure.

En cancel·lar (`PUT /citas/<id>`): la cita ha d'existir (**404**) i no pot estar ja cancel·lada (**409**). L'estat passa a `Cancelada`.

---

## 7. Proves

### Tests unitaris (pytest + `flask.testing`)

```bash
python -m pip install -r requirements.txt
cd odontocare/servicio_usuarios && python -m pytest -v    # 21 tests
cd ../servicio_citas && python -m pytest -v               # 20 tests
```

Els tests del servei de cites **simulen** el servei d'usuaris amb la llibreria `responses`. Així es pot provar també què passa si l'altre servei està caigut.

### Proves d'integració (amb els serveis engegats)

```bash
cd odontocare
python cliente/carga_inicial.py
python cliente/pruebas_endpoints.py --markdown docs/pruebas_endpoints.md
```

Fa **50 peticions reals** als dos microserveis: casos correctes, errors de validació, permisos per rol, doble reserva, pacient inactiu, cancel·lacions, etc. Per a cada prova comprova el codi HTTP esperat.

La documentació que genera, **[docs/pruebas_endpoints.md](odontocare/docs/pruebas_endpoints.md)**, inclou per a cada prova l'**endpoint complet** i el **JSON d'entrada**, tal com demana l'enunciat, i també la resposta obtinguda.

### Estil de codi

```bash
flake8      # des de l'arrel: comprova PEP 8 (configuració a setup.cfg)
```

---

## 8. Decisions de disseny i relació amb els apunts

| Decisió | Per què | Apunts |
|---|---|---|
| API REST amb recursos, verbs i codis d'estat coherents (200, 201, 400, 401, 403, 404, 409, 503) | Que el client sàpiga què ha passat només amb el codi | Tema 1b (codis HTTP), Tema 2a (serveis RESTful) |
| Blueprints `auth_bp`, `admin_bp` i `citas_bp` + `create_app()` | Codi modular, sense tot en un sol fitxer | Tema 2f (modularitat i Blueprints) |
| Tots els errors en JSON (`errorhandler`) | L'enunciat demana JSON també en els errors | Tema 2d (control d'errors a Flask) |
| Validació de cada camp i rebuig de camps desconeguts | No guardar mai dades incorrectes | Tema 2e (dades de la petició) |
| SQLAlchemy amb models i relacions 1 a 1 (Usuario–Doctor, Usuario–Paciente) | Persistència amb ORM | Temes 3a i 3b (bases de dades i SQLAlchemy) |
| JWT amb `sub`, `rol`, `iat`, `exp` i decorador `@requiere_rol` | 401 si falla l'autenticació, 403 si falla l'autorització | Tema 3c (tokens i autorització); Tema 3c del B2 (decoradors) |
| Contrasenyes amb hash (werkzeug) i mateix missatge si falla l'usuari o la contrasenya | Seguretat: no guardar contrasenyes i no revelar quins usuaris existeixen | Tema 3c |
| Clau secreta i configuració per variables d'entorn (`.env`) | No posar secrets al codi | Tema 3b |
| Client amb `requests` i `timeout` | Consumir l'API com un client extern | Tema 1c (client d'API) |
| Dos microserveis amb BD pròpia que es parlen per REST | Independència i responsabilitat única | Tema 4a (microserveis i contenidors) |
| Dockerfile amb `python:3.13-slim`, `requirements.txt` primer (memòria cau), usuari **no root** i `HEALTHCHECK` | Imatges petites, ràpides de reconstruir i més segures | Temes 4b, 4c i 4e; ej4e1 |
| `docker-compose.yml` amb xarxa, volums i `depends_on: service_healthy` | Engegar-ho tot amb una ordre i en l'ordre correcte | Tema 4d/4e |
| Tests amb `flask.testing` i `responses` | Provar cada servei per separat | Tema 6b del B1 (depuració); Tema 4 del B2 (TDD) |

### Lliçons aplicades del projecte final del B2

Al B2 la professora va assenyalar tres punts de millora. En aquest projecte s'han tingut en compte així:

1. **Preparació de les dades** → el client valida el CSV abans d'enviar-lo, i l'API torna a validar cada camp. La càrrega massiva és de "tot o res" i indica la posició de cada error.
2. **Mètriques per avaluar** → aquí no hi ha models, però sí resultats que es poden mesurar: **41 tests unitaris** i **50 proves d'integració** amb el codi HTTP esperat per a cada cas, documentades a `docs/pruebas_endpoints.md`.
3. **Dependències** → un `requirements.txt` **per a cada servei i per al client**, amb **versions fixades**, imatges Docker amb la mateixa versió de Python (3.13) i un `requirements.txt` a l'arrel per treballar en local. Així el projecte s'executa igual en qualsevol ordinador.

### Limitacions conegudes

- SQLite va bé per a aquest projecte, però amb molts usuaris alhora caldria una base de dades com PostgreSQL (un contenidor més).
- Si s'elimina un doctor, un pacient o un centre, les seves cites es conserven al servei de cites com a historial. El servei d'usuaris no pot esborrar-les perquè no té accés a aquella base de dades.
- Els tokens no es poden revocar abans que caduquin (60 minuts per defecte).

---

## 9. Vídeo

El vídeo explicatiu (màxim 5 minuts) és a la carpeta [`video/`](video/). El guió és a [`odontocare/docs/guion_video.md`](odontocare/docs/guion_video.md).
