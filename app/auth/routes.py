from flask import Blueprint, jsonify, request, render_template
import requests
import logging
from app.extensions import get_pb_config

logger = logging.getLogger(__name__)
auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET"])
def login_page():
    """Renderiza la página de login."""
    return render_template("login.html")

@auth_bp.route("/api/auth/login", methods=["POST"])
def api_login():
    """
    Endpoint para autenticar un usuario contra PocketBase.
    Recibe JSON: {"username": "...", "password": "..."}
    """
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"success": False, "error": "Credenciales incompletas"}), 400

    pb_config = get_pb_config()
    base_url = pb_config["url"]

    login_url = f"{base_url}/api/collections/users/auth-with-password"
    payload = {
        "identity": username,
        "password": password
    }

    try:
        response = requests.post(login_url, json=payload)
        
        if response.status_code == 200:
            auth_data = response.json()
            user_record = auth_data.get("record")
            token = auth_data.get("token")
            
            logger.info(f"Login exitoso para usuario: {username}")
            
            # Obtener el rol del usuario si lo tiene asignado
            role_name = "Sin Rol"
            if user_record.get("role"):
                # Autenticación admin para leer roles
                admin_res = requests.post(f"{base_url}/api/collections/_superusers/auth-with-password", json={
                    "identity": pb_config["admin_email"],
                    "password": pb_config["admin_password"]
                })
                admin_token = admin_res.json().get("token")
                
                role_res = requests.get(
                    f"{base_url}/api/collections/roles/records/{user_record['role']}",
                    headers={"Authorization": f"Bearer {admin_token}"}
                )
                if role_res.status_code == 200:
                    role_name = role_res.json().get("role_name", "Desconocido")
            
            return jsonify({
                "success": True,
                "token": token,
                "user": {
                    "id": user_record.get("id"),
                    "username": user_record.get("username"),
                    "email": user_record.get("email"),
                    "role_name": role_name
                }
            }), 200
        else:
            logger.warning(f"Intento de login fallido para: {username}")
            return jsonify({"success": False, "error": "Credenciales inválidas"}), 401

    except Exception as e:
        logger.error(f"Error en login: {str(e)}")
        return jsonify({"success": False, "error": "Error interno de servidor"}), 500

@auth_bp.route("/api/auth/me", methods=["GET"])
def api_me():
    """
    Verifica el token actual contra PocketBase y retorna la info del usuario.
    """
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"success": False, "error": "No autenticado"}), 401
    
    token = auth_header.split(' ')[1]
    pb_config = get_pb_config()
    
    try:
        refresh_url = f"{pb_config['url']}/api/collections/users/auth-refresh"
        response = requests.post(refresh_url, headers={"Authorization": f"Bearer {token}"})
        
        if response.status_code == 200:
            return jsonify({"success": True, "user": response.json().get("record")}), 200
        else:
            return jsonify({"success": False, "error": "Token inválido"}), 401
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500
