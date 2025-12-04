/**
 * Events functionality
 */

const Events = {
    /**
     * Register for an event
     */
    async registerForEvent(eventId) {
        if (!confirm('Are you sure you want to register for this event?')) {
            return;
        }
        
        try {
            const response = await FetchHelper.post(`/events/${eventId}/register`, {});
            if (response.success) {
                alert('Registration successful!');
                window.location.reload();
            } else {
                alert(response.error || 'Registration failed');
            }
        } catch (error) {
            alert('An error occurred during registration');
        }
    },
    
    /**
     * Filter events
     */
    filterEvents(category, search) {
        const params = new URLSearchParams();
        if (category) params.append('category', category);
        if (search) params.append('search', search);
        
        window.location.href = `/events?${params.toString()}`;
    },
    
    /**
     * Search events
     */
    searchEvents(query) {
        if (query.length >= 2 || query.length === 0) {
            this.filterEvents(null, query);
        }
    }
};

