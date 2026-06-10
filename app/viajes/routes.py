from flask import Blueprint, jsonify, request
from app.auth.decorators import require_permission
from app.viajes.service import ViajesService
import logging

logger = logging.getLogger(__name__)

viajes_bp = Blueprint("viajes", __name__)

@viajes_bp.route("/api/viajes", methods=["GET"])
@require_permission("VIEW_TRIPS")
def get_viajes():
    """CU02 y CU05: Consultar y filtrar viajes"""
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))
        
        # Filtros
        filters = {}
        if "estado" in request.args:
            filters["estado"] = request.args.get("estado")
        if "proveedor" in request.args:
            filters["proveedor_id"] = request.args.get("proveedor")
        if "fecha_inicio" in request.args:
            filters["fecha_inicio"] = request.args.get("fecha_inicio")
        if "fecha_fin" in request.args:
            filters["fecha_fin"] = request.args.get("fecha_fin")
            
        result = ViajesService.get_viajes(page, per_page, filters)
        return jsonify({"success": True, **result}), 200
        
    except Exception as e:
        logger.error(f"Error en GET /api/viajes: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500

@viajes_bp.route("/api/viajes", methods=["POST"])
@require_permission("CREATE_TRIP")
def create_viaje():
    """CU01: Registrar viaje manual"""
    try:
        data = request.get_json()
        viaje_id = ViajesService.create_viaje(data)
        return jsonify({"success": True, "message": "Viaje creado exitosamente", "id": viaje_id}), 201
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error en POST /api/viajes: {e}")
        return jsonify({"success": False, "error": "Error interno del servidor"}), 500

@viajes_bp.route("/api/viajes/<viaje_id>/estado", methods=["PATCH"])
@require_permission("EDIT_TRIP")
def update_estado(viaje_id):
    """CU03: Actualizar estado de viaje"""
    try:
        data = request.get_json()
        nuevo_estado = data.get("estado")
        ViajesService.update_estado(viaje_id, nuevo_estado)
        return jsonify({"success": True, "message": "Estado actualizado"}), 200
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error en PATCH /api/viajes/estado: {e}")
        return jsonify({"success": False, "error": "Error interno"}), 500

@viajes_bp.route("/api/viajes/<viaje_id>/cancelar", methods=["POST"])
@require_permission("EDIT_TRIP")
def cancel_viaje(viaje_id):
    """CU04: Cancelar viaje"""
    try:
        data = request.get_json()
        motivo = data.get("motivo", "No especificado")
        ViajesService.cancel_viaje(viaje_id, motivo)
        return jsonify({"success": True, "message": "Viaje cancelado"}), 200
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception as e:
        logger.error(f"Error en POST /api/viajes/cancelar: {e}")
        return jsonify({"success": False, "error": "Error interno"}), 500
