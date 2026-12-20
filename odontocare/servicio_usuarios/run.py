"""
Punt d'entrada del servei d'usuaris.

- Dins de Docker l'arrenca gunicorn (servidor de producció): "run:app".
- En local, per fer proves: python run.py  (escolta al port 5001)
"""

import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port)
