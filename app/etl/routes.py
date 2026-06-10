from flask import Blueprint, jsonify, current_app
from app.extensions import get_db, get_pb_config
from app.etl.extractor import extract_from_pocketbase
from app.etl.transformer import transform_records
from app.etl.loader import load_to_mongodb
import logging

logger = logging.getLogger(__name__)

etl_bp = Blueprint("etl", __name__)


@etl_bp.route("/api/etl/run", methods=["POST"])
def run_etl():
    """
    Ejecuta el pipeline ETL completo:
    1. Extract: PocketBase -> registros crudos
    2. Transform: crudos -> modelo estrella
    3. Load: modelo estrella -> MongoDB
    """
    try:
        logger.info("=" * 60)
        logger.info("PIPELINE ETL INICIADO")
        logger.info("=" * 60)

        # ============ 1. EXTRACT ============
        pb_config = get_pb_config()
        raw_records = extract_from_pocketbase(pb_config)

        if not raw_records:
            return jsonify({
                "success": False,
                "error": "No se extrajeron registros de PocketBase."
            }), 400

        # ============ 2. TRANSFORM ============
        transformed_data = transform_records(raw_records)

        # ============ 3. LOAD ============
        db = get_db()
        counters = load_to_mongodb(db, transformed_data)

        logger.info("=" * 60)
        logger.info("PIPELINE ETL COMPLETADO EXITOSAMENTE")
        logger.info("=" * 60)

        return jsonify({
            "success": True,
            "message": "Pipeline ETL ejecutado correctamente.",
            "registros_extraidos": len(raw_records),
            "carga": counters
        }), 200

    except Exception as e:
        logger.error(f"ETL Pipeline Error: {str(e)}", exc_info=True)
        return jsonify({
            "success": False,
            "error": f"Error en el pipeline ETL: {str(e)}"
        }), 500
