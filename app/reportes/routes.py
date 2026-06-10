from flask import Blueprint, jsonify, request, Response
from app.auth.decorators import require_permission
from app.reportes.service import ReportesService
import traceback
import logging

logger = logging.getLogger(__name__)

reportes_bp = Blueprint("reportes", __name__)

@reportes_bp.route("/api/reportes/ingresos", methods=["GET"])
@require_permission("VIEW_REPORTS")
def get_reporte_ingresos():
    """Obtiene el reporte tabular JSON de ingresos."""
    try:
        start_date = request.args.get("start_date")
        end_date = request.args.get("end_date")
        
        data = ReportesService.get_ingresos_reporte(start_date, end_date)
        return jsonify({"success": True, "data": data}), 200
        
    except Exception as e:
        logger.error(f"Error en Reportes Ingresos: {traceback.format_exc()}")
        return jsonify({"success": False, "error": f"Error interno: {str(e)}"}), 500

@reportes_bp.route("/api/reportes/exportar", methods=["GET"])
@require_permission("EXPORT_REPORTS")
def exportar_csv():
    """Descarga el reporte en formato CSV."""
    try:
        start_date = request.args.get("start_date")
        end_date = request.args.get("end_date")
        
        csv_data = ReportesService.generar_csv_ingresos(start_date, end_date)
        
        filename = f"taxiflow_reporte_{start_date or 'inicio'}_al_{end_date or 'fin'}.csv"
        
        return Response(
            csv_data,
            mimetype="text/csv",
            headers={"Content-disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        logger.error(f"Error Exportando CSV: {traceback.format_exc()}")
        return jsonify({"success": False, "error": f"Error interno: {str(e)}"}), 500
