/* =========================================
   admin.js — Panel de Configuración
   Gestiona: Zonas, Métodos Pago, Proveedores, Tarifas
   ========================================= */

const TOKEN = () => localStorage.getItem('pb_token');
const HEADERS = () => ({ 'Authorization': `Bearer ${TOKEN()}`, 'Content-Type': 'application/json' });

// ======== CARGAR CATÁLOGOS AL ABRIR VISTA ========
document.addEventListener('viewChanged', (e) => {
    if (e.detail.viewId === 'configView') {
        cargarConfiguracion();
    }
});

async function cargarConfiguracion() {
    await Promise.all([
        cargarTabla('metodos-pago', 'tablaMetodosPago', renderFilaMetodoPago),
        cargarTabla('zonas', 'tablaZonas', renderFilaZona),
        cargarTabla('proveedores', 'tablaProveedores', renderFilaProveedor),
        cargarTabla('tarifas', 'tablaTarifas', renderFilaTarifa),
    ]);
}

async function cargarTabla(endpoint, tbodyId, renderFn) {
    try {
        const res = await fetch(`/api/admin/${endpoint}`, { headers: HEADERS() });
        const data = await res.json();
        const tbody = document.getElementById(tbodyId);
        tbody.innerHTML = '';
        if (data.success) {
            data.data.forEach(item => tbody.appendChild(renderFn(item)));
        }
    } catch (e) { console.error(`Error cargando ${endpoint}:`, e); }
}

// ======== RENDER ROWS ========
function renderFilaMetodoPago(item) {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${item.payment_type_id}</td><td>${item.payment_type}</td>
        <td><button class="btn btn-xs btn-outline-danger btn-sm" onclick="eliminar('metodos-pago', ${item.payment_type_id}, cargarConfiguracion)">Eliminar</button></td>`;
    return tr;
}

function renderFilaZona(item) {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${item.location_id}</td><td>${item.zone_name}</td><td>${item.borough}</td>
        <td><button class="btn btn-xs btn-outline-danger btn-sm" onclick="eliminar('zonas', ${item.location_id}, cargarConfiguracion)">Eliminar</button></td>`;
    return tr;
}

function renderFilaProveedor(item) {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${item.vendor_id}</td><td>${item.vendor_name}</td>
        <td><button class="btn btn-xs btn-outline-danger btn-sm" onclick="eliminar('proveedores', ${item.vendor_id}, cargarConfiguracion)">Eliminar</button></td>`;
    return tr;
}

function renderFilaTarifa(item) {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${item.rate_code_id}</td><td>${item.rate_code_name}</td>
        <td><button class="btn btn-xs btn-outline-danger btn-sm" onclick="eliminar('tarifas', ${item.rate_code_id}, cargarConfiguracion)">Eliminar</button></td>`;
    return tr;
}

// ======== MODALS DINÁMICOS ========
const FORM_TEMPLATES = {
    metodoPago: {
        title: 'Agregar Método de Pago',
        endpoint: 'metodos-pago',
        fields: [{ id: 'payment_type', label: 'Nombre del Método', type: 'text' }]
    },
    zona: {
        title: 'Agregar Zona Geográfica',
        endpoint: 'zonas',
        fields: [
            { id: 'zone_name', label: 'Nombre de la Zona', type: 'text' },
            { id: 'borough', label: 'Borough', type: 'text', placeholder: 'Manhattan, Brooklyn...' },
            { id: 'service_zone', label: 'Zona de Servicio', type: 'text', placeholder: 'Yellow Zone' },
        ]
    },
    proveedor: {
        title: 'Agregar Proveedor (Vendor)',
        endpoint: 'proveedores',
        fields: [{ id: 'vendor_name', label: 'Nombre del Proveedor', type: 'text' }]
    },
    tarifa: {
        title: 'Agregar Código de Tarifa',
        endpoint: 'tarifas',
        fields: [{ id: 'rate_code_name', label: 'Nombre de la Tarifa', type: 'text' }]
    }
};

function abrirModalAdmin(tipo) {
    const config = FORM_TEMPLATES[tipo];
    if (!config) return;

    document.getElementById('adminModalTitle').textContent = config.title;

    let fieldsHtml = config.fields.map(f => `
        <div class="mb-3">
            <label class="form-label fw-semibold">${f.label}</label>
            <input type="${f.type}" class="form-control" id="adminField_${f.id}" placeholder="${f.placeholder || ''}" required>
        </div>
    `).join('');

    document.getElementById('adminModalBody').innerHTML = `
        <form id="adminForm">
            ${fieldsHtml}
            <div class="d-flex justify-content-end gap-2">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancelar</button>
                <button type="submit" class="btn btn-success">Guardar</button>
            </div>
        </form>
    `;

    document.getElementById('adminForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const payload = {};
        config.fields.forEach(f => {
            payload[f.id] = document.getElementById(`adminField_${f.id}`).value;
        });
        await crearRegistroAdmin(config.endpoint, payload);
    });

    new bootstrap.Modal(document.getElementById('adminModal')).show();
}

async function crearRegistroAdmin(endpoint, payload) {
    try {
        const res = await fetch(`/api/admin/${endpoint}`, {
            method: 'POST',
            headers: HEADERS(),
            body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (data.success) {
            bootstrap.Modal.getInstance(document.getElementById('adminModal')).hide();
            cargarConfiguracion();
        } else {
            alert('Error: ' + data.error);
        }
    } catch (e) { console.error(e); }
}

async function eliminar(endpoint, id, callback) {
    if (!confirm('¿Seguro que desea eliminar este registro?')) return;
    try {
        const res = await fetch(`/api/admin/${endpoint}/${id}`, {
            method: 'DELETE',
            headers: HEADERS()
        });
        const data = await res.json();
        if (data.success) callback();
        else alert('Error: ' + data.error);
    } catch (e) { console.error(e); }
}

// ======== POBLAR SELECTS EN FORM DE VIAJES ========
// Esta función se llama desde viajes.js al abrir el modal
async function poblarSelectoresViaje() {
    try {
        const res = await fetch('/api/admin/catalogos', { headers: HEADERS() });
        const data = await res.json();
        if (!data.success) return;

        const selectPickup = document.getElementById('formPickupZone');
        const selectDropoff = document.getElementById('formDropoffZone');
        [selectPickup, selectDropoff].forEach(sel => {
            sel.innerHTML = '';
            data.zonas.forEach(z => {
                const opt = new Option(`${z.zone_name} (ID: ${z.location_id})`, z.location_id);
                sel.appendChild(opt);
            });
        });
    } catch (e) { console.error('Error poblando selectores:', e); }
}
