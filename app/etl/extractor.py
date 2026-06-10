import requests
import logging

logger = logging.getLogger(__name__)


def extract_from_pocketbase(pb_config):
    """
    Extrae todos los registros de la colección taxi_dataset_v2 desde PocketBase.
    Autentica como admin y pagina los resultados.
    
    Args:
        pb_config: dict con url, admin_email, admin_password, collection, per_page
    
    Returns:
        list: Lista completa de registros crudos del dataset.
    """
    base_url = pb_config["url"]
    collection = pb_config["collection"]
    per_page = pb_config["per_page"]

    # ============ 1. AUTENTICACIÓN ADMIN ============
    logger.info("ETL Extractor: Autenticando contra PocketBase...")

    auth_url = f"{base_url}/api/collections/_superusers/auth-with-password"
    auth_payload = {
        "identity": pb_config["admin_email"],
        "password": pb_config["admin_password"]
    }

    auth_response = requests.post(auth_url, json=auth_payload)
    if auth_response.status_code != 200:
        error_msg = f"Error de autenticación PocketBase (_superusers): {auth_response.status_code} - {auth_response.text}"
        logger.error(error_msg)
        raise Exception(error_msg)

    token = auth_response.json().get("token")
    logger.info("ETL Extractor: Autenticación exitosa.")

    # ============ 2. EXTRACCIÓN PAGINADA ============
    headers = {"Authorization": f"Bearer {token}"}
    all_records = []
    page = 1
    total_pages = 1  # Se actualizará con la primera respuesta

    logger.info(f"ETL Extractor: Iniciando extracción de '{collection}' (perPage={per_page})...")

    while page <= total_pages:
        list_url = f"{base_url}/api/collections/{collection}/records?perPage={per_page}&page={page}"
        response = requests.get(list_url, headers=headers)

        if response.status_code != 200:
            error_msg = f"Error extrayendo página {page}: {response.status_code} - {response.text}"
            logger.error(error_msg)
            raise Exception(error_msg)

        data = response.json()
        records = data.get("items", [])
        total_pages = data.get("totalPages", 1)
        total_items = data.get("totalItems", 0)

        all_records.extend(records)
        logger.info(f"  Página {page}/{total_pages} — {len(records)} registros (acumulado: {len(all_records)}/{total_items})")
        page += 1

    logger.info(f"ETL Extractor: Extracción completa. Total: {len(all_records)} registros.")
    return all_records
