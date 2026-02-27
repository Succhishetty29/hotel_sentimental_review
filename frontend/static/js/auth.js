const API_URL = 'http://127.0.0.1:5000/api';

async function registerUser(username, email, password) {
    const response = await fetch(`${API_URL}/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password })
    });
    return response.json();
}

async function loginUser(email, password, isAdmin = false) {
    const response = await fetch(`${API_URL}/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
    });

    if (!response.ok) {
        const error = await response.json();
        alert(error.message || 'Login failed');
        throw new Error('Login failed');
    }

    const data = await response.json();
    if (data.token) {
        localStorage.setItem('token', data.token);
        
        if (isAdmin) {
            if (data.role === 'admin') {
                window.location.href = 'dashboard.html';
            } else {
                localStorage.removeItem('token');
                alert('Admin access required.');
                throw new Error('Admin access required.');
            }
        } else {
            if (data.role === 'user') {
                window.location.href = 'dashboard.html';
            } else {
                localStorage.removeItem('token');
                alert('Invalid user role.');
                throw new Error('Invalid user role.');
            }
        }
    }
    return data;
}

function logoutUser() {
    localStorage.removeItem('token');
    if (window.location.pathname.includes('/admin/')) {
        window.location.href = 'login.html';
    } else {
        window.location.href = 'login.html';
    }
}
