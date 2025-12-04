/**
 * Main JavaScript file - Professional Edition
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initMobileMenu();
    initSidebar();
    initScrollAnimations();
    initNavbarScroll();
    initLazyLoading();
    initTooltips();
});

/**
 * Initialize mobile menu
 */
function initMobileMenu() {
    // Wait a bit to ensure DOM is fully ready
    setTimeout(function() {
        const toggle = document.getElementById('mobileMenuToggle');
        const nav = document.getElementById('navbarLinks');
        
        if (toggle && nav) {
            // Remove inline onclick to avoid conflicts
            toggle.removeAttribute('onclick');
            
            // Add event listener to the toggle
            toggle.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                const isActive = nav.classList.contains('active');
                
                // Force remove and add to ensure it works
                if (isActive) {
                    // Close menu
                    nav.classList.remove('active');
                    toggle.classList.remove('active');
                    document.body.style.overflow = '';
                    document.body.classList.remove('mobile-menu-open');
                    
                    // Re-enable pointer events on main content
                    const mainContent = document.querySelector('.main-content');
                    if (mainContent) {
                        mainContent.style.pointerEvents = '';
                    }
                    
                    // Remove inline styles when closing
                    nav.style.display = '';
                    nav.style.visibility = '';
                    nav.style.opacity = '';
                    nav.style.transform = '';
                    nav.style.width = '';
                    nav.style.maxWidth = '';
                } else {
                    // Open menu - apply class first
                    nav.classList.add('active');
                    toggle.classList.add('active');
                    document.body.style.overflow = 'hidden';
                    document.body.classList.add('mobile-menu-open');
                    
                    // PREVENTIVELY lower hero section z-index before showing menu
                    const heroSection = document.querySelector('.hero-section');
                    const heroContent = document.querySelector('.hero-content');
                    const mainContent = document.querySelector('.main-content');
                    
                    if (heroSection) {
                        heroSection.style.zIndex = '1';
                        heroSection.style.position = 'relative';
                    }
                    if (heroContent) {
                        heroContent.style.zIndex = '1';
                        heroContent.style.position = 'relative';
                    }
                    // Lower z-index on all hero children
                    const heroChildren = document.querySelectorAll('.hero-section *, .hero-content *');
                    heroChildren.forEach(child => {
                        child.style.zIndex = '1';
                    });
                    
                    // Disable pointer events on main content to prevent interference
                    if (mainContent) {
                        mainContent.style.pointerEvents = 'none';
                    }
                    
                    // IMMEDIATELY apply inline styles to override CSS
                    nav.style.display = 'flex';
                    nav.style.visibility = 'visible';
                    nav.style.opacity = '1';
                    nav.style.position = 'fixed';
                    nav.style.top = '70px';
                    nav.style.left = '0';
                    nav.style.right = '0';
                    nav.style.width = '100vw';
                    nav.style.maxWidth = '100vw';
                    nav.style.zIndex = '99999';
                    nav.style.pointerEvents = 'auto';
                    nav.style.background = 'rgba(15, 23, 42, 0.98)';
                    nav.style.backdropFilter = 'blur(20px)';
                    nav.style.transform = 'translateY(0)';
                    nav.style.margin = '0';
                    nav.style.padding = '1rem';
                    nav.style.flexDirection = 'column';
                    nav.style.alignItems = 'stretch';
                    nav.style.gap = '0.5rem';
                    nav.style.minHeight = '200px'; // Ensure minimum height
                    
                    // Ensure menu is in viewport
                    const viewportHeight = window.innerHeight;
                    const navbarHeight = 70;
                    const maxMenuHeight = viewportHeight - navbarHeight;
                    nav.style.maxHeight = maxMenuHeight + 'px';
                    nav.style.overflowY = 'auto';
                    nav.style.boxSizing = 'border-box';
                    
                    // Force a reflow to ensure styles are applied
                    void nav.offsetHeight;
                    
                    // Verify menu is visible
                    const rect = nav.getBoundingClientRect();
                    const computedStyle = window.getComputedStyle(nav);
                    console.log('=== MENU CONTAINER CHECK ===');
                    console.log('Menu position:', {
                        top: rect.top,
                        left: rect.left,
                        width: rect.width,
                        height: rect.height,
                        viewportHeight: viewportHeight,
                        isInViewport: rect.top >= 0 && rect.left >= 0 && 
                                     rect.bottom <= viewportHeight && 
                                     rect.right <= window.innerWidth
                    });
                    console.log('Menu computed styles:', {
                        display: computedStyle.display,
                        visibility: computedStyle.visibility,
                        opacity: computedStyle.opacity,
                        position: computedStyle.position,
                        zIndex: computedStyle.zIndex,
                        backgroundColor: computedStyle.backgroundColor,
                        background: computedStyle.background,
                        transform: computedStyle.transform,
                        top: computedStyle.top,
                        left: computedStyle.left,
                        width: computedStyle.width,
                        height: computedStyle.height
                    });
                    console.log('Menu actual dimensions:', {
                        offsetWidth: nav.offsetWidth,
                        offsetHeight: nav.offsetHeight,
                        clientWidth: nav.clientWidth,
                        clientHeight: nav.clientHeight,
                        scrollWidth: nav.scrollWidth,
                        scrollHeight: nav.scrollHeight
                    });
                    
                    // Check if menu is actually rendered
                    if (rect.width === 0 || rect.height === 0) {
                        console.error('⚠️ Menu has zero dimensions!');
                        console.error('Forcing minimum dimensions...');
                        nav.style.minHeight = '200px';
                        nav.style.height = 'auto';
                    }
                    if (computedStyle.opacity === '0' || computedStyle.visibility === 'hidden' || computedStyle.display === 'none') {
                        console.error('⚠️ Menu is hidden by CSS!');
                    }
                    if (!computedStyle.backgroundColor || computedStyle.backgroundColor === 'rgba(0, 0, 0, 0)') {
                        console.warn('⚠️ Menu background might be transparent!');
                        nav.style.backgroundColor = 'rgba(15, 23, 42, 0.98)';
                    }
                    
                    // Check for overlapping elements
                    if (rect.width > 0 && rect.height > 0) {
                        const centerX = rect.left + rect.width / 2;
                        const centerY = rect.top + 50; // Check a bit below the top
                        const elementsAtPoint = document.elementsFromPoint(centerX, centerY);
                        const menuElement = elementsAtPoint[0];
                        console.log('Element at menu center:', {
                            tag: menuElement?.tagName,
                            class: menuElement?.className,
                            id: menuElement?.id,
                            isMenu: menuElement === nav || nav.contains(menuElement)
                        });
                        
                        // Check all elements at this point
                        console.log('All elements at menu center (top 5):', elementsAtPoint.slice(0, 5).map(el => ({
                            tag: el.tagName,
                            class: el.className,
                            id: el.id,
                            zIndex: window.getComputedStyle(el).zIndex,
                            isMenu: el === nav || nav.contains(el)
                        })));
                        
                        if (menuElement && menuElement !== nav && !nav.contains(menuElement)) {
                            console.warn('⚠️ Another element is covering the menu!', {
                                element: menuElement.tagName,
                                class: menuElement.className,
                                id: menuElement.id,
                                zIndex: window.getComputedStyle(menuElement).zIndex,
                                position: window.getComputedStyle(menuElement).position
                            });
                            
                            // Check if it's hero section or any of its children
                            const heroSection = menuElement.closest('.hero-section');
                            const heroContent = menuElement.closest('.hero-content');
                            const isHeroRelated = menuElement.classList.contains('hero-section') || 
                                                menuElement.classList.contains('hero-content') ||
                                                menuElement.classList.contains('hero-title') ||
                                                menuElement.classList.contains('hero-subtitle') ||
                                                menuElement.classList.contains('hero-actions') ||
                                                heroSection ||
                                                heroContent;
                            
                            if (isHeroRelated) {
                                console.error('⚠️ HERO SECTION IS OVERLAPPING THE MENU!');
                                console.error('Fixing by lowering hero z-index on ALL elements...');
                                
                                // Fix hero section
                                const hero = document.querySelector('.hero-section');
                                if (hero) {
                                    hero.style.zIndex = '1';
                                    hero.style.position = 'relative';
                                }
                                
                                // Fix hero content
                                const content = document.querySelector('.hero-content');
                                if (content) {
                                    content.style.zIndex = '1';
                                    content.style.position = 'relative';
                                }
                                
                                // Fix ALL children of hero section
                                const heroChildren = document.querySelectorAll('.hero-section *, .hero-content *');
                                heroChildren.forEach(child => {
                                    const childStyle = window.getComputedStyle(child);
                                    if (childStyle.position !== 'static' || childStyle.zIndex !== 'auto') {
                                        child.style.zIndex = '1';
                                    }
                                });
                                
                                // Force a reflow
                                void nav.offsetHeight;
                            }
                        }
                    }
                    
                    console.log('=== END MENU CONTAINER CHECK ===\n');
                    
                    // Ensure all list items are visible
                    const listItems = nav.querySelectorAll('li:not(.desktop-only)');
                    listItems.forEach(li => {
                        li.style.display = 'block';
                        li.style.visibility = 'visible';
                        li.style.opacity = '1';
                        li.style.width = '100%';
                        li.style.margin = '0';
                        li.style.padding = '0';
                        li.style.listStyle = 'none';
                    });
                    
                    // Ensure all links are visible
                    const links = nav.querySelectorAll('a');
                    links.forEach(link => {
                        link.style.display = 'block';
                        link.style.visibility = 'visible';
                        link.style.opacity = '1';
                        link.style.color = 'rgba(255, 255, 255, 0.9)';
                        link.style.width = '100%';
                        link.style.padding = '0.875rem 1rem';
                        link.style.marginBottom = '0.25rem';
                        link.style.textDecoration = 'none';
                        link.style.fontSize = '1rem';
                        link.style.fontWeight = '500';
                    });
                    
                    // Force another reflow after setting children styles
                    void nav.offsetHeight;
                    
                    // Calculate actual content height and set it
                    const contentHeight = Array.from(listItems).reduce((sum, li) => {
                        return sum + (li.offsetHeight || 0);
                    }, 0) + 32; // Add padding
                    if (contentHeight > 0) {
                        nav.style.height = 'auto';
                        nav.style.minHeight = Math.max(200, contentHeight) + 'px';
                    }
                }
                
                // Get list items for debugging
                const listItems = nav.querySelectorAll('li');
                
                // Debug log
                console.log('Menu toggled. Active:', !isActive, 'Nav classes:', nav.className);
                console.log('Nav children count:', nav.children.length);
                console.log('Nav computed display:', window.getComputedStyle(nav).display);
                console.log('Nav computed visibility:', window.getComputedStyle(nav).visibility);
                console.log('Nav computed opacity:', window.getComputedStyle(nav).opacity);
                console.log('=== MOBILE MENU DEBUG ===');
                console.log('List items count:', listItems.length);
                console.log('Expected menu items based on navbar type:');
                
                // Determine navbar type
                const navbar = document.getElementById('navbar');
                const navbarClass = navbar ? navbar.className : 'unknown';
                console.log('Navbar type:', navbarClass);
                
                if (navbarClass.includes('navbar-public')) {
                    console.log('Expected items for PUBLIC navbar:');
                    console.log('  1. Home');
                    console.log('  2. Events');
                    console.log('  3. Gallery');
                    console.log('  4. Feedback');
                    console.log('  5. Login');
                    console.log('  6. Register (button)');
                } else if (navbarClass.includes('navbar-student')) {
                    console.log('Expected items for STUDENT navbar:');
                    console.log('  1. Home');
                    console.log('  2. Events');
                    console.log('  3. My Bookings');
                    console.log('  4. Tickets');
                    console.log('  5. Feedback');
                    console.log('  (User info and Logout are desktop-only)');
                } else if (navbarClass.includes('navbar-admin')) {
                    console.log('Expected items for ADMIN navbar:');
                    console.log('  (Only Logout button, which is desktop-only)');
                }
                
                console.log('\nActual menu items found:');
                listItems.forEach((li, index) => {
                    const liStyle = window.getComputedStyle(li);
                    const link = li.querySelector('a');
                    const linkText = link ? link.textContent.trim() : 'No link';
                    const isDesktopOnly = li.classList.contains('desktop-only');
                    const hasForm = li.querySelector('form');
                    
                    console.log(`  ${index + 1}. ${linkText || (hasForm ? 'Logout form' : 'Empty/Form')} ${isDesktopOnly ? '(desktop-only)' : ''}`);
                    console.log(`     - Display: ${liStyle.display}, Visibility: ${liStyle.visibility}, Opacity: ${liStyle.opacity}`);
                    
                    if (link) {
                        const linkStyle = window.getComputedStyle(link);
                        console.log(`     - Link display: ${linkStyle.display}, color: ${linkStyle.color}`);
                    }
                });
                
                // Check links separately
                const links = nav.querySelectorAll('a');
                console.log('\nAll links found:', links.length);
                links.forEach((link, index) => {
                    const linkStyle = window.getComputedStyle(link);
                    console.log(`  Link ${index + 1}: "${link.textContent.trim()}" - display: ${linkStyle.display}, visibility: ${linkStyle.visibility}, opacity: ${linkStyle.opacity}, color: ${linkStyle.color}`);
                });
                console.log('=== END DEBUG ===\n');
            });
            
            // Close menu when clicking outside
            document.addEventListener('click', function(e) {
                if (nav && toggle && nav.classList.contains('active')) {
                    if (!nav.contains(e.target) && !toggle.contains(e.target)) {
                    nav.classList.remove('active');
                        toggle.classList.remove('active');
                        document.body.style.overflow = '';
                    }
                }
            });
            
            // Close menu when clicking on a link
            const navLinks = nav.querySelectorAll('a');
            navLinks.forEach(link => {
                link.addEventListener('click', function() {
                    nav.classList.remove('active');
                    toggle.classList.remove('active');
                    document.body.style.overflow = '';
                });
            });
        } else {
            console.error('Mobile menu elements not found:', { toggle: !!toggle, nav: !!nav });
        }
    }, 100);
}

