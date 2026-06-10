from dateutil import parser as dateparser
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# ============ CATÁLOGOS ESTÁTICOS ============

VENDORS = {
    1: "Creative Mobile Technologies",
    2: "VeriFone Transportation Solutions",
}

PAYMENT_TYPES = {
    1: "Credit card",
    2: "Cash",
    3: "No charge",
    4: "Dispute",
    5: "Unknown",
    6: "Voided trip",
}

RATE_CODES = {
    1: "Standard rate",
    2: "JFK",
    3: "Newark",
    4: "Nassau/Westchester",
    5: "Negotiated fare",
    6: "Group ride",
}


def _safe_float(value, default=0.0):
    """Convierte un valor a float de forma segura."""
    try:
        if value is None or value == "" or value == "None":
            return default
        return float(value)
    except (ValueError, TypeError):
        return default


def _safe_int(value, default=0):
    """Convierte un valor a int de forma segura."""
    try:
        if value is None or value == "" or value == "None":
            return default
        return int(float(value))
    except (ValueError, TypeError):
        return default


def _parse_datetime(value):
    """Parsea una cadena de fecha a datetime de forma segura."""
    if not value or value == "None":
        return None
    try:
        return dateparser.parse(str(value))
    except Exception:
        return None


def _clasificar_franja(hora):
    """Clasifica la hora en franja horaria."""
    if 0 <= hora < 6:
        return "Madrugada"
    elif 6 <= hora < 12:
        return "Mañana"
    elif 12 <= hora < 18:
        return "Tarde"
    else:
        return "Noche"


def _dia_semana_es(dia_num):
    """Convierte número de día de la semana a nombre en español."""
    dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    return dias[dia_num] if 0 <= dia_num <= 6 else "Desconocido"


