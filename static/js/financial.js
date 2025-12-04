/**
 * Financial Dashboard functionality with Charts
 */

const Financial = {
    charts: {},
    currentPeriod: {
        revenue: 'weekly',
        registrations: 'weekly'
    },
    
    /**
     * Load financial data
     */
    async loadFinancialData() {
        try {
            const response = await fetch('/api/admin/financial/data');
            const result = await response.json();
            
            if (result.success && result.data) {
                this.updateStats(result.data);
                this.renderCharts(result.data);
            } else {
                console.error('Failed to load financial data:', result.message);
            }
        } catch (error) {
            console.error('Error loading financial data:', error);
        }
    },
    
    /**
     * Update statistics
     */
    updateStats(data) {
        const stats = data.stats || {};
        
        // Update revenue
        this.updateStat('total-revenue', stats.total_revenue || 0, true);
        
        // Update registrations
        this.updateStat('total-registrations', stats.total_registrations || 0, false);
    },
    
    /**
     * Update a stat with animation
     */
    updateStat(elementId, target, isCurrency = false) {
        const element = document.getElementById(elementId);
        if (!element) return;
        
        const duration = 1500;
        const start = 0;
        const increment = target / (duration / 16);
        let current = start;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                if (isCurrency) {
                    element.textContent = '$' + Math.round(target).toLocaleString();
                } else {
                    element.textContent = Math.round(target).toLocaleString();
                }
                clearInterval(timer);
            } else {
                if (isCurrency) {
                    element.textContent = '$' + Math.round(current).toLocaleString();
                } else {
                    element.textContent = Math.round(current).toLocaleString();
                }
            }
        }, 16);
    },
    
    /**
     * Set period for chart (weekly/monthly)
     */
    setPeriod(chartType, period) {
        this.currentPeriod[chartType] = period;
        
        // Update toggle buttons
        const toggleContainer = chartType === 'revenue' 
            ? document.querySelector('#revenueChart').closest('.chart-card-compact').querySelector('.chart-toggle')
            : document.querySelector('#registrationsChart').closest('.chart-card-compact').querySelector('.chart-toggle');
        
        if (toggleContainer) {
            toggleContainer.querySelectorAll('.toggle-btn').forEach(btn => {
                if (btn.dataset.period === period) {
                    btn.classList.add('active');
                } else {
                    btn.classList.remove('active');
                }
            });
        }
        
        // Reload and render chart
        this.loadFinancialData();
    },
    
    /**
     * Render all charts
     */
    renderCharts(data) {
        this.renderRevenueChart(data);
        this.renderRegistrationsChart(data);
    },
    
    /**
     * Render revenue chart
     */
    renderRevenueChart(data) {
        const ctx = document.getElementById('revenueChart');
        if (!ctx) return;
        
        if (this.charts.revenue) {
            this.charts.revenue.destroy();
        }
        
        const period = this.currentPeriod.revenue;
        let labels, revenueData;
        
        if (period === 'weekly') {
            // Weekly data (last 7 days)
            labels = data.charts?.revenue_weekly_labels || [];
            revenueData = data.charts?.revenue_weekly || [];
        } else {
            // Monthly data (last 6 months)
            labels = data.charts?.revenue_monthly_labels || [];
            revenueData = data.charts?.revenue_monthly || [];
        }
        
        this.charts.revenue = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Revenue ($)',
                    data: revenueData,
                    backgroundColor: 'rgba(16, 185, 129, 0.8)',
                    borderColor: 'rgb(16, 185, 129)',
                    borderWidth: 2,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.95)',
                        titleColor: '#e2e8f0',
                        bodyColor: '#e2e8f0',
                        borderColor: 'rgba(255, 255, 255, 0.1)',
                        borderWidth: 1,
                        callbacks: {
                            label: function(context) {
                                return '$' + context.parsed.y.toLocaleString();
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            color: '#94a3b8',
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)'
                        }
                    },
                    x: {
                        ticks: {
                            color: '#94a3b8'
                        },
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    },
    
    /**
     * Render registrations chart
     */
    renderRegistrationsChart(data) {
        const ctx = document.getElementById('registrationsChart');
        if (!ctx) return;
        
        if (this.charts.registrations) {
            this.charts.registrations.destroy();
        }
        
        const period = this.currentPeriod.registrations;
        let labels, registrationData;
        
        if (period === 'weekly') {
            // Weekly data (last 7 days)
            labels = data.charts?.registrations_weekly_labels || [];
            registrationData = data.charts?.registrations_weekly || [];
        } else {
            // Monthly data (last 6 months)
            labels = data.charts?.registrations_monthly_labels || [];
            registrationData = data.charts?.registrations_monthly || [];
        }
        
        this.charts.registrations = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Registrations',
                    data: registrationData,
                    borderColor: 'rgb(99, 102, 241)',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    tension: 0.4,
                    fill: true,
                    borderWidth: 3,
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    pointBackgroundColor: 'rgb(99, 102, 241)',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.95)',
                        titleColor: '#e2e8f0',
                        bodyColor: '#e2e8f0',
                        borderColor: 'rgba(255, 255, 255, 0.1)',
                        borderWidth: 1
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            color: '#94a3b8',
                            stepSize: 5
                        },
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)'
                        }
                    },
                    x: {
                        ticks: {
                            color: '#94a3b8'
                        },
                        grid: {
                            display: false
                        }
                    }
                }
            }
        });
    }
};

// Auto-load financial data if on financial page
if (window.location.pathname.includes('/admin/financial')) {
    document.addEventListener('DOMContentLoaded', () => {
        Financial.loadFinancialData();
    });
}

