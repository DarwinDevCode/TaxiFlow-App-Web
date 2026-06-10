from flask import Blueprint, jsonify, request
from app.auth.decorators import require_permission
from app.pagos.service import PagosService
import logging

logger = logging.getLogger(__name__)

pagos_bp = Blueprint("pagos", __name__)

@pagos_bp.route("/api/pagos", methods=["GET"])
@require_permission("VIEW_PAYMENTS")
def get_pagos():
    """CU08: Consultar pagos"""
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
        
        filters = {}
        if "metodo_pago_id" in request.args:
            filters["metodo_pago_id"] = request.args.get("metodo_pago_id")
            
        result = PagosService.get_pagos(page, per_page, filters)
        return jsonify({"success": True, **result}), 200
        
    except Exception as e:
        import traceback
        logger.error(f"Error en GET /api/pagos: {traceback.format_exc()}")
        return jsonify({"success": False, "error": f"Error interno del servidor: {str(e)}"}), 500

@pagos_bp.route("/api/pagos/<viaje_id>/procesar", methods=["POST"])
@require_permission("MANAGE_PAYMENTS")
def procesar_pago(viaje_id):
    """CU06: Procesar pago"""
    try:
        data = request.get_json()
        metodo_pago_id = data.get("metodo_pago_id", 1)
        tip_amount = data.get("tip_amount", 0.0)
        
        PagosService.procesar_pago(viaje_id, metodo_pago_id, tip_amount)
        return jsonify({"success": True, "message": "Pago procesado exitosamente"}), 200
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error en POST /api/pagos/procesar: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500

@pagos_bp.route("/api/pagos/<viaje_id>/recibo", methods=["GET"])
@require_permission("VIEW_PAYMENTS")
def generar_recibo(viaje_id):
    """CU07: Generar recibo"""
    try:
        recibo = PagosService.generar_recibo(viaje_id)
        return jsonify({"success": True, "recibo": recibo}), 200
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 404
    except Exception as e:
        logger.error(f"Error en GET /api/pagos/recibo: {e}")
        return jsonify({"success": False, "error": "Error interno"}), 500
