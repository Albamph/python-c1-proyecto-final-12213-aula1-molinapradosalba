# Imatge del servei de usuaris d'OdontoCare.
# Segueix el que vam fer a l'ej4e1 (Tema 4 del C1).

# Mateixa versió de Python que fem servir en local, en versió 'slim' (més petita).
FROM python:3.13-slim

# Python: no crear fitxers .pyc i mostrar els logs a l'instant.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primer només el requirements.txt, per aprofitar la memòria cau de Docker.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Després la resta del codi del servei (el .dockerignore exclou tests i bases de dades).
COPY . .

# Usuari sense privilegis (no root) i carpeta per a la base de dades SQLite.
RUN useradd -m -u 1000 odonto \
    && mkdir -p /app/datos \
    && chown -R odonto:odonto /app
USER odonto

EXPOSE 5001

# Docker comprova cada 30 s que el servei respon a /salud.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5001/salud', timeout=4)"

# gunicorn és un servidor apte per a producció (el de Flask és només per desenvolupar).
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "1", "--threads", "4", "--access-logfile", "-", "run:app"]
