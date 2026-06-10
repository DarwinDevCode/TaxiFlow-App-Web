import logging

logger = logging.getLogger(__name__)


def load_to_mongodb(db, transformed_data):
    """
    Carga los datos transformados en MongoDB (modelo estrella).
    Limpia colecciones existentes y recarga con datos frescos.
    Crea índices para optimizar queries analíticas.
    
    Args:
        db: Instancia de la base de datos MongoDB (yellow_taxi_dw)
        transformed_data: dict con dim_* y fact_viajes
    
    Returns:
        dict: Contadores de registros insertados por colección.
    """
    logger.info("ETL Loader: Iniciando carga en MongoDB...")
    counters = {}

    # ============ 1. LIMPIAR COLECCIONES EXISTENTES ============
    collections = [
        "dim_tiempo", "dim_zona", "dim_metodo_pago",
        "dim_proveedor", "dim_tarifa", "fact_viajes"
    ]
    for col_name in collections:
        db[col_name].drop()
        logger.info(f"  Colección '{col_name}' limpiada.")

    # ============ 2. INSERTAR DIMENSIONES ============
    for dim_name in ["dim_tiempo", "dim_zona", "dim_metodo_pago", "dim_proveedor", "dim_tarifa"]:
        docs = transformed_data.get(dim_name, [])
        if docs:
            result = db[dim_name].insert_many(docs)
            counters[dim_name] = len(result.inserted_ids)
            logger.info(f"  {dim_name}: {counters[dim_name]} documentos insertados.")
        else:
            counters[dim_name] = 0
            logger.warning(f"  {dim_name}: 0 documentos (vacío).")

    # ============ 3. INSERTAR HECHOS ============
    fact_docs = transformed_data.get("fact_viajes", [])
    if fact_docs:
        result = db["fact_viajes"].insert_many(fact_docs)
        counters["fact_viajes"] = len(result.inserted_ids)
        logger.info(f"  fact_viajes: {counters['fact_viajes']} documentos insertados.")
    else:
        counters["fact_viajes"] = 0
        logger.warning("  fact_viajes: 0 documentos (vacío).")

    # ============ 4. CREAR ÍNDICES ============
    logger.info("ETL Loader: Creando índices...")

    db["fact_viajes"].create_index("dim_tiempo_id")
    db["fact_viajes"].create_index("dim_zona_pickup_id")
    db["fact_viajes"].create_index("dim_zona_dropoff_id")
    db["fact_viajes"].create_index("dim_metodo_pago_id")
    db["fact_viajes"].create_index("dim_proveedor_id")
    db["fact_viajes"].create_index("dim_tarifa_id")
    db["fact_viajes"].create_index("pickup_datetime")
    db["fact_viajes"].create_index("total_amount")
    db["fact_viajes"].create_index("estado")

    logger.info("ETL Loader: Índices creados exitosamente.")
    logger.info(f"ETL Loader: Carga completa. Resumen: {counters}")

    return counters
