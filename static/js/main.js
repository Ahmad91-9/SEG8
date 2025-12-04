/**
 * Main JavaScript file - Professional Edition
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initSidebar();
    initScrollAnimations();
    initNavbarScroll();
    initLazyLoading();
    initTooltips();
    
    // Initialize sidebar state on page load
    initializeSidebarState();
});

/**
 * Initialize sidebar state based on screen size
 */
function initializeSidebarState() {
    const sidebar = document.getElementById('sidebar');
    const toggle = document.getElementById('sidebarToggle');
    const mainContent = document.querySelector('.main-content.with-sidebar');
    
    if (sidebar) {
        const isDesktop = window.innerWidth >= 769;
        
        if (isDesktop) {
            // Desktop/Tablet: Sidebar starts visible (add active class if not present)
            if (!sidebar.classList.contains('active') && !sidebar.classList.contains('closed')) {
                sidebar.classList.add('active');
            }
            // Update toggle button
            if (toggle) {
                toggle.textContent = sidebar.classList.contains('active') ? '✕' : '☰';
            }
            // Ensure main content has proper margin
            if (mainContent && sidebar.classList.contains('active')) {
                mainContent.style.marginLeft = '240px';
                mainContent.style.width = 'calc(100% - 240px)';
            } else if (mainContent && sidebar.classList.contains('closed')) {
                mainContent.style.marginLeft = '0';
                mainContent.style.width = '100%';
            }
        } else {
            // Mobile: Sidebar starts hidden
            sidebar.classList.remove('active');
            sidebar.classList.remove('closed');
            if (toggle) {
                toggle.textContent = '☰';
            }
            // Main content full width on mobile
            if (mainContent) {
                mainContent.style.marginLeft = '0';
                mainContent.style.width = '100%';
            }
        }
    }
}

/**
 * Initialize sidebar
 */
function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const mainContent = document.querySelector('.main-content.with-sidebar');
    
    if (sidebar) {
        // Set initial state based on screen size
        const isDesktop = window.innerWidth >= 769;
        
        if (isDesktop) {
            // Desktop/Tablet: Sidebar starts visible (active)
            if (!sidebar.classList.contains('active') && !sidebar.classList.contains('closed')) {
                sidebar.classList.add('active');
            }
            // Set main content margin
            if (mainContent && sidebar.classList.contains('active')) {
                mainContent.style.marginLeft = '240px';
                mainContent.style.width = 'calc(100% - 240px)';
            }
        } else {
            // Mobile: Sidebar starts hidden
            sidebar.classList.remove('active');
            sidebar.classList.remove('closed');
            if (mainContent) {
                mainContent.style.marginLeft = '0';
                mainContent.style.width = '100%';
            }
        }
        
        // Auto-close sidebar on mobile/tablet when clicking link
        const sidebarLinks = sidebar.querySelectorAll('.sidebar-link');
        sidebarLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth <= 1024) {
                    toggleSidebar();
                }
            });
        });
        
        // Handle window resize
        let resizeTimer;
        window.addEventListener('resize', function() {
            clearTimeout(resizeTimer);
            resizeTimer = setTimeout(function() {
                const isDesktopNow = window.innerWidth >= 769;
                if (isDesktopNow) {
                    // On desktop/tablet, ensure sidebar is visible if not explicitly closed
                    if (!sidebar.classList.contains('closed')) {
                        sidebar.classList.add('active');
                        if (mainContent) {
                            mainContent.style.marginLeft = '240px';
                            mainContent.style.width = 'calc(100% - 240px)';
                        }
                    } else {
                        if (mainContent) {
                            mainContent.style.marginLeft = '0';
                            mainContent.style.width = '100%';
                        }
                    }
                } else {
                    // On mobile, ensure sidebar is hidden
                    sidebar.classList.remove('active');
                    sidebar.classList.remove('closed');
                    if (overlay) {
                        overlay.classList.remove('active');
                    }
                    if (mainContent) {
                        mainContent.style.marginLeft = '0';
                        mainContent.style.width = '100%';
                    }
                }
            }, 250);
        });
    }
}

