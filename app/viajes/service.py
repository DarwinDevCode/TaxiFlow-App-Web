from app.extensions import get_db
import math
from bson import ObjectId
from datetime import datetime

class ViajesService:
    
    @staticmethod
    def get_viajes(page=1, per_page=20, filters=None):
        db = get_db()
        if not filters:
            filters = {}

        match_stage = {}
        
        # Filtros básicos
        if filters.get("estado"):
            match_stage["estado"] = filters["estado"]
        if filters.get("proveedor_id"):
            match_stage["dim_proveedor_id"] = int(filters["proveedor_id"])
        if filters.get("metodo_pago_id"):
            match_stage["dim_metodo_pago_id"] = int(filters["metodo_pago_id"])
        
        # Rango de fechas
        if filters.get("fecha_inicio") or filters.get("fecha_fin"):
            date_filter = {}
            if filters.get("fecha_inicio"):
                date_filter["$gte"] = filters["fecha_inicio"]
            if filters.get("fecha_fin"):
                date_filter["$lte"] = filters["fecha_fin"]
            match_stage["pickup_datetime"] = date_filter

        pipeline = []
        if match_stage:
            pipeline.append({"$match": match_stage})

        # Count total documents matching the filter
        count_pipeline = pipeline + [{"$count": "total"}]
        total_res = list(db.fact_viajes.aggregate(count_pipeline))
        total = total_res[0]["total"] if total_res else 0
        total_pages = math.ceil(total / per_page)

        # Pagination & Lookups
        pipeline.extend([
            {"$sort": {"pickup_datetime": -1}},
            {"$skip": (page - 1) * per_page},
            {"$limit": per_page},
            
            # Joins
            {"$lookup": {
                "from": "dim_zona",
                "localField": "dim_zona_pickup_id",
                "foreignField": "location_id",
                "as": "pickup_zona"
            }},
            {"$lookup": {
                "from": "dim_zona",
                "localField": "dim_zona_dropoff_id",
                "foreignField": "location_id",
                "as": "dropoff_zona"
            }},
            {"$lookup": {
                "from": "dim_metodo_pago",
                "localField": "dim_metodo_pago_id",
                "foreignField": "payment_type_id",
                "as": "metodo_pago"
            }},
            {"$lookup": {
                "from": "dim_proveedor",
                "localField": "dim_proveedor_id",
                "foreignField": "vendor_id",
                "as": "proveedor"
            }},
            {"$lookup": {
                "from": "dim_tiempo",
                "localField": "dim_tiempo_id",
                "foreignField": "_id",
                "as": "tiempo"
            }}
        ])

        viajes_cursor = db.fact_viajes.aggregate(pipeline)
        
        # Limpiar salida (Desempaquetar arrays del lookup y parsear ObjectIds)
        viajes = []
        for v in viajes_cursor:
            v["_id"] = str(v["_id"])
            v["pickup_zona_nombre"] = v["pickup_zona"][0]["zone_name"] if v.get("pickup_zona") else "Desconocida"
            v["dropoff_zona_nombre"] = v["dropoff_zona"][0]["zone_name"] if v.get("dropoff_zona") else "Desconocida"
            v["metodo_pago_nombre"] = v["metodo_pago"][0]["payment_type"] if v.get("metodo_pago") else "Desconocido"
            v["proveedor_nombre"] = v["proveedor"][0]["vendor_name"] if v.get("proveedor") else "Desconocido"
            v["franja_horaria"] = v["tiempo"][0]["franja_horaria"] if v.get("tiempo") else "Desconocida"
            
            # Eliminar arrays crudos
            for key in ["pickup_zona", "dropoff_zona", "metodo_pago", "proveedor", "tiempo"]:
                if key in v:
                    del v[key]
            
            viajes.append(v)

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "data": viajes
        }

    @staticmethod
    def create_viaje(data):
        db = get_db()
        
        # Validaciones mínimas
        if not data.get("pickup_datetime") or not data.get("dim_zona_pickup_id"):
            raise ValueError("Faltan campos obligatorios")
            
        nuevo_viaje = {
            "trip_id_origen": f"manual_{datetime.now().timestamp()}",
            "pickup_datetime": data.get("pickup_datetime"),
            "dropoff_datetime": data.get("dropoff_datetime"),
            "passenger_count": int(data.get("passenger_count", 1)),
            "trip_distance": float(data.get("trip_distance", 0.0)),
            "fare_amount": float(data.get("fare_amount", 0.0)),
            "total_amount": float(data.get("total_amount", 0.0)),
            "estado": "COMPLETED",
            "dim_zona_pickup_id": int(data.get("dim_zona_pickup_id", 0)),
            "dim_zona_dropoff_id": int(data.get("dim_zona_dropoff_id", 0)),
            "dim_metodo_pago_id": int(data.get("dim_metodo_pago_id", 1)),
            "dim_proveedor_id": int(data.get("dim_proveedor_id", 1)),
            "dim_tarifa_id": int(data.get("dim_tarifa_id", 1))
        }
        
        res = db.fact_viajes.insert_one(nuevo_viaje)
        return str(res.inserted_id)

    @staticmethod
    def update_estado(viaje_id, nuevo_estado):
        db = get_db()
        if nuevo_estado not in ["COMPLETED", "CANCELLED", "IN_PROGRESS"]:
            raise ValueError("Estado no válido")
            
        res = db.fact_viajes.update_one(
            {"_id": ObjectId(viaje_id)},
            {"$set": {"estado": nuevo_estado}}
        )
        if res.matched_count == 0:
            raise ValueError("Viaje no encontrado")
        return True

    @staticmethod
    def cancel_viaje(viaje_id, motivo):
        db = get_db()
        res = db.fact_viajes.update_one(
            {"_id": ObjectId(viaje_id)},
            {"$set": {
                "estado": "CANCELLED", 
                "motivo_cancelacion": motivo,
                "fecha_cancelacion": datetime.now().isoformat()
            }}
        )
        if res.matched_count == 0:
            raise ValueError("Viaje no encontrado")
        return True
