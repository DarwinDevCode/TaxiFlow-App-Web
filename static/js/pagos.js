let currentPagoPage = 1;
const pagosPerPage = 20;

document.addEventListener('DOMContentLoaded', () => {
    // Escuchar el click en el tab de pagos
    document.addEventListener('viewChanged', (e) => {
        if(e.detail.viewId === 'pagosView') {
            cargarPagos();
        }
    });

    // Formulario de procesar pago
    document.getElementById('procesarPagoForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        await confirmarPago();
    });
});

async function cargarPagos() {
    const token = localStorage.getItem('pb_token');
    const tbody = document.getElementById('tablaPagos');
    
    let url = `/api/pagos?page=${currentPagoPage}&per_page=${pagosPerPage}`;

    try {
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();
        
        if(response.ok && data.success) {
            tbody.innerHTML = '';
            data.data.forEach(pago => {
                const tr = document.createElement('tr');
                const badgeClass = pago.estado_pago === 'PAGADO' ? 'bg-success' : 'bg-warning text-dark';
                
                tr.innerHTML = `
                    <td>...${pago._id.slice(-6)}</td>
                    <td>${new Date(pago.fecha).toLocaleString()}</td>
                    <td>$${pago.tarifa_base.toFixed(2)}</td>
                    <td>$${pago.propinas.toFixed(2)}</td>
                    <td>$${pago.impuestos_peajes.toFixed(2)}</td>
                    <td><strong>$${pago.total_amount.toFixed(2)}</strong></td>
                    <td>${pago.metodo_pago}</td>
                    <td><span class="badge ${badgeClass}">${pago.estado_pago}</span></td>
                    <td>
                        <button class="btn btn-sm btn-outline-success" onclick="abrirModalPago('${pago._id}')" ${pago.estado_pago === 'PAGADO' ? 'disabled' : ''}>Pagar</button>
                        <button class="btn btn-sm btn-outline-secondary" onclick="verRecibo('${pago._id}')">Recibo</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
            
            document.getElementById('pagosCount').textContent = `Total: ${data.total} pagos listados`;
            renderPagosPagination(data.total_pages);
        } else {
            console.error(data.error);
        }
    } catch (error) {
        console.error("Error cargando pagos:", error);
    }
}

function renderPagosPagination(totalPages) {
    const pagination = document.getElementById('pagosPagination');
    pagination.innerHTML = '';
    
    pagination.innerHTML += `<li class="page-item ${currentPagoPage === 1 ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="cambiarPaginaPagos(${currentPagoPage - 1}); return false;">Anterior</a>
    </li>`;
    
    pagination.innerHTML += `<li class="page-item disabled"><a class="page-link" href="#">${currentPagoPage} / ${totalPages || 1}</a></li>`;
    
    pagination.innerHTML += `<li class="page-item ${currentPagoPage >= totalPages ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="cambiarPaginaPagos(${currentPagoPage + 1}); return false;">Siguiente</a>
    </li>`;
}

function cambiarPaginaPagos(page) {
    currentPagoPage = page;
    cargarPagos();
}

function abrirModalPago(viaje_id) {
    document.getElementById('formPagoViajeId').value = viaje_id;
    const modal = new bootstrap.Modal(document.getElementById('pagoModal'));
    modal.show();
}

async function confirmarPago() {
    if(!confirm("¿Está seguro de procesar este pago? Esta acción no se puede deshacer.")) return;
    
    const token = localStorage.getItem('pb_token');
    const viaje_id = document.getElementById('formPagoViajeId').value;
    const metodo_pago_id = document.getElementById('formPagoMetodo').value;
    const tip_amount = document.getElementById('formPagoPropina').value;

    try {
        const response = await fetch(`/api/pagos/${viaje_id}/procesar`, {
            method: 'POST',
            headers: { 
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ metodo_pago_id, tip_amount })
        });
        
        const data = await response.json();
        if(response.ok && data.success) {
            const modal = bootstrap.Modal.getInstance(document.getElementById('pagoModal'));
            modal.hide();
            cargarPagos();
        } else {
            alert(data.error || "Error procesando pago");
        }
    } catch (e) {
        console.error(e);
    }
}

async function verRecibo(viaje_id) {
    const token = localStorage.getItem('pb_token');
    
    try {
        const response = await fetch(`/api/pagos/${viaje_id}/recibo`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const data = await response.json();
        if(response.ok && data.success) {
            const recibo = data.recibo;
            
            const html = `
                <div class="text-center mb-4 pb-3 border-bottom">
                    <h2 class="mb-0 fw-bold text-primary">TaxiFlow</h2>
                    <p class="text-muted mb-0">Servicio de Transporte NYC</p>
                    <p class="text-muted small">RUC: 0991234567001</p>
                </div>
                
                <div class="row mb-4">
                    <div class="col-sm-6">
                        <h6 class="text-muted mb-1 fs-7">FACTURA A:</h6>
                        <p class="mb-0 fw-bold">Consumidor Final</p>
                    </div>
                    <div class="col-sm-6 text-sm-end mt-3 mt-sm-0">
                        <h6 class="text-muted mb-1 fs-7">DETALLES DE FACTURA:</h6>
                        <p class="mb-0"><strong>Nº:</strong> ${recibo.recibo_id}</p>
                        <p class="mb-0"><strong>Emisión:</strong> ${new Date(recibo.fecha_emision).toLocaleDateString()}</p>
                        <p class="mb-0"><strong>Viaje:</strong> ${new Date(recibo.viaje_fecha).toLocaleDateString()} ${new Date(recibo.viaje_fecha).toLocaleTimeString()}</p>
                    </div>
                </div>

                <table class="table table-sm mb-4">
                    <thead class="table-light">
                        <tr>
                            <th>Descripción</th>
                            <th class="text-end">Importe</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td class="py-2">Tarifa Base de Viaje</td>
                            <td class="text-end py-2">$${recibo.desglose.tarifa_base.toFixed(2)}</td>
                        </tr>
                        <tr>
                            <td class="py-2">Extras, Impuestos y Peajes</td>
                            <td class="text-end py-2">$${recibo.desglose.extras_impuestos.toFixed(2)}</td>
                        </tr>
                        <tr>
                            <td class="py-2">Propina Voluntaria</td>
                            <td class="text-end py-2">$${recibo.desglose.propina.toFixed(2)}</td>
                        </tr>
                    </tbody>
                    <tfoot style="border-top: 2px solid #dee2e6;">
                        <tr>
                            <td class="text-end fw-bold pt-3 pb-3">TOTAL PAGADO:</td>
                            <td class="text-end fw-bold pt-3 pb-3 text-primary fs-5">$${recibo.total_pagado.toFixed(2)}</td>
                        </tr>
                    </tfoot>
                </table>

                <div class="mt-4 pt-3 border-top text-center bg-light p-3 rounded">
                    <p class="mb-1"><strong>Método de pago:</strong> <span class="badge bg-secondary">${recibo.metodo_pago}</span></p>
                    <p class="mb-0"><strong>Estado:</strong> <span class="badge ${recibo.estado === 'PAGADO' ? 'bg-success' : 'bg-warning'}">${recibo.estado}</span></p>
                </div>
                <div class="text-center mt-4">
                    <p class="text-muted small fw-bold">¡Gracias por viajar con nosotros!</p>
                </div>
            `;
            document.getElementById('reciboContenido').innerHTML = html;
            
            // Lógica para descargar PDF
            const btnDescargar = document.getElementById('btnDescargarRecibo');
            btnDescargar.onclick = () => {
                const element = document.getElementById('reciboContenido');
                const opt = {
                    margin:       0.5,
                    filename:     `Factura_TaxiFlow_${recibo.recibo_id}.pdf`,
                    image:        { type: 'jpeg', quality: 0.98 },
                    html2canvas:  { scale: 2 },
                    jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
                };
                html2pdf().set(opt).from(element).save();
            };

            const modal = new bootstrap.Modal(document.getElementById('reciboModal'));
            modal.show();
        } else {
            alert(data.error || "Error generando recibo");
        }
    } catch (e) {
        console.error(e);
    }
}
