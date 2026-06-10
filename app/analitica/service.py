from app.extensions import get_db

class AnaliticaService:
    
    @staticmethod
    def get_top_zonas(limit=10):
        """CU11: Analizar zonas con mayor demanda."""
        db = get_db()
        
        # Pipeline para zonas de origen (pickup)
        pickup_pipeline = [
            {"$group": {
                "_id": "$dim_zona_pickup_id",
                "cantidad_viajes": {"$sum": 1},
                "ingresos_generados": {"$sum": "$total_amount"}
            }},
            {"$sort": {"cantidad_viajes": -1}},
            {"$limit": limit},
            {"$lookup": {
                "from": "dim_zona",
                "localField": "_id",
                "foreignField": "location_id",
                "as": "zona"
            }}
        ]
        
        # Pipeline para zonas de destino (dropoff)
        dropoff_pipeline = [
            {"$group": {
                "_id": "$dim_zona_dropoff_id",
                "cantidad_viajes": {"$sum": 1}
            }},
            {"$sort": {"cantidad_viajes": -1}},
            {"$limit": limit},
            {"$lookup": {
                "from": "dim_zona",
                "localField": "_id",
                "foreignField": "location_id",
                "as": "zona"
            }}
        ]
        
        pickups = list(db.fact_viajes.aggregate(pickup_pipeline))
        dropoffs = list(db.fact_viajes.aggregate(dropoff_pipeline))
        
        # Formatear salida
        def _format_zona(cursor):
            result = []
            for item in cursor:
                nombre = item["zona"][0]["zone_name"] if item.get("zona") else f"Zona {item['_id']}"
                result.append({
                    "zona_id": item["_id"],
                    "zona_nombre": nombre,
                    "cantidad_viajes": item["cantidad_viajes"],
                    "ingresos": item.get("ingresos_generados", 0)
                })
            return result
            
        return {
            "top_origen": _format_zona(pickups),
            "top_destino": _format_zona(dropoffs)
        }

    @staticmethod
    def get_horarios_trafico():
        """CU12: Analizar horarios con mayor tráfico."""
        db = get_db()
        
        pipeline = [
            {"$lookup": {
                "from": "dim_tiempo",
                "localField": "dim_tiempo_id",
                "foreignField": "_id",
                "as": "tiempo"
            }},
            {"$unwind": "$tiempo"},
            {"$group": {
                "_id": "$tiempo.franja_horaria",
                "viajes": {"$sum": 1},
                "ingresos": {"$sum": "$total_amount"}
            }},
            {"$sort": {"viajes": -1}}
        ]
        
        res = list(db.fact_viajes.aggregate(pipeline))
        
        return [{
            "franja": r["_id"],
            "cantidad_viajes": r["viajes"],
            "ingresos": r["ingresos"]
        } for r in res]

    @staticmethod
    def get_kpis():
        """CU13/CU15: Generar estadísticas e indicadores operativos globales."""
        db = get_db()
        
        pipeline = [
            {"$group": {
                "_id": None,
                "total_viajes": {"$sum": 1},
                "total_ingresos": {"$sum": "$total_amount"},
                "promedio_tarifa": {"$avg": "$fare_amount"},
                "promedio_distancia": {"$avg": "$trip_distance"},
                "viajes_completados": {
                    "$sum": {"$cond": [{"$eq": ["$estado", "COMPLETED"]}, 1, 0]}
                },
                "viajes_cancelados": {
                    "$sum": {"$cond": [{"$eq": ["$estado", "CANCELLED"]}, 1, 0]}
                }
            }}
        ]
        
        res = list(db.fact_viajes.aggregate(pipeline))
        
        if not res:
            return {
                "total_viajes": 0, "total_ingresos": 0, 
                "promedio_tarifa": 0, "promedio_distancia": 0,
                "tasa_completados": 0
            }
            
        kpis = res[0]
        total = kpis["total_viajes"]
        tasa_completados = round((kpis["viajes_completados"] / total * 100), 2) if total > 0 else 0
        
        return {
            "total_viajes": total,
            "total_ingresos": round(kpis["total_ingresos"], 2),
            "promedio_tarifa": round(kpis["promedio_tarifa"], 2),
            "promedio_distancia_millas": round(kpis["promedio_distancia"], 2),
            "tasa_completados_pct": tasa_completados,
            "cancelados": kpis["viajes_cancelados"]
        }
