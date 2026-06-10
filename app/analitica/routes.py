from flask import Blueprint, jsonify
from app.auth.decorators import require_permission
from app.analitica.service import AnaliticaService
import traceback
import logging

logger = logging.getLogger(__name__)

analitica_bp = Blueprint("analitica", __name__)

@analitica_bp.route("/api/analitica/zonas", methods=["GET"])
@require_permission("VIEW_STATISTICS")
def get_zonas():
    try:
        data = AnaliticaService.get_top_zonas()
        return jsonify({"success": True, "data": data}), 200
    except Exception as e:
        logger.error(f"Error en Analitica Zonas: {traceback.format_exc()}")
        return jsonify({"success": False, "error": f"Error interno: {str(e)}"}), 500

@analitica_bp.route("/api/analitica/horarios", methods=["GET"])
@require_permission("VIEW_STATISTICS")
def get_horarios():
    try:
        data = AnaliticaService.get_horarios_trafico()
        return jsonify({"success": True, "data": data}), 200
    except Exception as e:
        logger.error(f"Error en Analitica Horarios: {traceback.format_exc()}")
        return jsonify({"success": False, "error": f"Error interno: {str(e)}"}), 500

@analitica_bp.route("/api/analitica/kpis", methods=["GET"])
@require_permission("VIEW_STATISTICS")
def get_kpis():
    try:
        data = AnaliticaService.get_kpis()
        return jsonify({"success": True, "data": data}), 200
    except Exception as e:
        logger.error(f"Error en Analitica KPIs: {traceback.format_exc()}")
        return jsonify({"success": False, "error": f"Error interno: {str(e)}"}), 500
