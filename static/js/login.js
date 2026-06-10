document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('loginForm');
    const loginBtn = document.getElementById('loginBtn');
    const loginSpinner = document.getElementById('loginSpinner');
    const errorMessage = document.getElementById('error-message');

    // Check if already logged in
    const token = localStorage.getItem('pb_token');
    if (token) {
        // Simple redirect if token exists, we could also validate it first
        window.location.href = '/';
    }

    loginForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;

        // Reset UI
        errorMessage.classList.add('d-none');
        loginBtn.disabled = true;
        loginSpinner.classList.remove('d-none');

        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ username, password })
            });

            const data = await response.json();

            if (response.ok && data.success) {
                // Save token and user info to localStorage
                localStorage.setItem('pb_token', data.token);
                localStorage.setItem('pb_user', JSON.stringify(data.user));
                
                // Redirect to dashboard
                window.location.href = '/';
            } else {
                throw new Error(data.error || 'Error de autenticación');
            }
        } catch (error) {
            errorMessage.textContent = error.message;
            errorMessage.classList.remove('d-none');
        } finally {
            loginBtn.disabled = false;
            loginSpinner.classList.add('d-none');
        }
    });
});
