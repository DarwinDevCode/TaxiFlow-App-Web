import os

class Config:
    """Configuración centralizada de TaxiFlow"""

    # ============ FLASK ============
    SECRET_KEY = os.environ.get("SECRET_KEY", "taxiflow-secret-key-dev-2026")
    DEBUG = os.environ.get("DEBUG", "True").lower() == "true"

    # ============ MONGODB ============
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB = os.environ.get("MONGO_DB", "yellow_taxi_dw")

    # ============ POCKETBASE ============
    PB_URL = os.environ.get("PB_URL", "http://127.0.0.1:8090")
    PB_ADMIN_EMAIL = os.environ.get("PB_ADMIN_EMAIL", "djsanchezvera6@gmail.com")
    PB_ADMIN_PASSWORD = os.environ.get("PB_ADMIN_PASSWORD", "Familiasanchez192025@#")
    PB_COLLECTION = os.environ.get("PB_COLLECTION", "taxi_dataset_v2")
    PB_PER_PAGE = int(os.environ.get("PB_PER_PAGE", "500"))