/**
 * Toggle sidebar (global function)
 */
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const toggle = document.getElementById('sidebarToggle');
    const mainContent = document.querySelector('.main-content.with-sidebar');
    const isDesktop = window.innerWidth >= 769;
    
    if (sidebar) {
        const isActive = sidebar.classList.contains('active');
        const isClosed = sidebar.classList.contains('closed');
        
        // On desktop/tablet, sidebar starts visible, so we toggle between active and closed
        if (isDesktop) {
            if (isActive) {
                // Close sidebar
                sidebar.classList.remove('active');
                sidebar.classList.add('closed');
                // Adjust main content
                if (mainContent) {
                    mainContent.style.marginLeft = '0';
                    mainContent.style.width = '100%';
                }
            } else {
                // Open sidebar
                sidebar.classList.remove('closed');
                sidebar.classList.add('active');
                // Adjust main content
                if (mainContent) {
                    mainContent.style.marginLeft = '240px';
                    mainContent.style.width = 'calc(100% - 240px)';
                }
            }
        } else {
            // On mobile, use active class
            sidebar.classList.toggle('active');
            sidebar.classList.remove('closed');
            // Main content doesn't need adjustment on mobile
        }
        
        // Toggle overlay (only needed on mobile/tablet)
        if (overlay && window.innerWidth <= 1024) {
            overlay.classList.toggle('active');
        }
        
        // Update toggle button icon
        if (toggle) {
            const isNowActive = sidebar.classList.contains('active');
            toggle.textContent = isNowActive ? '✕' : '☰';
        }
    }
}

/**
 * Initialize scroll animations
 */
function initScrollAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe all elements with fade-in-on-scroll class
    document.querySelectorAll('.fade-in-on-scroll').forEach(el => {
        observer.observe(el);
    });
    
    // Observe elements with animate-on-scroll class
    document.querySelectorAll('.animate-on-scroll').forEach(el => {
        observer.observe(el);
    });
}

/**
 * Initialize navbar scroll effect
 */
function initNavbarScroll() {
    const navbar = document.getElementById('navbar');
    let lastScroll = 0;
    
    if (navbar) {
        window.addEventListener('scroll', function() {
            const currentScroll = window.pageYOffset;
            
            if (currentScroll > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
            
            lastScroll = currentScroll;
        });
    }
}

/**
 * Initialize lazy loading
 */
function initLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    if (images.length === 0) return;
    
    const imageObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.add('loaded');
                img.classList.remove('lazy-load');
                imageObserver.unobserve(img);
            }
        });
    }, {
        rootMargin: '50px'
    });
    
    images.forEach(img => {
        img.classList.add('lazy-load');
        imageObserver.observe(img);
    });
}

/**
 * Initialize tooltips
 */
function initTooltips() {
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', function(e) {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = this.dataset.tooltip;
            document.body.appendChild(tooltip);
            
            const rect = this.getBoundingClientRect();
            tooltip.style.top = (rect.top - tooltip.offsetHeight - 8) + 'px';
            tooltip.style.left = (rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2)) + 'px';
            
            setTimeout(() => tooltip.classList.add('show'), 10);
        });
        
        element.addEventListener('mouseleave', function() {
            const tooltip = document.querySelector('.tooltip');
            if (tooltip) {
                tooltip.remove();
            }
        });
    });
}

/* Mobile menu functionality removed - using sidebar instead */

/**
 * Show loading spinner
 */
function showLoading(element) {
    if (element) {
        element.innerHTML = '<div class="loading-spinner"></div>';
        element.style.display = 'flex';
        element.style.justifyContent = 'center';
        element.style.alignItems = 'center';
        element.style.minHeight = '200px';
    }
}

/**
 * Hide loading spinner
 */
function hideLoading(element) {
    if (element) {
        const spinner = element.querySelector('.loading-spinner');
        if (spinner) {
            spinner.remove();
        }
    }
}

/**
 * Animate number counting
 */
function animateNumber(element, target, duration = 2000) {
    if (!element) return;
    
    const start = 0;
    const increment = target / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = Math.round(target).toLocaleString();
            clearInterval(timer);
        } else {
            element.textContent = Math.round(current).toLocaleString();
        }
    }, 16);
}

/**
 * Format number with commas
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

/**
 * Debounce function
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Smooth scroll to element
 */
function smoothScrollTo(element, offset = 80) {
    if (typeof element === 'string') {
        element = document.querySelector(element);
    }
    
    if (element) {
        const elementPosition = element.getBoundingClientRect().top;
        const offsetPosition = elementPosition + window.pageYOffset - offset;
        
        window.scrollTo({
            top: offsetPosition,
            behavior: 'smooth'
        });
    }
}
