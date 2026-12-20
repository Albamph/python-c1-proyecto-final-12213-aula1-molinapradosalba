"""
Funcions d'ajuda comunes: respostes d'error en JSON, validació de dades
i paginació. És una còpia independent de la del servei d'usuaris: cada
microservei ha de poder funcionar sol, sense codi compartit.

Lliçó del projecte del B2: preparar bé les dades. Aquí això vol dir no fiar-se
mai del que arriba i validar cada camp abans de guardar-lo a la base de dades.
"""

from flask import current_app, jsonify, request


def respuesta_error(mensaje, codigo, detalles=None):
    """Totes les respostes d'error tenen el mateix format JSON."""
    cuerpo = {"error": True, "codigo": codigo, "mensaje": mensaje}
    if detalles:
        cuerpo["detalles"] = detalles
    return jsonify(cuerpo), codigo


def obtener_json():
    """Llegeix el cos JSON de la petició. Retorna None si no és JSON vàlid."""
    return request.get_json(silent=True)


def validar_datos(datos, esquema, parcial=False):
    """Valida un diccionari segons un esquema senzill.

    esquema = {
        "nombre": {"tipo": str, "max": 120},
        "estado": {"tipo": str, "opciones": ("ACTIVO", "INACTIVO"), "opcional": True},
    }

    - parcial=True → per a actualitzacions (PUT): cap camp és obligatori,
      però els que arriben s'han de validar igualment.
    Retorna un diccionari {camp: missatge_error}. Si està buit, les dades són correctes.
    """
    if not isinstance(datos, dict):
        return {"cuerpo": "Se esperaba un objeto JSON."}

    errores = {}
    for campo, reglas in esquema.items():
        valor = datos.get(campo)

        # Camp absent o buit.
        if valor is None or (isinstance(valor, str) and not valor.strip()):
            if not parcial and not reglas.get("opcional"):
                errores[campo] = "Campo obligatorio."
            continue

        # bool és un subtipus d'int a Python: True no ha de valer com a número.
        if isinstance(valor, bool) or not isinstance(valor, reglas["tipo"]):
            errores[campo] = f"Debe ser de tipo {reglas['tipo'].__name__}."
            continue

        if isinstance(valor, str):
            valor = valor.strip()
            if "max" in reglas and len(valor) > reglas["max"]:
                errores[campo] = f"Máximo {reglas['max']} caracteres."
            elif "min" in reglas and len(valor) < reglas["min"]:
                errores[campo] = f"Mínimo {reglas['min']} caracteres."
            elif "opciones" in reglas and valor not in reglas["opciones"]:
                errores[campo] = f"Valor no permitido. Opciones: {list(reglas['opciones'])}."
            elif reglas.get("solo_digitos") and not valor.replace("+", "", 1).isdigit():
                errores[campo] = "Solo puede contener números (y un '+' inicial)."

    # Camps que no coneixem: avisem perquè l'usuari detecti errors d'escriptura.
    desconocidos = set(datos) - set(esquema)
    if desconocidos:
        errores["campos_desconocidos"] = sorted(desconocidos)

    return errores


def limpiar(datos, esquema):
    """Retorna només els camps de l'esquema, amb els textos sense espais als extrems."""
    resultado = {}
    for campo in esquema:
        if campo in datos and datos[campo] is not None:
            valor = datos[campo]
            resultado[campo] = valor.strip() if isinstance(valor, str) else valor
    return resultado


def leer_paginacion():
    """Llegeix ?pagina=&por_pagina= dels query params, amb límits raonables."""
    config = current_app.config
    try:
        pagina = max(int(request.args.get("pagina", 1)), 1)
        por_pagina = int(request.args.get("por_pagina", config["POR_PAGINA_DEFECTO"]))
    except ValueError:
        return None, None
    por_pagina = min(max(por_pagina, 1), config["POR_PAGINA_MAXIMO"])
    return pagina, por_pagina


def respuesta_paginada(paginacion):
    """Converteix un objecte Pagination de Flask-SQLAlchemy en JSON."""
    return jsonify(
        {
            "elementos": [elemento.to_dict() for elemento in paginacion.items],
            "paginacion": {
                "pagina": paginacion.page,
                "por_pagina": paginacion.per_page,
                "total": paginacion.total,
                "paginas": paginacion.pages,
            },
        }
    )
