document.addEventListener('DOMContentLoaded', async () => {
    // ============ AUTHENTICATION CHECK ============
    const token = localStorage.getItem('pb_token');
    const userStr = localStorage.getItem('pb_user');
    
    if (!token || !userStr) {
        window.location.href = '/login';
        return;
    }

    const user = JSON.parse(userStr);
    
    // UI Update
    document.getElementById('userGreeting').textContent = `Hola, ${user.username} (${user.role_name})`;
    const btnLogout = document.getElementById('btnLogout');
    btnLogout.classList.remove('d-none');
    
    btnLogout.addEventListener('click', () => {
        localStorage.removeItem('pb_token');
        localStorage.removeItem('pb_user');
        window.location.href = '/login';
    });

    // ============ DYNAMIC NAVBAR ============
    const nav = document.getElementById('dynamicNav');
    const role = user.role_name.toUpperCase();
    
    // Todos ven viajes
    nav.innerHTML += `<li class="nav-item"><a class="nav-link view-link" href="#" data-view="viajesView">Viajes</a></li>`;
    
    if (['ADMIN', 'SUPERVISOR'].includes(role)) {
        nav.innerHTML += `<li class="nav-item"><a class="nav-link view-link" href="#" data-view="analiticaView">Analítica</a></li>`;
        nav.innerHTML += `<li class="nav-item"><a class="nav-link view-link" href="#" data-view="reportesView">Reportes</a></li>`;
    }
    
    if (['ADMIN', 'OPERATOR'].includes(role)) {
        nav.innerHTML += `<li class="nav-item"><a class="nav-link view-link" href="#" data-view="pagosView">Pagos</a></li>`;
    }
    
    if (role === 'ADMIN') {
        nav.innerHTML += `<li class="nav-item"><a class="nav-link text-warning view-link" href="#" data-view="configView">Configuración</a></li>`;
    }

    // ============ SPA ROUTING ============
    document.querySelectorAll('.view-link').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            // Actualizar active
            document.querySelectorAll('.view-link').forEach(l => l.classList.remove('active'));
            e.target.classList.add('active');
            
            // Ocultar todas las vistas
            document.querySelectorAll('.view-section').forEach(v => v.classList.add('d-none'));
            
            // Mostrar la seleccionada
            const targetViewId = e.target.getAttribute('data-view');
            const targetView = document.getElementById(targetViewId);
            if(targetView) {
                targetView.classList.remove('d-none');
                // Disparar evento para que los modulos se enteren
                document.dispatchEvent(new CustomEvent('viewChanged', { detail: { viewId: targetViewId } }));
            }
        });
    });

    // ============ ETL PIPELINE LOGIC ============
    const btnRunETL = document.getElementById('btnRunETL');

    btnRunETL.addEventListener('click', async () => {
        // UI Loading state
        btnRunETL.disabled = true;
        spinnerETL.classList.remove('d-none');
        etlResults.classList.add('d-none');
        etlAlert.classList.add('d-none');
        etlResultList.innerHTML = '';

        try {
            const response = await fetch('/api/etl/run', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                }
            });

            const data = await response.json();

            if (response.ok && data.success) {
                etlAlert.className = 'alert alert-success mt-3';
                etlAlert.textContent = data.message;
                etlAlert.classList.remove('d-none');

                // Populate results
                const carga = data.carga;
                for (const [collection, count] of Object.entries(carga)) {
                    const li = document.createElement('li');
                    li.className = 'list-group-item d-flex justify-content-between align-items-center';
                    li.innerHTML = `${collection} <span class="badge bg-primary rounded-pill">${count}</span>`;
                    etlResultList.appendChild(li);
                }
                
                const extraidosLi = document.createElement('li');
                extraidosLi.className = 'list-group-item d-flex justify-content-between align-items-center list-group-item-info';
                extraidosLi.innerHTML = `Registros Extraídos (PocketBase) <span class="badge bg-info text-dark rounded-pill">${data.registros_extraidos}</span>`;
                etlResultList.prepend(extraidosLi);

                etlResults.classList.remove('d-none');
            } else {
                throw new Error(data.error || 'Error desconocido al ejecutar ETL');
            }
        } catch (error) {
            console.error('ETL Error:', error);
            etlAlert.className = 'alert alert-danger mt-3';
            etlAlert.textContent = error.message;
            etlAlert.classList.remove('d-none');
        } finally {
            // Restore UI state
            btnRunETL.disabled = false;
            spinnerETL.classList.add('d-none');
        }
    });
});
