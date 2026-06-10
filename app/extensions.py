from pymongo import MongoClient
import logging

logger = logging.getLogger(__name__)

# ============ CLIENTES GLOBALES ============
mongo_client = None
db = None


def init_extensions(app):
    """Inicializa conexiones a MongoDB."""
    global mongo_client, db

    mongo_uri = app.config["MONGO_URI"]
    mongo_db_name = app.config["MONGO_DB"]

    try:
        mongo_client = MongoClient(mongo_uri)
        db = mongo_client[mongo_db_name]
        # Ping para verificar conexión
        mongo_client.admin.command("ping")
        logger.info(f"MongoDB conectado: {mongo_uri} -> DB: {mongo_db_name}")
    except Exception as e:
        logger.error(f"Error conectando a MongoDB: {e}")
        raise


def get_db():
    """Retorna la instancia de la base de datos MongoDB."""
    return db


def get_pb_config(app=None):
    """Retorna la configuración de PocketBase desde Flask config."""
    if app:
        return {
            "url": app.config["PB_URL"],
            "admin_email": app.config["PB_ADMIN_EMAIL"],
            "admin_password": app.config["PB_ADMIN_PASSWORD"],
            "collection": app.config["PB_COLLECTION"],
            "per_page": app.config["PB_PER_PAGE"],
        }
    from flask import current_app
    return {
        "url": current_app.config["PB_URL"],
        "admin_email": current_app.config["PB_ADMIN_EMAIL"],
        "admin_password": current_app.config["PB_ADMIN_PASSWORD"],
        "collection": current_app.config["PB_COLLECTION"],
        "per_page": current_app.config["PB_PER_PAGE"],
    }
