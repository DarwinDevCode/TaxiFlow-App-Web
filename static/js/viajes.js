let currentPage = 1;
const perPage = 20;

document.addEventListener('DOMContentLoaded', () => {
    // Escuchar el click en el tab de viajes para cargar los datos
    document.addEventListener('viewChanged', (e) => {
        if(e.detail.viewId === 'viajesView') {
            cargarViajes();
        }
    });

    // Formulario de filtros
    document.getElementById('filterForm').addEventListener('submit', (e) => {
        e.preventDefault();
        currentPage = 1;
        cargarViajes();
    });

    // Formulario nuevo viaje
    document.getElementById('nuevoViajeForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        await crearViaje();
    });

    // Poblar selects de zonas al abrir el modal
    document.getElementById('viajeModal').addEventListener('show.bs.modal', async () => {
        if (typeof poblarSelectoresViaje === 'function') {
            await poblarSelectoresViaje();
        }
    });
});

async function cargarViajes() {
    const token = localStorage.getItem('pb_token');
    const tbody = document.getElementById('tablaViajes');
    
    // Construir query string con filtros
    const estado = document.getElementById('filterEstado').value;
    const fechaInicio = document.getElementById('filterFechaInicio').value;
    const fechaFin = document.getElementById('filterFechaFin').value;
    
    let url = `/api/viajes?page=${currentPage}&per_page=${perPage}`;
    if (estado) url += `&estado=${estado}`;
    if (fechaInicio) url += `&fecha_inicio=${fechaInicio}T00:00:00`;
    if (fechaFin) url += `&fecha_fin=${fechaFin}T23:59:59`;

    try {
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const data = await response.json();
        
        if(response.ok && data.success) {
            tbody.innerHTML = '';
            data.data.forEach(viaje => {
                const tr = document.createElement('tr');
                const badgeClass = viaje.estado === 'COMPLETED' ? 'bg-success' : 'bg-danger';
                
                tr.innerHTML = `
                    <td>${new Date(viaje.pickup_datetime).toLocaleString()}</td>
                    <td>${viaje.pickup_zona_nombre}</td>
                    <td>${viaje.dropoff_zona_nombre}</td>
                    <td>$${viaje.total_amount.toFixed(2)}</td>
                    <td>${viaje.metodo_pago_nombre}</td>
                    <td><span class="badge ${badgeClass}">${viaje.estado}</span></td>
                    <td>
                        <button class="btn btn-sm btn-outline-danger" onclick="cancelarViaje('${viaje._id}')" ${viaje.estado !== 'COMPLETED' ? 'disabled' : ''}>Cancelar</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
            
            document.getElementById('viajesCount').textContent = `Total: ${data.total} viajes`;
            renderPagination(data.total_pages);
        } else {
            console.error(data.error);
        }
    } catch (error) {
        console.error("Error cargando viajes:", error);
    }
}

function renderPagination(totalPages) {
    const pagination = document.getElementById('viajesPagination');
    pagination.innerHTML = '';
    
    // Ant
    pagination.innerHTML += `<li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="cambiarPagina(${currentPage - 1}); return false;">Anterior</a>
    </li>`;
    
    // Num (simple, mostrando solo actual de X para no saturar)
    pagination.innerHTML += `<li class="page-item disabled"><a class="page-link" href="#">${currentPage} / ${totalPages || 1}</a></li>`;
    
    // Sig
    pagination.innerHTML += `<li class="page-item ${currentPage >= totalPages ? 'disabled' : ''}">
        <a class="page-link" href="#" onclick="cambiarPagina(${currentPage + 1}); return false;">Siguiente</a>
    </li>`;
}

function cambiarPagina(page) {
    currentPage = page;
    cargarViajes();
}

async function crearViaje() {
    const token = localStorage.getItem('pb_token');
    
    const payload = {
        pickup_datetime:  document.getElementById('formPickup').value + ":00",
        dropoff_datetime: document.getElementById('formDropoff').value + ":00",
        passenger_count:  parseInt(document.getElementById('formPasajeros').value) || 1,
        trip_distance:    parseFloat(document.getElementById('formDistancia').value) || 0,
        total_amount:     parseFloat(document.getElementById('formTotal').value) || 0,
        dim_zona_pickup_id:  parseInt(document.getElementById('formPickupZone').value) || 1,
        dim_zona_dropoff_id: parseInt(document.getElementById('formDropoffZone').value) || 1,
        dim_metodo_pago_id:  parseInt(document.getElementById('formMetodoPago').value) || 1,
        dim_proveedor_id:    parseInt(document.getElementById('formVendor').value) || 1,
    };


    try {
        const response = await fetch('/api/viajes', {
            method: 'POST',
            headers: { 
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });
        
        const data = await response.json();
        if(response.ok && data.success) {
            // Cerrar modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('viajeModal'));
            modal.hide();
            // Recargar
            cargarViajes();
        } else {
            alert(data.error || "Error creando viaje");
        }
    } catch (e) {
        console.error(e);
    }
}

async function cancelarViaje(id) {
    if(!confirm("¿Está seguro de cancelar este viaje?")) return;
    
    const token = localStorage.getItem('pb_token');
    try {
        const response = await fetch(`/api/viajes/${id}/cancelar`, {
            method: 'POST',
            headers: { 
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ motivo: "Cancelado por el usuario" })
        });
        
        const data = await response.json();
        if(response.ok && data.success) {
            cargarViajes();
        } else {
            alert(data.error || "Error cancelando viaje");
        }
    } catch (e) {
        console.error(e);
    }
}
