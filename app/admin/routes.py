from flask import Blueprint, jsonify, request
from app.auth.decorators import require_permission
from app.extensions import get_db
import traceback
import logging

logger = logging.getLogger(__name__)
admin_bp = Blueprint("admin", __name__)


# ======== ZONAS ========
@admin_bp.route("/api/admin/zonas", methods=["GET"])
@require_permission("VIEW_TRIPS")
def get_zonas():
    try:
        db = get_db()
        zonas = list(db.dim_zona.find({}, {"_id": 0}).sort("location_id", 1))
        return jsonify({"success": True, "data": zonas}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/zonas", methods=["POST"])
@require_permission("VIEW_TRIPS")
def create_zona():
    try:
        db = get_db()
        data = request.get_json()
        last = db.dim_zona.find_one(sort=[("location_id", -1)])
        new_id = (last["location_id"] + 1) if last else 1
        doc = {
            "_id": new_id,
            "location_id": new_id,
            "zone_name": data.get("zone_name", "Nueva Zona"),
            "borough": data.get("borough", "NYC"),
            "service_zone": data.get("service_zone", "Yellow Zone"),
        }
        db.dim_zona.insert_one(doc)
        return jsonify({"success": True, "id": new_id}), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/zonas/<int:zona_id>", methods=["DELETE"])
@require_permission("VIEW_TRIPS")
def delete_zona(zona_id):
    try:
        db = get_db()
        db.dim_zona.delete_one({"location_id": zona_id})
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ======== MÉTODOS DE PAGO ========
@admin_bp.route("/api/admin/metodos-pago", methods=["GET"])
@require_permission("VIEW_TRIPS")
def get_metodos_pago():
    try:
        db = get_db()
        items = list(db.dim_metodo_pago.find({}, {"_id": 0}).sort("payment_type_id", 1))
        return jsonify({"success": True, "data": items}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/metodos-pago", methods=["POST"])
@require_permission("VIEW_TRIPS")
def create_metodo_pago():
    try:
        db = get_db()
        data = request.get_json()
        last = db.dim_metodo_pago.find_one(sort=[("payment_type_id", -1)])
        new_id = (last["payment_type_id"] + 1) if last else 1
        doc = {
            "_id": new_id,
            "payment_type_id": new_id,
            "payment_type": data.get("payment_type", "Nuevo Método"),
        }
        db.dim_metodo_pago.insert_one(doc)
        return jsonify({"success": True, "id": new_id}), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/metodos-pago/<int:metodo_id>", methods=["DELETE"])
@require_permission("VIEW_TRIPS")
def delete_metodo_pago(metodo_id):
    try:
        db = get_db()
        db.dim_metodo_pago.delete_one({"payment_type_id": metodo_id})
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ======== PROVEEDORES ========
@admin_bp.route("/api/admin/proveedores", methods=["GET"])
@require_permission("VIEW_TRIPS")
def get_proveedores():
    try:
        db = get_db()
        items = list(db.dim_proveedor.find({}, {"_id": 0}).sort("vendor_id", 1))
        return jsonify({"success": True, "data": items}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/proveedores", methods=["POST"])
@require_permission("VIEW_TRIPS")
def create_proveedor():
    try:
        db = get_db()
        data = request.get_json()
        last = db.dim_proveedor.find_one(sort=[("vendor_id", -1)])
        new_id = (last["vendor_id"] + 1) if last else 1
        doc = {
            "_id": new_id,
            "vendor_id": new_id,
            "vendor_name": data.get("vendor_name", "Nuevo Proveedor"),
        }
        db.dim_proveedor.insert_one(doc)
        return jsonify({"success": True, "id": new_id}), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/proveedores/<int:vendor_id>", methods=["DELETE"])
@require_permission("VIEW_TRIPS")
def delete_proveedor(vendor_id):
    try:
        db = get_db()
        db.dim_proveedor.delete_one({"vendor_id": vendor_id})
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ======== TARIFAS ========
@admin_bp.route("/api/admin/tarifas", methods=["GET"])
@require_permission("VIEW_TRIPS")
def get_tarifas():
    try:
        db = get_db()
        items = list(db.dim_tarifa.find({}, {"_id": 0}).sort("rate_code_id", 1))
        return jsonify({"success": True, "data": items}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/tarifas", methods=["POST"])
@require_permission("VIEW_TRIPS")
def create_tarifa():
    try:
        db = get_db()
        data = request.get_json()
        last = db.dim_tarifa.find_one(sort=[("rate_code_id", -1)])
        new_id = (last["rate_code_id"] + 1) if last else 1
        doc = {
            "_id": new_id,
            "rate_code_id": new_id,
            "rate_code_name": data.get("rate_code_name", "Nueva Tarifa"),
        }
        db.dim_tarifa.insert_one(doc)
        return jsonify({"success": True, "id": new_id}), 201
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@admin_bp.route("/api/admin/tarifas/<int:tarifa_id>", methods=["DELETE"])
@require_permission("MANAGE_CONFIG")
def delete_tarifa(tarifa_id):
    try:
        db = get_db()
        db.dim_tarifa.delete_one({"rate_code_id": tarifa_id})
        return jsonify({"success": True}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ======== Endpoint público para poblar selectores del form de Viajes ========
@admin_bp.route("/api/admin/catalogos", methods=["GET"])
@require_permission("VIEW_TRIPS")
def get_catalogos():
    """Devuelve zonas, metodos de pago, proveedores y tarifas para los selects."""
    try:
        db = get_db()
        zonas = list(db.dim_zona.find({}, {"_id": 0, "location_id": 1, "zone_name": 1}).sort("zone_name", 1))
        metodos = list(db.dim_metodo_pago.find({}, {"_id": 0, "payment_type_id": 1, "payment_type": 1}))
        proveedores = list(db.dim_proveedor.find({}, {"_id": 0, "vendor_id": 1, "vendor_name": 1}))
        tarifas = list(db.dim_tarifa.find({}, {"_id": 0, "rate_code_id": 1, "rate_code_name": 1}))
        return jsonify({"success": True, "zonas": zonas, "metodos_pago": metodos, "proveedores": proveedores, "tarifas": tarifas}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
