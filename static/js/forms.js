/**
 * Form handling utilities
 */

const Forms = {
    /**
     * Validate form
     */
    validateForm(form) {
        const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');
        let isValid = true;
        
        inputs.forEach(input => {
            if (!input.value.trim()) {
                isValid = false;
                input.classList.add('error');
            } else {
                input.classList.remove('error');
            }
        });
        
        return isValid;
    },
    
    /**
     * Show form error
     */
    showError(input, message) {
        input.classList.add('error');
        const errorEl = document.createElement('div');
        errorEl.className = 'form-error';
        errorEl.textContent = message;
        input.parentElement.appendChild(errorEl);
    },
    
    /**
     * Clear form errors
     */
    clearErrors(form) {
        form.querySelectorAll('.form-error').forEach(el => el.remove());
        form.querySelectorAll('.error').forEach(el => el.classList.remove('error'));
    },
    
    /**
     * Handle form submission
     */
    async handleSubmit(form, endpoint, onSuccess) {
        if (!this.validateForm(form)) {
            return false;
        }
        
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        
        try {
            const response = await FetchHelper.post(endpoint, data);
            if (response.success) {
                if (onSuccess) {
                    onSuccess(response);
                } else {
                    window.location.reload();
                }
            } else {
                alert(response.error || 'Submission failed');
            }
        } catch (error) {
            alert('An error occurred');
        }
        
        return false;
    }
};