def transform_records(raw_records):
    """
    Transforma los registros crudos de PocketBase al modelo estrella.
    
    Genera:
        - Dimensiones deduplicadas (tiempo, zona, método pago, proveedor, tarifa)
        - Hechos normalizados con FK a dimensiones
    
    Returns:
        dict: {
            "dim_tiempo": [...],
            "dim_zona": [...],
            "dim_metodo_pago": [...],
            "dim_proveedor": [...],
            "dim_tarifa": [...],
            "fact_viajes": [...]
        }
    """
    logger.info(f"ETL Transformer: Procesando {len(raw_records)} registros...")

    # ============ ACUMULADORES DE DIMENSIONES ============
    dim_tiempo_map = {}      # key: "YYYY-MM-DD HH" -> doc
    dim_zona_set = set()     # IDs de zonas ya procesadas
    dim_zona_list = []
    dim_metodo_pago_map = {} # payment_type_id -> doc
    dim_proveedor_map = {}   # vendor_id -> doc
    dim_tarifa_map = {}      # rate_code_id -> doc
    fact_viajes = []

    errores = 0

    for i, record in enumerate(raw_records):
        try:
            # ============ PARSEAR FECHAS ============
            pickup_dt = _parse_datetime(
                record.get("tpep_pickup_datetime") or record.get("pickup_datetime")
            )
            dropoff_dt = _parse_datetime(
                record.get("tpep_dropoff_datetime") or record.get("dropoff_datetime")
            )

            if not pickup_dt:
                errores += 1
                continue

            # ============ DIM_TIEMPO ============
            hora = pickup_dt.hour
            tiempo_key = pickup_dt.strftime("%Y-%m-%d %H")
            if tiempo_key not in dim_tiempo_map:
                dim_tiempo_map[tiempo_key] = {
                    "_id": len(dim_tiempo_map) + 1,
                    "fecha": pickup_dt.strftime("%Y-%m-%d"),
                    "hora": hora,
                    "dia_semana": _dia_semana_es(pickup_dt.weekday()),
                    "dia_semana_num": pickup_dt.weekday(),
                    "mes": pickup_dt.month,
                    "anio": pickup_dt.year,
                    "franja_horaria": _clasificar_franja(hora),
                }
            dim_tiempo_id = dim_tiempo_map[tiempo_key]["_id"]

            # ============ DIM_ZONA (PICKUP) ============
            pickup_loc = _safe_int(
                record.get("PULocationID") or record.get("pickup_location_id"), 0
            )
            if pickup_loc and pickup_loc not in dim_zona_set:
                dim_zona_set.add(pickup_loc)
                dim_zona_list.append({
                    "_id": pickup_loc,
                    "location_id": pickup_loc,
                    "borough": "NYC",
                    "zone_name": f"Zone {pickup_loc}",
                    "service_zone": "Yellow Zone",
                })

            # ============ DIM_ZONA (DROPOFF) ============
            dropoff_loc = _safe_int(
                record.get("DOLocationID") or record.get("dropoff_location_id"), 0
            )
            if dropoff_loc and dropoff_loc not in dim_zona_set:
                dim_zona_set.add(dropoff_loc)
                dim_zona_list.append({
                    "_id": dropoff_loc,
                    "location_id": dropoff_loc,
                    "borough": "NYC",
                    "zone_name": f"Zone {dropoff_loc}",
                    "service_zone": "Yellow Zone",
                })

            # ============ DIM_METODO_PAGO ============
            pago_id = _safe_int(
                record.get("payment_type") or record.get("payment_type_id"), 0
            )
            if pago_id and pago_id not in dim_metodo_pago_map:
                dim_metodo_pago_map[pago_id] = {
                    "_id": pago_id,
                    "payment_type_id": pago_id,
                    "payment_type": PAYMENT_TYPES.get(pago_id, f"Tipo {pago_id}"),
                }

            # ============ DIM_PROVEEDOR ============
            vendor_id = _safe_int(
                record.get("VendorID") or record.get("vendor_id"), 0
            )
            if vendor_id and vendor_id not in dim_proveedor_map:
                dim_proveedor_map[vendor_id] = {
                    "_id": vendor_id,
                    "vendor_id": vendor_id,
                    "vendor_name": VENDORS.get(vendor_id, f"Vendor {vendor_id}"),
                }

            # ============ DIM_TARIFA ============
            rate_code = _safe_int(
                record.get("RatecodeID") or record.get("rate_code"), 1
            )
            if rate_code and rate_code not in dim_tarifa_map:
                dim_tarifa_map[rate_code] = {
                    "_id": rate_code,
                    "rate_code_id": rate_code,
                    "rate_code_name": RATE_CODES.get(rate_code, f"Rate {rate_code}"),
                }

            # ============ CALCULAR CAMPOS DERIVADOS ============
            tiempo_viaje_min = 0
            if pickup_dt and dropoff_dt:
                diff = (dropoff_dt - pickup_dt).total_seconds()
                tiempo_viaje_min = round(max(diff / 60, 0), 2)

            fare = _safe_float(record.get("fare_amount"))
            extra = _safe_float(record.get("extra"))
            mta_tax = _safe_float(record.get("mta_tax"))
            tip = _safe_float(record.get("tip_amount"))
            tolls = _safe_float(record.get("tolls_amount"))
            improvement = _safe_float(record.get("improvement_surcharge"))
            congestion = _safe_float(record.get("congestion_surcharge"))
            total = _safe_float(record.get("total_amount"))

            # Recalcular total si viene en 0
            if total == 0:
                total = round(fare + extra + mta_tax + tip + tolls + improvement + congestion, 2)

            # ============ FACT_VIAJES ============
            fact_viajes.append({
                "trip_id_origen": record.get("id", f"rec_{i}"),
                "pickup_datetime": pickup_dt.isoformat() if pickup_dt else None,
                "dropoff_datetime": dropoff_dt.isoformat() if dropoff_dt else None,
                "passenger_count": _safe_int(record.get("passenger_count"), 1),
                "trip_distance": _safe_float(record.get("trip_distance")),
                "fare_amount": fare,
                "extra": extra,
                "mta_tax": mta_tax,
                "tip_amount": tip,
                "tolls_amount": tolls,
                "improvement_surcharge": improvement,
                "congestion_surcharge": congestion,
                "total_amount": total,
                "tarifa_base": fare,
                "total_pagado": total,
                "tiempo_viaje_min": tiempo_viaje_min,
                "estado": "COMPLETED",
                "dim_tiempo_id": dim_tiempo_id,
                "dim_zona_pickup_id": pickup_loc,
                "dim_zona_dropoff_id": dropoff_loc,
                "dim_metodo_pago_id": pago_id,
                "dim_proveedor_id": vendor_id,
                "dim_tarifa_id": rate_code,
            })

        except Exception as e:
            logger.warning(f"  Error procesando registro {i}: {e}")
            errores += 1

    result = {
        "dim_tiempo": list(dim_tiempo_map.values()),
        "dim_zona": dim_zona_list,
        "dim_metodo_pago": list(dim_metodo_pago_map.values()),
        "dim_proveedor": list(dim_proveedor_map.values()),
        "dim_tarifa": list(dim_tarifa_map.values()),
        "fact_viajes": fact_viajes,
    }

    logger.info(
        f"ETL Transformer: Transformación completa.\n"
        f"  dim_tiempo:      {len(result['dim_tiempo'])}\n"
        f"  dim_zona:        {len(result['dim_zona'])}\n"
        f"  dim_metodo_pago: {len(result['dim_metodo_pago'])}\n"
        f"  dim_proveedor:   {len(result['dim_proveedor'])}\n"
        f"  dim_tarifa:      {len(result['dim_tarifa'])}\n"
        f"  fact_viajes:     {len(result['fact_viajes'])}\n"
        f"  errores:         {errores}"
    )

    return result
