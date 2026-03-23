// Login functionality for Educational Management System
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    
    // Sample user data
    const users = {

        'teacher': {
            password: 'teacher123',
            role: 'teacher',
            name: 'Dr. Robert Wilson',
            redirect: 'pages/teacher-dashboard.html'
        },
        'coordinator': {
            password: 'coordinator123',
            role: 'coordinator',
            name: 'John Coordinator',
            redirect: 'index.html'
        }
    };

    // Remove auto-redirect to prevent immediate redirect
    // checkExistingLogin();

    loginForm.addEventListener('submit', function(e) {
        e.preventDefault();
        handleLogin();
    });

    function handleLogin() {
        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value;
        const selectedRole = document.getElementById('role').value;

        // Clear previous errors
        clearErrors();

        if (!username || !password || !selectedRole) {
            showError('Please fill in all fields');
            return;
        }

        const submitBtn = loginForm.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.innerHTML = '<span class="btn-loading"></span>';
        submitBtn.disabled = true;

        // Simulate API call delay
        setTimeout(() => {
            const user = users[username];
            
            if (user && user.password === password && user.role === selectedRole) {
                loginSuccess(user);
            } else {
                loginFailed();
            }

            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        }, 1000);
    }

    function loginSuccess(user) {
        const session = {
            username: username || Object.keys(users).find(key => users[key] === user),
            name: user.name,
            role: user.role,
            loginTime: new Date().toISOString(),
            token: generateToken()
        };
        
        localStorage.setItem('edu_center_session', JSON.stringify(session));
        showMessage('Login successful! Redirecting...', 'success');
        
        setTimeout(() => {
            window.location.href = user.redirect;
        }, 1500);
    }

    function loginFailed() {
        showError('Invalid username, password, or role selection');
        document.getElementById('password').value = '';
        
        // Remove shake animation to prevent shaking
        // loginForm.classList.add('shake');
        // setTimeout(() => {
        //     loginForm.classList.remove('shake');
        // }, 500);
    }

    function showError(message) {
        const existingError = loginForm.querySelector('.error-message');
        if (existingError) {
            existingError.remove();
        }

        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message alert alert-danger';
        errorDiv.textContent = message;
        errorDiv.style.display = 'block';
        errorDiv.style.marginBottom = '15px';
        
        loginForm.insertBefore(errorDiv, loginForm.firstChild);
    }

    function clearErrors() {
        const existingError = loginForm.querySelector('.error-message');
        if (existingError) {
            existingError.remove();
        }
    }

    function showMessage(message, type) {
        const existingMsg = document.querySelector('.alert-message');
        if (existingMsg) {
            existingMsg.remove();
        }

        const messageDiv = document.createElement('div');
        messageDiv.className = `alert alert-${type === 'success' ? 'success' : 'danger'} alert-message`;
        messageDiv.textContent = message;
        messageDiv.style.position = 'fixed';
        messageDiv.style.top = '20px';
        messageDiv.style.left = '50%';
        messageDiv.style.transform = 'translateX(-50%)';
        messageDiv.style.zIndex = '1000';
        messageDiv.style.minWidth = '300px';
        messageDiv.style.textAlign = 'center';

        document.body.appendChild(messageDiv);

        setTimeout(() => {
            messageDiv.remove();
        }, 3000);
    }

    function checkExistingLogin() {
        const session = localStorage.getItem('edu_center_session');
        if (session) {
            const userData = JSON.parse(session);
            const loginTime = new Date(userData.loginTime);
            const currentTime = new Date();
            const hoursDiff = (currentTime - loginTime) / (1000 * 60 * 60);
            
            if (hoursDiff < 24) {
                const redirectUrl = userData.role === 'teacher' ? 'pages/teacher-dashboard.html' : 'index.html';
                window.location.href = redirectUrl;
            } else {
                localStorage.removeItem('edu_center_session');
            }
        }
    }

    function generateToken() {
        return 'token_' + Math.random().toString(36).substr(2) + Date.now().toString(36);
    }
});

// Global functions for other pages
function logout() {
    if (confirm('Are you sure you want to logout?')) {
        localStorage.removeItem('edu_center_session');
        window.location.href = 'login.html';
    }
}

function checkAuth() {
    const session = localStorage.getItem('edu_center_session');
    if (!session) {
        window.location.href = 'login.html';
        return null;
    }
    return JSON.parse(session);
}

function getCurrentUser() {
    const session = localStorage.getItem('edu_center_session');
    return session ? JSON.parse(session) : null;
}