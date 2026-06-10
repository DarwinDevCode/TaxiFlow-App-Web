document.addEventListener('DOMContentLoaded', () => {
    document.addEventListener('viewChanged', (e) => {
        if(e.detail.viewId === 'reportesView') {
            cargarReporte();
        }
    });

    document.getElementById('reporteFilterForm').addEventListener('submit', (e) => {
        e.preventDefault();
        cargarReporte();
    });

    document.getElementById('btnExportarCSV').addEventListener('click', () => {
        exportarCSV();
    });
});

async function cargarReporte() {
    const token = localStorage.getItem('pb_token');
    
    const start = document.getElementById('reporteFechaInicio').value;
    const end = document.getElementById('reporteFechaFin').value;
    
    let url = `/api/reportes/ingresos?`;
    if (start) url += `start_date=${start}&`;
    if (end) url += `end_date=${end}`;

    try {
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();
        
        const tbody = document.getElementById('tablaReportes');
        tbody.innerHTML = '';

        if(response.ok && data.success) {
            data.data.forEach(r => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${r.fecha}</strong></td>
                    <td>${r.total_viajes.toLocaleString()}</td>
                    <td>$${r.ingresos_base.toFixed(2)}</td>
                    <td>$${r.propinas.toFixed(2)}</td>
                    <td>$${r.impuestos.toFixed(2)}</td>
                    <td class="table-success"><strong>$${r.total_ingresos.toFixed(2)}</strong></td>
                `;
                tbody.appendChild(tr);
            });
            
            if(data.data.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" class="text-center">No hay datos en este rango</td></tr>';
            }
        } else {
            console.error("Error cargando reporte:", data.error);
        }
    } catch (error) {
        console.error("Fetch error:", error);
    }
}

async function exportarCSV() {
    const token = localStorage.getItem('pb_token');
    const start = document.getElementById('reporteFechaInicio').value;
    const end = document.getElementById('reporteFechaFin').value;
    
    let url = `/api/reportes/exportar?`;
    if (start) url += `start_date=${start}&`;
    if (end) url += `end_date=${end}`;

    try {
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if(response.ok) {
            const blob = await response.blob();
            const downloadUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = downloadUrl;
            
            const filename = `taxiflow_reporte_${start || 'inicio'}_al_${end || 'fin'}.csv`;
            a.download = filename;
            
            document.body.appendChild(a);
            a.click();
            
            window.URL.revokeObjectURL(downloadUrl);
            a.remove();
        } else {
            const data = await response.json();
            alert("Error exportando CSV: " + (data.error || "Desconocido"));
        }
    } catch (e) {
        console.error("Error en exportación:", e);
    }
}