/**
 * Initialize sidebar
 */
function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    
    if (sidebar) {
        // Auto-close sidebar on mobile when clicking link
        const sidebarLinks = sidebar.querySelectorAll('.sidebar-link');
        sidebarLinks.forEach(link => {
            link.addEventListener('click', function() {
                if (window.innerWidth <= 1024) {
                    toggleSidebar();
                }
            });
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
    
    if (sidebar) {
        sidebar.classList.toggle('active');
        if (overlay) {
            overlay.classList.toggle('active');
        }
        if (toggle) {
            toggle.textContent = sidebar.classList.contains('active') ? '✕' : '☰';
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

/**
 * Toggle mobile menu (global function - fallback for inline onclick)
 */
function toggleMobileMenu() {
    const toggle = document.getElementById('mobileMenuToggle');
    const nav = document.getElementById('navbarLinks');
    
    if (toggle && nav) {
        const isActive = nav.classList.contains('active');
        
        if (isActive) {
            // Close menu
            nav.classList.remove('active');
            toggle.classList.remove('active');
            document.body.style.overflow = '';
            document.body.classList.remove('mobile-menu-open');
            
            // Re-enable pointer events on main content
            const mainContent = document.querySelector('.main-content');
            if (mainContent) {
                mainContent.style.pointerEvents = '';
            }
            
            // Remove inline styles when closing
            nav.style.display = '';
            nav.style.visibility = '';
            nav.style.opacity = '';
            nav.style.transform = '';
            nav.style.width = '';
            nav.style.maxWidth = '';
        } else {
            // Open menu - apply class first
            nav.classList.add('active');
            toggle.classList.add('active');
            document.body.style.overflow = 'hidden';
            
            // PREVENTIVELY lower hero section z-index before showing menu
            const heroSection = document.querySelector('.hero-section');
            const heroContent = document.querySelector('.hero-content');
            if (heroSection) {
                heroSection.style.zIndex = '1';
                heroSection.style.position = 'relative';
            }
            if (heroContent) {
                heroContent.style.zIndex = '1';
                heroContent.style.position = 'relative';
            }
            // Lower z-index on all hero children
            const heroChildren = document.querySelectorAll('.hero-section *, .hero-content *');
            heroChildren.forEach(child => {
                child.style.zIndex = '1';
            });
            
            // IMMEDIATELY apply inline styles to override CSS
            nav.style.display = 'flex';
            nav.style.visibility = 'visible';
            nav.style.opacity = '1';
            nav.style.position = 'fixed';
            nav.style.top = '70px';
            nav.style.left = '0';
            nav.style.right = '0';
            nav.style.width = '100vw';
            nav.style.maxWidth = '100vw';
            nav.style.zIndex = '99999';
            nav.style.pointerEvents = 'auto';
            nav.style.background = 'rgba(15, 23, 42, 0.98)';
            nav.style.backdropFilter = 'blur(20px)';
            nav.style.transform = 'translateY(0)';
            nav.style.margin = '0';
            nav.style.padding = '1rem';
            
            // Ensure menu is in viewport
            const viewportHeight = window.innerHeight;
            const navbarHeight = 70;
            const maxMenuHeight = viewportHeight - navbarHeight;
            nav.style.maxHeight = maxMenuHeight + 'px';
            nav.style.overflowY = 'auto';
            
            // Force a reflow
            void nav.offsetHeight;
            
            // Verify menu is visible
            const rect = nav.getBoundingClientRect();
            const computedStyle = window.getComputedStyle(nav);
            console.log('=== MENU CONTAINER CHECK (Fallback) ===');
            console.log('Menu position:', {
                top: rect.top,
                left: rect.left,
                width: rect.width,
                height: rect.height,
                viewportHeight: viewportHeight,
                isInViewport: rect.top >= 0 && rect.left >= 0 && 
                             rect.bottom <= viewportHeight && 
                             rect.right <= window.innerWidth
            });
            console.log('Menu computed styles:', {
                display: computedStyle.display,
                visibility: computedStyle.visibility,
                opacity: computedStyle.opacity,
                position: computedStyle.position,
                zIndex: computedStyle.zIndex,
                backgroundColor: computedStyle.backgroundColor,
                transform: computedStyle.transform
            });
            console.log('=== END MENU CONTAINER CHECK ===\n');
            
            // Ensure all list items are visible
            const listItems = nav.querySelectorAll('li:not(.desktop-only)');
            listItems.forEach(li => {
                li.style.display = 'block';
                li.style.visibility = 'visible';
                li.style.opacity = '1';
            });
            
            // Ensure all links are visible
            const links = nav.querySelectorAll('a');
            links.forEach(link => {
                link.style.display = 'block';
                link.style.visibility = 'visible';
                link.style.opacity = '1';
                link.style.color = 'rgba(255, 255, 255, 0.9)';
            });
        }
    }
    return false; // Prevent default behavior
}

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
