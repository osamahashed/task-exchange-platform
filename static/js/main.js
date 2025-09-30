// Main JavaScript for Task Exchange Platform

// Global TaskExchange object
const TaskExchange = {
    config: {
        apiBaseUrl: '/api/',
        csrfToken: null,
        currentUser: null,
        notifications: {
            duration: 5000,
            position: 'top-right'
        }
    },
    
    // Initialize the application
    init() {
        this.setupCSRF();
        this.setupEventListeners();
        this.setupMobileMenu();
        this.setupNotifications();
        this.setupFormValidation();
        this.setupAjaxDefaults();
        this.loadUserData();
        this.setupFileUploads();
        this.setupSearchFunctionality();
        this.setupLoadingStates();
        
        console.log('Task Exchange Platform initialized');
    },
    
    // Setup CSRF token for Django
    setupCSRF() {
        const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
                         document.querySelector('meta[name="csrf-token"]')?.getAttribute('content') ||
                         this.getCookie('csrftoken');
        
        if (csrfToken) {
            this.config.csrfToken = csrfToken;
        }
    },
    
    // Get cookie value
    getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    },
    
    // Setup global event listeners
    setupEventListeners() {
        // Smooth scrolling for anchor links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
        
        // Auto-hide alerts
        this.setupAutoHideAlerts();
        
        // Setup tooltips
        this.setupTooltips();
        
        // Setup keyboard shortcuts
        this.setupKeyboardShortcuts();
        
        // Setup delete confirmations
        this.setupDeleteConfirmations();
    },
    
    // Setup mobile menu functionality
    setupMobileMenu() {
        const mobileToggle = document.querySelector('.mobile-menu-toggle');
        const navMenu = document.querySelector('.navbar-nav');
        
        if (mobileToggle && navMenu) {
            mobileToggle.addEventListener('click', () => {
                navMenu.classList.toggle('active');
                mobileToggle.classList.toggle('active');
                
                // Update aria-expanded for accessibility
                const isExpanded = navMenu.classList.contains('active');
                mobileToggle.setAttribute('aria-expanded', isExpanded);
            });
            
            // Close menu when clicking outside
            document.addEventListener('click', (e) => {
                if (!mobileToggle.contains(e.target) && !navMenu.contains(e.target)) {
                    navMenu.classList.remove('active');
                    mobileToggle.classList.remove('active');
                    mobileToggle.setAttribute('aria-expanded', 'false');
                }
            });
            
            // Close menu on escape key
            document.addEventListener('keydown', (e) => {
                if (e.key === 'Escape' && navMenu.classList.contains('active')) {
                    navMenu.classList.remove('active');
                    mobileToggle.classList.remove('active');
                    mobileToggle.setAttribute('aria-expanded', 'false');
                }
            });
        }
    },
    
    // Setup notification system
    setupNotifications() {
        // Create notification container if it doesn't exist
        if (!document.querySelector('.notification-container')) {
            const container = document.createElement('div');
            container.className = 'notification-container';
            document.body.appendChild(container);
        }
        
        // Auto-refresh notifications
        this.refreshNotifications();
        setInterval(() => this.refreshNotifications(), 30000);
        
        // Setup notification click handlers
        this.setupNotificationHandlers();
    },
    
    // Refresh notifications count
    async refreshNotifications() {
        try {
            const response = await fetch('/api/notifications/count/');
            if (response.ok) {
                const data = await response.json();
                const badge = document.querySelector('.notification-badge');
                if (badge) {
                    if (data.count > 0) {
                        badge.textContent = data.count;
                        badge.style.display = 'inline';
                    } else {
                        badge.style.display = 'none';
                    }
                }
            }
        } catch (error) {
            console.log('Error fetching notifications:', error);
        }
    },
    
    // Setup notification click handlers
    setupNotificationHandlers() {
        document.addEventListener('click', async (e) => {
            const notificationItem = e.target.closest('.notification-item');
            if (notificationItem) {
                const notificationId = notificationItem.getAttribute('data-notification-id');
                if (notificationId) {
                    try {
                        const response = await fetch(`/api/notifications/${notificationId}/mark-read/`, {
                            method: 'POST',
                            headers: {
                                'X-CSRFToken': this.config.csrfToken,
                                'Content-Type': 'application/json',
                            },
                        });
                        
                        if (response.ok) {
                            notificationItem.classList.remove('unread');
                            notificationItem.classList.add('read');
                        }
                    } catch (error) {
                        console.log('Error marking notification as read:', error);
                    }
                }
            }
        });
    },
    
    // Show notification
    showNotification(message, type = 'info', duration = null) {
        const container = document.querySelector('.notification-container');
        if (!container) return;
        
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <i class="fas fa-${this.getNotificationIcon(type)}"></i>
                <span class="notification-message">${message}</span>
            </div>
            <button class="notification-close" aria-label="إغلاق الإشعار">
                <i class="fas fa-times"></i>
            </button>
        `;
        
        container.appendChild(notification);
        
        // Show notification with animation
        requestAnimationFrame(() => {
            notification.classList.add('show');
        });
        
        // Setup close button
        const closeBtn = notification.querySelector('.notification-close');
        closeBtn.addEventListener('click', () => {
            this.hideNotification(notification);
        });
        
        // Auto-hide notification
        const hideAfter = duration || this.config.notifications.duration;
        setTimeout(() => {
            this.hideNotification(notification);
        }, hideAfter);
        
        return notification;
    },
    
    // Hide notification
    hideNotification(notification) {
        notification.classList.add('hiding');
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    },
    
    // Get notification icon based on type
    getNotificationIcon(type) {
        const icons = {
            success: 'check-circle',
            error: 'exclamation-circle',
            warning: 'exclamation-triangle',
            info: 'info-circle'
        };
        return icons[type] || 'info-circle';
    },
    
    // Setup auto-hide alerts
    setupAutoHideAlerts() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            // Add close button if not present
            if (!alert.querySelector('.alert-close')) {
                const closeBtn = document.createElement('button');
                closeBtn.className = 'alert-close';
                closeBtn.innerHTML = '<i class="fas fa-times"></i>';
                closeBtn.setAttribute('aria-label', 'إغلاق التنبيه');
                alert.appendChild(closeBtn);
                
                closeBtn.addEventListener('click', () => {
                    alert.style.opacity = '0';
                    alert.style.transform = 'translateY(-10px)';
                    setTimeout(() => {
                        alert.remove();
                    }, 300);
                });
            }
            
            // Auto-hide after 5 seconds
            setTimeout(() => {
                if (alert.parentNode) {
                    alert.style.opacity = '0';
                    alert.style.transform = 'translateY(-10px)';
                    setTimeout(() => {
                        alert.remove();
                    }, 300);
                }
            }, 5000);
        });
    },
    
    // Setup tooltips
    setupTooltips() {
        const tooltipElements = document.querySelectorAll('[data-tooltip]');
        
        tooltipElements.forEach(element => {
            element.addEventListener('mouseenter', (e) => {
                this.showTooltip(e.target, e.target.getAttribute('data-tooltip'));
            });
            
            element.addEventListener('mouseleave', () => {
                this.hideTooltip();
            });
        });
    },
    
    // Show tooltip
    showTooltip(element, text) {
        const tooltip = document.createElement('div');
        tooltip.className = 'tooltip';
        tooltip.textContent = text;
        document.body.appendChild(tooltip);
        
        const rect = element.getBoundingClientRect();
        tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
        tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
        
        requestAnimationFrame(() => {
            tooltip.classList.add('show');
        });
    },
    
    // Hide tooltip
    hideTooltip() {
        const tooltip = document.querySelector('.tooltip');
        if (tooltip) {
            tooltip.remove();
        }
    },
    
    // Setup keyboard shortcuts
    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + K for search
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                const searchInput = document.querySelector('.search-input, #search-input');
                if (searchInput) {
                    searchInput.focus();
                }
            }
            
            // Escape to close modals
            if (e.key === 'Escape') {
                const openModal = document.querySelector('.modal.show');
                if (openModal) {
                    this.closeModal(openModal);
                }
            }
        });
    },
    
    // Setup delete confirmations
    setupDeleteConfirmations() {
        document.addEventListener('click', (e) => {
            const deleteBtn = e.target.closest('.btn-delete');
            if (deleteBtn) {
                e.preventDefault();
                const itemName = deleteBtn.getAttribute('data-item-name') || 'هذا العنصر';
                
                if (confirm(`هل أنت متأكد من حذف ${itemName}؟`)) {
                    const form = deleteBtn.closest('form');
                    if (form) {
                        form.submit();
                    } else if (deleteBtn.href) {
                        window.location.href = deleteBtn.href;
                    }
                }
            }
        });
    },
    
    // Setup form validation
    setupFormValidation() {
        const forms = document.querySelectorAll('form[data-validate], .needs-validation');
        
        forms.forEach(form => {
            form.addEventListener('submit', (e) => {
                if (!this.validateForm(form)) {
                    e.preventDefault();
                    e.stopPropagation();
                }
                form.classList.add('was-validated');
            });
            
            // Real-time validation
            const inputs = form.querySelectorAll('input, textarea, select');
            inputs.forEach(input => {
                input.addEventListener('blur', () => {
                    this.validateField(input);
                });
                
                input.addEventListener('input', () => {
                    this.clearFieldError(input);
                });
            });
        });
    },
    
    // Validate form
    validateForm(form) {
        let isValid = true;
        const inputs = form.querySelectorAll('input[required], textarea[required], select[required]');
        
        inputs.forEach(input => {
            if (!this.validateField(input)) {
                isValid = false;
            }
        });
        
        return isValid && form.checkValidity();
    },
    
    // Validate individual field
    validateField(input) {
        const value = input.value.trim();
        const type = input.type;
        
        this.clearFieldError(input);
        
        // Required field check
        if (input.hasAttribute('required') && !value) {
            this.showFieldError(input, 'هذا الحقل مطلوب');
            return false;
        }
        
        // Email validation
        if (type === 'email' && value) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(value)) {
                this.showFieldError(input, 'يرجى إدخال بريد إلكتروني صحيح');
                return false;
            }
        }
        
        // Password validation
        if (type === 'password' && value && input.name.includes('password')) {
            if (value.length < 8) {
                this.showFieldError(input, 'كلمة المرور يجب أن تكون 8 أحرف على الأقل');
                return false;
            }
        }
        
        // Custom validation patterns
        const pattern = input.getAttribute('data-pattern');
        if (pattern && value) {
            const regex = new RegExp(pattern);
            if (!regex.test(value)) {
                const errorMsg = input.getAttribute('data-error') || 'تنسيق غير صحيح';
                this.showFieldError(input, errorMsg);
                return false;
            }
        }
        
        return true;
    },
    
    // Show field error
    showFieldError(input, message) {
        this.clearFieldError(input);
        
        input.classList.add('error');
        
        const errorDiv = document.createElement('div');
        errorDiv.className = 'field-error';
        errorDiv.innerHTML = `<i class="fas fa-exclamation-circle"></i> ${message}`;
        
        input.parentNode.appendChild(errorDiv);
    },
    
    // Clear field error
    clearFieldError(input) {
        input.classList.remove('error');
        
        const existingError = input.parentNode.querySelector('.field-error');
        if (existingError) {
            existingError.remove();
        }
    },
    
    // Setup file uploads
    setupFileUploads() {
        const fileInputs = document.querySelectorAll('input[type="file"]');
        fileInputs.forEach(input => {
            input.addEventListener('change', (e) => {
                const file = e.target.files[0];
                if (file) {
                    this.displayFileInfo(input, file);
                }
            });
        });
    },
    
    // Display file information
    displayFileInfo(input, file) {
        const fileName = file.name;
        const fileSize = this.formatFileSize(file.size);
        
        let fileInfo = input.parentNode.querySelector('.file-info');
        if (!fileInfo) {
            fileInfo = document.createElement('div');
            fileInfo.className = 'file-info mt-2 text-muted small';
            input.parentNode.appendChild(fileInfo);
        }
        
        fileInfo.innerHTML = `
            <i class="fas fa-file me-1"></i>
            ${fileName} (${fileSize})
        `;
    },
    
    // Format file size
    formatFileSize(bytes) {
        if (bytes === 0) return '0 بايت';
        
        const k = 1024;
        const sizes = ['بايت', 'كيلوبايت', 'ميجابايت', 'جيجابايت'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },
    
    // Setup search functionality
    setupSearchFunctionality() {
        const searchInput = document.querySelector('#search-input, .search-input');
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', () => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    const query = searchInput.value.trim();
                    if (query.length >= 2) {
                        this.performSearch(query);
                    }
                }, 300);
            });
        }
    },
    
    // Perform search
    performSearch(query) {
        console.log('Searching for:', query);
        // Implement actual search logic here
    },
    
    // Setup loading states
    setupLoadingStates() {
        document.addEventListener('click', (e) => {
            const loadingBtn = e.target.closest('.btn-loading');
            if (loadingBtn) {
                this.showLoading(loadingBtn);
                
                // Re-enable after 5 seconds (fallback)
                setTimeout(() => {
                    this.hideLoading(loadingBtn);
                }, 5000);
            }
        });
    },
    
    // Setup AJAX defaults
    setupAjaxDefaults() {
        // Add CSRF token to all fetch requests
        const originalFetch = window.fetch;
        window.fetch = (url, options = {}) => {
            if (this.config.csrfToken) {
                options.headers = options.headers || {};
                options.headers['X-CSRFToken'] = this.config.csrfToken;
            }
            return originalFetch(url, options);
        };
    },
    
    // Load user data
    async loadUserData() {
        try {
            const response = await fetch('/api/user/current/');
            if (response.ok) {
                this.config.currentUser = await response.json();
                this.updateUserInterface();
            }
        } catch (error) {
            console.log('Could not load user data:', error);
        }
    },
    
    // Update user interface based on user data
    updateUserInterface() {
        if (this.config.currentUser) {
            const userElements = document.querySelectorAll('[data-user-info]');
            userElements.forEach(element => {
                const info = element.getAttribute('data-user-info');
                if (this.config.currentUser[info]) {
                    element.textContent = this.config.currentUser[info];
                }
            });
        }
    },
    
    // Modal utilities
    openModal(modalId) {
        const modal = document.getElementById(modalId);
        if (modal) {
            modal.classList.add('show');
            modal.style.display = 'block';
            document.body.classList.add('modal-open');
            
            // Focus management
            const firstFocusable = modal.querySelector('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
            if (firstFocusable) {
                firstFocusable.focus();
            }
        }
    },
    
    closeModal(modal) {
        if (typeof modal === 'string') {
            modal = document.getElementById(modal);
        }
        
        if (modal) {
            modal.classList.remove('show');
            modal.style.display = 'none';
            document.body.classList.remove('modal-open');
        }
    },
    
    // Loading state management
    showLoading(element, text = 'جاري التحميل...') {
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element) {
            element.classList.add('loading');
            element.setAttribute('data-original-text', element.innerHTML);
            element.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${text}`;
            element.disabled = true;
        }
    },
    
    hideLoading(element) {
        if (typeof element === 'string') {
            element = document.querySelector(element);
        }
        
        if (element) {
            element.classList.remove('loading');
            const originalText = element.getAttribute('data-original-text');
            if (originalText) {
                element.innerHTML = originalText;
                element.removeAttribute('data-original-text');
            }
            element.disabled = false;
        }
    },
    
    // Format date for display
    formatDate(date, options = {}) {
        const defaultOptions = {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        };
        
        return new Intl.DateTimeFormat('ar-SA', { ...defaultOptions, ...options }).format(new Date(date));
    },
    
    // Format time for display
    formatTime(date) {
        return new Intl.DateTimeFormat('ar-SA', {
            hour: '2-digit',
            minute: '2-digit'
        }).format(new Date(date));
    },
    
    // Get relative time
    getRelativeTime(date) {
        const now = new Date();
        const past = new Date(date);
        const diffInSeconds = Math.floor((now - past) / 1000);
        
        if (diffInSeconds < 60) return 'الآن';
        if (diffInSeconds < 3600) return `منذ ${Math.floor(diffInSeconds / 60)} دقيقة`;
        if (diffInSeconds < 86400) return `منذ ${Math.floor(diffInSeconds / 3600)} ساعة`;
        if (diffInSeconds < 2592000) return `منذ ${Math.floor(diffInSeconds / 86400)} يوم`;
        
        return this.formatDate(date);
    },
    
    // Utility functions
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    TaskExchange.init();
});

// Export for use in other modules
window.TaskExchange = TaskExchange;

