from app.extensions import get_db
import math
from bson import ObjectId
from datetime import datetime

class PagosService:
    
    @staticmethod
    def get_pagos(page=1, per_page=20, filters=None):
        """CU08: Consultar pagos. Similar a viajes pero centrado en montos."""
        db = get_db()
        if not filters:
            filters = {}

        match_stage = {"estado": {"$in": ["COMPLETED", "PAGADO"]}} # Solo viajes completados o pagados
        
        if filters.get("metodo_pago_id"):
            match_stage["dim_metodo_pago_id"] = int(filters["metodo_pago_id"])

        pipeline = [{"$match": match_stage}]

        count_pipeline = pipeline + [{"$count": "total"}]
        total_res = list(db.fact_viajes.aggregate(count_pipeline))
        total = total_res[0]["total"] if total_res else 0
        total_pages = math.ceil(total / per_page)

        pipeline.extend([
            {"$sort": {"pickup_datetime": -1}},
            {"$skip": (page - 1) * per_page},
            {"$limit": per_page},
            {"$lookup": {
                "from": "dim_metodo_pago",
                "localField": "dim_metodo_pago_id",
                "foreignField": "payment_type_id",
                "as": "metodo_pago"
            }}
        ])

        pagos_cursor = db.fact_viajes.aggregate(pipeline)
        
        pagos = []
        for p in pagos_cursor:
            p["_id"] = str(p["_id"])
            p["metodo_pago_nombre"] = p["metodo_pago"][0]["payment_type"] if p.get("metodo_pago") else "Desconocido"
            
            if "metodo_pago" in p:
                del p["metodo_pago"]
            
            # Solo devolver campos relevantes para pagos
            pagos.append({
                "_id": p["_id"],
                "fecha": p.get("pickup_datetime"),
                "tarifa_base": p.get("fare_amount", 0),
                "propinas": p.get("tip_amount", 0),
                "impuestos_peajes": round(p.get("mta_tax", 0) + p.get("tolls_amount", 0) + p.get("extra", 0), 2),
                "total_amount": p.get("total_amount", 0),
                "metodo_pago": p["metodo_pago_nombre"],
                "estado_pago": p.get("estado_pago", "PENDIENTE")
            })

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "data": pagos
        }

    @staticmethod
    def procesar_pago(viaje_id, metodo_pago_id, tip_amount):
        """CU06: Procesar pago, actualizando método y propina."""
        db = get_db()
        
        viaje = db.fact_viajes.find_one({"_id": ObjectId(viaje_id)})
        if not viaje:
            raise ValueError("Viaje no encontrado")
            
        if viaje.get("estado_pago") == "PAGADO":
            raise ValueError("El viaje ya ha sido pagado")

        # Recalcular totales
        tarifa_base = float(viaje.get("fare_amount", 0))
        impuestos = float(viaje.get("mta_tax", 0) + viaje.get("tolls_amount", 0) + viaje.get("extra", 0) + viaje.get("improvement_surcharge", 0))
        nueva_propina = float(tip_amount)
        nuevo_total = round(tarifa_base + impuestos + nueva_propina, 2)
        
        res = db.fact_viajes.update_one(
            {"_id": ObjectId(viaje_id)},
            {"$set": {
                "dim_metodo_pago_id": int(metodo_pago_id),
                "tip_amount": nueva_propina,
                "total_amount": nuevo_total,
                "estado_pago": "PAGADO",
                "fecha_pago": datetime.now().isoformat()
            }}
        )
        return True

    @staticmethod
    def generar_recibo(viaje_id):
        """CU07: Generar recibo."""
        db = get_db()
        pipeline = [
            {"$match": {"_id": ObjectId(viaje_id)}},
            {"$lookup": {
                "from": "dim_metodo_pago",
                "localField": "dim_metodo_pago_id",
                "foreignField": "payment_type_id",
                "as": "metodo_pago"
            }}
        ]
        
        res = list(db.fact_viajes.aggregate(pipeline))
        if not res:
            raise ValueError("Viaje no encontrado")
            
        viaje = res[0]
        metodo = viaje["metodo_pago"][0]["payment_type"] if viaje.get("metodo_pago") else "Desconocido"
        
        recibo = {
            "recibo_id": f"REC-{str(viaje['_id'])[-6:].upper()}",
            "fecha_emision": datetime.now().isoformat(),
            "viaje_fecha": viaje.get("pickup_datetime"),
            "desglose": {
                "tarifa_base": viaje.get("fare_amount", 0),
                "extras_impuestos": round(viaje.get("mta_tax", 0) + viaje.get("tolls_amount", 0) + viaje.get("extra", 0), 2),
                "propina": viaje.get("tip_amount", 0)
            },
            "total_pagado": viaje.get("total_amount", 0),
            "metodo_pago": metodo,
            "estado": viaje.get("estado_pago", "PENDIENTE")
        }
        
        return recibo
