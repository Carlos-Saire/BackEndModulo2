# Punto de entrada de la aplicación.
# Acá se configura Flask, la base de datos (Neon), Cloudinary,
# las migraciones y se registran las rutas.
import os
from dotenv import load_dotenv
from flask import Flask
from flask_migrate import Migrate
from flask_restful import Api

load_dotenv()

from db import db
from utils.cloudinary_service import init_cloudinary


def get_database_url() -> str:
    url = os.getenv("DATABASE_URL", "sqlite:///dev.db")
    # Algunos proveedores entregan "postgres://", SQLAlchemy 2 exige "postgresql://"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = get_database_url()
# Neon suspende la base cuando está inactiva: pre_ping reconecta si la conexión murió
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True, "pool_recycle": 300}
# Límite de 6 MB por request (las imágenes se validan a 5 MB)
app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

db.init_app(app)
migrate = Migrate(app, db)
api = Api(app)
init_cloudinary()

# Importa todos los modelos para que Flask-Migrate los detecte,
# sin depender de que algún resource los importe.
import models  # noqa: F401

from router import register_routes

register_routes(api)

if __name__ == "__main__":
    app.run(debug=os.getenv("DEBUG", "False").lower() == "true")
