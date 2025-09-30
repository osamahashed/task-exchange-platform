// Courses JavaScript

document.addEventListener('DOMContentLoaded', function() {
    initializeEnrollmentButtons();
    initializeFilterTags();
    initializeSearchForm();
    initializeModals();
});

// Enrollment functionality
function initializeEnrollmentButtons() {
    const enrollButtons = document.querySelectorAll('.enroll-btn');
    
    enrollButtons.forEach(button => {
        button.addEventListener('click', function() {
            const courseId = this.dataset.courseId;
            showEnrollmentModal(courseId);
        });
    });
}

function showEnrollmentModal(courseId) {
    const modal = document.getElementById('enrollmentModal');
    const confirmBtn = document.getElementById('confirmEnroll');
    
    modal.style.display = 'block';
    
    confirmBtn.onclick = function() {
        enrollInCourse(courseId);
    };
}

function enrollInCourse(courseId) {
    const button = document.querySelector(`[data-course-id="${courseId}"]`);
    const originalText = button.innerHTML;
    
    // Show loading state
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> جاري التسجيل...';
    button.disabled = true;
    
    // Make AJAX request
    fetch(`/courses/${courseId}/enroll/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCsrfToken(),
            'Content-Type': 'application/json',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update button to show enrolled state
            button.innerHTML = '<i class="fas fa-check-circle"></i> مسجل - عرض الدورة';
            button.className = 'btn btn-success btn-full';
            button.onclick = function() {
                window.location.href = `/courses/${courseId}/`;
            };
            
            showNotification('تم التسجيل في الدورة بنجاح!', 'success');
        } else {
            throw new Error(data.error || 'حدث خطأ أثناء التسجيل');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        button.innerHTML = originalText;
        button.disabled = false;
        showNotification(error.message || 'حدث خطأ أثناء التسجيل', 'error');
    })
    .finally(() => {
        closeModal();
    });
}

// Filter tags functionality
function initializeFilterTags() {
    const filterTags = document.querySelectorAll('.filter-tag');
    
    filterTags.forEach(tag => {
        tag.addEventListener('click', function() {
            // Remove active class from all tags
            filterTags.forEach(t => t.classList.remove('active'));
            
            // Add active class to clicked tag
            this.classList.add('active');
            
            // Filter courses (you can implement actual filtering logic here)
            const category = this.textContent.trim();
            filterCourses(category);
        });
    });
}

function filterCourses(category) {
    const courseCards = document.querySelectorAll('.course-card');
    
    courseCards.forEach(card => {
        if (category === 'الكل') {
            card.style.display = 'block';
            card.style.animation = 'fadeIn 0.3s ease';
        } else {
            // This is a simple example - you'd implement actual filtering logic
            const courseCategory = card.querySelector('.course-category')?.textContent;
            if (courseCategory && courseCategory.includes(category)) {
                card.style.display = 'block';
                card.style.animation = 'fadeIn 0.3s ease';
            } else {
                card.style.display = 'none';
            }
        }
    });
}

// Search form functionality
function initializeSearchForm() {
    const searchForm = document.querySelector('.search-form');
    const searchInput = document.querySelector('.search-input');
    
    if (searchForm) {
        searchForm.addEventListener('submit', function(e) {
            const query = searchInput.value.trim();
            if (!query) {
                e.preventDefault();
                showNotification('يرجى إدخال كلمة للبحث', 'warning');
            }
        });
    }
    
    // Real-time search (debounced)
    if (searchInput) {
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                performRealTimeSearch(this.value);
            }, 500);
        });
    }
}

function performRealTimeSearch(query) {
    if (query.length < 2) return;
    
    const courseCards = document.querySelectorAll('.course-card');
    
    courseCards.forEach(card => {
        const courseName = card.querySelector('.course-header h3').textContent.toLowerCase();
        const courseDescription = card.querySelector('.course-description').textContent.toLowerCase();
        const teacherName = card.querySelector('.course-teacher span').textContent.toLowerCase();
        
        const searchTerm = query.toLowerCase();
        
        if (courseName.includes(searchTerm) || 
            courseDescription.includes(searchTerm) || 
            teacherName.includes(searchTerm)) {
            card.style.display = 'block';
            highlightSearchTerm(card, searchTerm);
        } else {
            card.style.display = 'none';
        }
    });
}

function highlightSearchTerm(card, term) {
    // Simple highlighting - you can make this more sophisticated
    const elements = card.querySelectorAll('h3, .course-description, .course-teacher span');
    
    elements.forEach(element => {
        const text = element.textContent;
        const regex = new RegExp(`(${term})`, 'gi');
        const highlightedText = text.replace(regex, '<mark>$1</mark>');
        
        if (highlightedText !== text) {
            element.innerHTML = highlightedText;
        }
    });
}

// Modal functionality
function initializeModals() {
    const modals = document.querySelectorAll('.modal');
    
    modals.forEach(modal => {
        const closeBtn = modal.querySelector('.modal-close');
        
        if (closeBtn) {
            closeBtn.addEventListener('click', closeModal);
        }
        
        // Close modal when clicking outside
        modal.addEventListener('click', function(e) {
            if (e.target === this) {
                closeModal();
            }
        });
    });
    
    // Close modal with Escape key
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeModal();
        }
    });
}

function closeModal() {
    const modals = document.querySelectorAll('.modal');
    modals.forEach(modal => {
        modal.style.display = 'none';
    });
}

// Utility functions
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value || 
           document.querySelector('meta[name="csrf-token"]')?.getAttribute('content') || '';
}

function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
        </div>
        <button class="notification-close">&times;</button>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Show notification
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        hideNotification(notification);
    }, 5000);
    
    // Close button functionality
    notification.querySelector('.notification-close').addEventListener('click', () => {
        hideNotification(notification);
    });
}

function hideNotification(notification) {
    notification.classList.remove('show');
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 300);
}

function getNotificationIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        warning: 'exclamation-triangle',
        info: 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// Add notification styles
const notificationStyles = `
    .notification {
        position: fixed;
        top: 20px;
        right: 20px;
        background: white;
        border-radius: 10px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        padding: 1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        min-width: 300px;
        z-index: 1001;
        transform: translateX(100%);
        transition: transform 0.3s ease;
    }
    
    .notification.show {
        transform: translateX(0);
    }
    
    .notification-content {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .notification-success {
        border-left: 4px solid #48bb78;
    }
    
    .notification-success i {
        color: #48bb78;
    }
    
    .notification-error {
        border-left: 4px solid #f56565;
    }
    
    .notification-error i {
        color: #f56565;
    }
    
    .notification-warning {
        border-left: 4px solid #ed8936;
    }
    
    .notification-warning i {
        color: #ed8936;
    }
    
    .notification-info {
        border-left: 4px solid #4299e1;
    }
    
    .notification-info i {
        color: #4299e1;
    }
    
    .notification-close {
        background: none;
        border: none;
        font-size: 1.2rem;
        cursor: pointer;
        color: #a0aec0;
        margin-right: 0.5rem;
    }
    
    .notification-close:hover {
        color: #4a5568;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    mark {
        background: #ffd700;
        padding: 0.1rem 0.2rem;
        border-radius: 3px;
    }
`;

// Add styles to head
const styleSheet = document.createElement('style');
styleSheet.textContent = notificationStyles;
document.head.appendChild(styleSheet);

// Course card hover effects
document.addEventListener('DOMContentLoaded', function() {
    const courseCards = document.querySelectorAll('.course-card');
    
    courseCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
});

