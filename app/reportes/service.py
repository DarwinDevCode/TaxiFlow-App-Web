import csv
import io
from app.extensions import get_db

class ReportesService:
    
    @staticmethod
    def get_ingresos_reporte(start_date=None, end_date=None):
        """Genera un reporte tabular de ingresos por fecha."""
        db = get_db()
        
        match_stage = {"estado": {"$in": ["COMPLETED", "PAGADO"]}}
        
        if start_date or end_date:
            fecha_filter = {}
            if start_date:
                fecha_filter["$gte"] = f"{start_date}T00:00:00"
            if end_date:
                fecha_filter["$lte"] = f"{end_date}T23:59:59"
            match_stage["pickup_datetime"] = fecha_filter
            
        pipeline = [
            {"$match": match_stage},
            # Primera agrupación por dim_tiempo_id (extremadamente rápido por usar índice y evitar joins)
            {"$group": {
                "_id": "$dim_tiempo_id",
                "total_viajes": {"$sum": 1},
                "ingresos_base": {"$sum": "$fare_amount"},
                "propinas": {"$sum": "$tip_amount"},
                "impuestos": {"$sum": {"$add": ["$mta_tax", "$tolls_amount", "$extra"]}},
                "total_ingresos": {"$sum": "$total_amount"}
            }},
            # Lookup solo sobre las agrupaciones resultantes (drásticamente menos documentos)
            {"$lookup": {
                "from": "dim_tiempo",
                "localField": "_id",
                "foreignField": "_id",
                "as": "tiempo"
            }},
            {"$unwind": "$tiempo"},
            # Segunda agrupación definitiva por "fecha" (día)
            {"$group": {
                "_id": "$tiempo.fecha",
                "total_viajes": {"$sum": "$total_viajes"},
                "ingresos_base": {"$sum": "$ingresos_base"},
                "propinas": {"$sum": "$propinas"},
                "impuestos": {"$sum": "$impuestos"},
                "total_ingresos": {"$sum": "$total_ingresos"}
            }},
            {"$sort": {"_id": -1}}
        ]
        
        res = list(db.fact_viajes.aggregate(pipeline))
        
        reporte = []
        for r in res:
            reporte.append({
                "fecha": r["_id"],
                "total_viajes": r["total_viajes"],
                "ingresos_base": round(r["ingresos_base"], 2),
                "propinas": round(r["propinas"], 2),
                "impuestos": round(r["impuestos"], 2),
                "total_ingresos": round(r["total_ingresos"], 2)
            })
            
        return reporte

    @staticmethod
    def generar_csv_ingresos(start_date=None, end_date=None):
        """Exporta el reporte de ingresos a formato CSV."""
        data = ReportesService.get_ingresos_reporte(start_date, end_date)
        
        output = io.StringIO()
        writer = csv.writer(output, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
        
        # Escribir cabeceras
        writer.writerow(["Fecha", "Total Viajes", "Ingresos Base ($)", "Propinas ($)", "Impuestos y Peajes ($)", "Total Bruto ($)"])
        
        # Escribir filas
        for row in data:
            writer.writerow([
                row["fecha"],
                row["total_viajes"],
                row["ingresos_base"],
                row["propinas"],
                row["impuestos"],
                row["total_ingresos"]
            ])
            
        return output.getvalue()
