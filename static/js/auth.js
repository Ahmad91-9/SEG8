/**
 * Authentication JavaScript
 */

const Auth = {
    /**
     * Handle login form submission
     */
    async handleLogin(event) {
        event.preventDefault();
        const form = event.target;
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        
        try {
            const response = await FetchHelper.post('/api/auth/login', data);
            if (response.success) {
                window.location.href = '/student/profile';
            } else {
                alert(response.error || 'Login failed');
            }
        } catch (error) {
            alert('An error occurred during login');
        }
    },
    
    /**
     * Handle registration form submission
     */
    async handleRegister(event) {
        event.preventDefault();
        const form = event.target;
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        
        // Client-side validation
        if (!this.validateRegistration(data)) {
            return;
        }
        
        try {
            const response = await FetchHelper.post('/api/auth/register-student', data);
            if (response.success) {
                window.location.href = '/auth/login';
            } else {
                alert(response.error || 'Registration failed');
            }
        } catch (error) {
            alert('An error occurred during registration');
        }
    },
    
    /**
     * Validate registration data
     */
    validateRegistration(data) {
        if (!data.email || !data.password || !data.username) {
            alert('Please fill in all required fields');
            return false;
        }
        
        if (data.password.length < 6) {
            alert('Password must be at least 6 characters');
            return false;
        }
        
        return true;
    }
};

