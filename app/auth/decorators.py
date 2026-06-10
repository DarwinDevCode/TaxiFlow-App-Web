from functools import wraps
from flask import request, jsonify, g
import requests
import logging
from app.extensions import get_pb_config

logger = logging.getLogger(__name__)

def require_permission(required_permission):
    """
    Decorador para endpoints de Flask que verifica si el usuario actual
    tiene el permiso requerido validando su token contra PocketBase.
    """
    def decorator(f):
        @wraps(f)
        def wrapped(*args, **kwargs):
            # 1. Obtener token del header Authorization
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return jsonify({"error": "Token de autenticación faltante o inválido"}), 401
            
            token = auth_header.split(' ')[1]
            pb_config = get_pb_config()
            base_url = pb_config["url"]

            # 2. Validar token contra PocketBase
            refresh_url = f"{base_url}/api/collections/users/auth-refresh"
            headers = {"Authorization": f"Bearer {token}"}
            
            try:
                response = requests.post(refresh_url, headers=headers)
                if response.status_code != 200:
                    return jsonify({"error": "Sesión expirada o inválida"}), 401
                
                auth_data = response.json()
                user = auth_data.get("record")
                
                # Inyectar usuario en 'g' para uso posterior en la request
                g.current_user = user
                
                # 3. Obtener rol y permisos del usuario
                role_id = user.get("role")
                if not role_id:
                    return jsonify({"error": "El usuario no tiene un rol asignado"}), 403

                # Obtener la asignación de permisos para este rol
                perms_url = f"{base_url}/api/collections/role_permissions/records?filter=(role='{role_id}')&expand=permission"
                
                # Nos autenticamos como Admin para consultar las tablas de roles y permisos
                # Alternativamente, si configuras API rules en PocketBase, la request con el token del usuario podría bastar.
                # Aquí usamos el admin para garantizar el acceso al modelo RBAC.
                admin_auth_url = f"{base_url}/api/collections/_superusers/auth-with-password"
                admin_payload = {
                    "identity": pb_config["admin_email"],
                    "password": pb_config["admin_password"]
                }
                admin_res = requests.post(admin_auth_url, json=admin_payload)
                if admin_res.status_code != 200:
                    logger.error(f"PB Superuser Auth Failed: {admin_res.text}")
                    return jsonify({"error": f"Error autenticando superusuario PB: {admin_res.text}"}), 500
                    
                admin_token = admin_res.json().get("token")
                
                admin_headers = {"Authorization": f"Bearer {admin_token}"}
                perms_res = requests.get(perms_url, headers=admin_headers)
                
                if perms_res.status_code == 200:
                    perms_data = perms_res.json()
                    user_permissions = []
                    
                    for item in perms_data.get("items", []):
                        if "expand" in item and "permission" in item["expand"]:
                            perm_name = item["expand"]["permission"]["permission_name"]
                            user_permissions.append(perm_name)
                    
                    # Guardamos los permisos en 'g'
                    g.user_permissions = user_permissions

                    # 4. Verificar el permiso
                    if required_permission not in user_permissions:
                        logger.warning(f"Acceso denegado: Usuario {user.get('email', 'Desconocido')} intentó acceder a {request.path} (Requiere: {required_permission})")
                        return jsonify({"error": f"Acceso denegado. Se requiere el permiso: {required_permission}"}), 403
                else:
                    logger.error(f"Error consultando permisos: {perms_res.text}")
                    return jsonify({"error": "Error interno verificando permisos"}), 500

            except Exception as e:
                import traceback
                logger.error(f"Error validando RBAC: {traceback.format_exc()}")
                return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500

            return f(*args, **kwargs)
        return wrapped
    return decorator

def login_required(f):
    """Decorador simple para validar que hay sesión activa (cualquier permiso)."""
    @wraps(f)
    def wrapped(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"error": "Token de autenticación faltante o inválido"}), 401
        
        token = auth_header.split(' ')[1]
        pb_config = get_pb_config()
        refresh_url = f"{pb_config['url']}/api/collections/users/auth-refresh"
        
        try:
            response = requests.post(refresh_url, headers={"Authorization": f"Bearer {token}"})
            if response.status_code != 200:
                return jsonify({"error": "Sesión expirada o inválida"}), 401
            
            g.current_user = response.json().get("record")
            
        except Exception as e:
            logger.error(f"Error validando autenticación: {str(e)}")
            return jsonify({"error": "Error interno del servidor"}), 500
            
        return f(*args, **kwargs)
    return wrapped
