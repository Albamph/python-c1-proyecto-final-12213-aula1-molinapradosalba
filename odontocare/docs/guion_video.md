# Guió del vídeo (màxim 5 minuts)

Objectiu: mostrar el sistema funcionant **des de la inicialització fins a la creació d'una cita**, i destacar la **comunicació REST entre els dos microserveis**.

**Preparació abans de gravar**
- Docker Desktop obert i sense contenidors d'OdontoCare engegats (`docker compose down -v`, per començar de zero).
- Dues finestres de PowerShell a la carpeta `odontocare`, i el navegador obert.
- Lletra de la terminal ben gran (Ctrl + roda del ratolí).
- Per gravar: **Win + Alt + R** (barra de jocs de Windows) o OBS Studio.

| Temps | Què es mostra | Què dir (idea) |
|---|---|---|
| 0:00 – 0:30 | El README: el diagrama d'arquitectura | "OdontoCare té dos microserveis: usuaris i cites. Cadascun té la seva base de dades i el seu contenidor, i només es comuniquen per REST amb tokens JWT." |
| 0:30 – 1:15 | `docker compose up --build -d` i després `docker compose ps` | "Amb una sola ordre es construeixen les dues imatges i s'engeguen. El servei de cites espera que el d'usuaris estigui sa (healthcheck)." |
| 1:15 – 1:35 | Navegador: `localhost:5001/salud` i `localhost:5002/salud`. Després `localhost:5002/citas` sense token → error 401 en JSON | "Els dos serveis responen. Sense token no es pot entrar, i fins i tot els errors són en JSON." |
| 1:35 – 2:45 | `python cliente/carga_inicial.py` | "El client llegeix el CSV, el valida, fa login amb l'admin, envia els registres un a un i crea una cita. Aquí hi ha el JSON de la cita: fixeu-vos en el bloc *detalle*. El nom del doctor, del pacient i del centre els ha obtingut el servei de cites **preguntant per REST** al servei d'usuaris." |
| 2:45 – 3:15 | `docker compose logs servicio-usuarios` (les últimes línies) | "Als logs del servei d'usuaris es veuen les peticions `GET /admin/doctores/1`, `/centros/1` i `/pacientes/1` que ha fet el servei de cites. Aquesta és la comunicació entre microserveis." |
| 3:15 – 4:30 | `python cliente/pruebas_endpoints.py` | "Aquest script fa 50 proves reals. Per exemple: la doble reserva dona 409, un pacient inactiu no pot tenir cita, el metge només veu les seves cites, la secretaria només filtra per data i, en cancel·lar dues vegades, dona 409. Totes surten correctes." |
| 4:30 – 5:00 | `docs/pruebas_endpoints.md` a GitHub i el final del README | "Totes les proves queden documentades amb l'endpoint i el JSON d'entrada. A més, hi ha 41 tests unitaris i un requirements.txt amb versions fixades per a cada servei." |

**Consell:** si et passes de temps, escurça la part de les proves d'integració (mostra només el final, amb "50 de 50").

**Pujar el vídeo**
- Desa'l com a `video/odontocare_demo.mp4`.
- GitHub no accepta fitxers de **més de 100 MB** (i des del web, de més de 25 MB). Si n'ocupa més, redueix la resolució a 1280×720 en exportar-lo.
- `git add video/odontocare_demo.mp4`, `git commit -m "Vídeo explicatiu"` i `git push`.
