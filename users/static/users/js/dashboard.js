// Dashboard JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
});

function initializeDashboard() {
    setupStatCards();
    setupActivityFeed();
    setupQuickActions();
    setupDataRefresh();
    setupCharts();
    setupNotificationCenter();
    
    console.log('Dashboard initialized');
}

// Setup stat cards with animations
function setupStatCards() {
    const statCards = document.querySelectorAll('.stat-card');
    
    // Animate numbers on load
    statCards.forEach((card, index) => {
        const numberElement = card.querySelector('h3');
        if (numberElement) {
            const finalNumber = parseInt(numberElement.textContent) || 0;
            animateNumber(numberElement, 0, finalNumber, 1000 + (index * 200));
        }
        
        // Add hover effects
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px) scale(1.02)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0) scale(1)';
        });
    });
}

// Animate number counting
function animateNumber(element, start, end, duration) {
    const startTime = performance.now();
    
    function updateNumber(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        
        // Easing function for smooth animation
        const easeOutQuart = 1 - Math.pow(1 - progress, 4);
        const current = Math.floor(start + (end - start) * easeOutQuart);
        
        element.textContent = current.toLocaleString('ar-SA');
        
        if (progress < 1) {
            requestAnimationFrame(updateNumber);
        } else {
            element.textContent = end.toLocaleString('ar-SA');
        }
    }
    
    requestAnimationFrame(updateNumber);
}

// Setup activity feed
function setupActivityFeed() {
    const activityItems = document.querySelectorAll('.activity-item');
    
    // Add click handlers for activity items
    activityItems.forEach(item => {
        item.addEventListener('click', function() {
            const link = this.getAttribute('data-link');
            if (link) {
                window.location.href = link;
            }
        });
        
        // Add hover effect
        item.addEventListener('mouseenter', function() {
            this.style.backgroundColor = '#edf2f7';
            this.style.transform = 'translateX(5px)';
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '#f7fafc';
            this.style.transform = 'translateX(0)';
        });
    });
    
    // Auto-refresh activity feed
    setInterval(refreshActivityFeed, 60000); // Every minute
}

// Refresh activity feed
async function refreshActivityFeed() {
    try {
        const response = await fetch('/api/dashboard/activity/');
        if (response.ok) {
            const data = await response.json();
            updateActivityFeed(data.activities);
        }
    } catch (error) {
        console.log('Error refreshing activity feed:', error);
    }
}

// Update activity feed with new data
function updateActivityFeed(activities) {
    const activityList = document.querySelector('.activity-list');
    if (!activityList || !activities) return;
    
    // Clear existing activities
    activityList.innerHTML = '';
    
    // Add new activities
    activities.forEach(activity => {
        const activityItem = createActivityItem(activity);
        activityList.appendChild(activityItem);
    });
}

// Create activity item element
function createActivityItem(activity) {
    const item = document.createElement('div');
    item.className = 'activity-item';
    item.innerHTML = `
        <div class="activity-icon">
            <i class="fas fa-${activity.icon}"></i>
        </div>
        <div class="activity-content">
            <p>${activity.message}</p>
            <span class="activity-time">${TaskExchange.getRelativeTime(activity.created_at)}</span>
        </div>
    `;
    
    if (activity.link) {
        item.setAttribute('data-link', activity.link);
        item.style.cursor = 'pointer';
    }
    
    return item;
}

// Setup quick actions
function setupQuickActions() {
    const quickActionBtns = document.querySelectorAll('.quick-action-btn');
    
    quickActionBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            const action = this.getAttribute('data-action');
            handleQuickAction(action, this);
        });
    });
}

// Handle quick actions
function handleQuickAction(action, button) {
    switch (action) {
        case 'create_course':
            window.location.href = '/courses/create/';
            break;
        case 'create_assignment':
            window.location.href = '/assignments/create/';
            break;
        case 'view_submissions':
            window.location.href = '/submissions/';
            break;
        case 'send_message':
            openMessageModal();
            break;
        default:
            console.log('Unknown action:', action);
    }
}

// Setup data refresh functionality
function setupDataRefresh() {
    const refreshBtn = document.querySelector('.refresh-dashboard');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', function() {
            refreshDashboardData();
        });
    }
    
    // Auto-refresh every 5 minutes
    setInterval(refreshDashboardData, 300000);
}

// Refresh dashboard data
async function refreshDashboardData() {
    const refreshBtn = document.querySelector('.refresh-dashboard');
    if (refreshBtn) {
        TaskExchange.showLoading(refreshBtn, 'جاري التحديث...');
    }
    
    try {
        const response = await fetch('/api/dashboard/data/');
        if (response.ok) {
            const data = await response.json();
            updateDashboardData(data);
            TaskExchange.showNotification('تم تحديث البيانات بنجاح', 'success');
        }
    } catch (error) {
        console.error('Error refreshing dashboard:', error);
        TaskExchange.showNotification('حدث خطأ أثناء تحديث البيانات', 'error');
    } finally {
        if (refreshBtn) {
            TaskExchange.hideLoading(refreshBtn);
        }
    }
}

// Update dashboard data
function updateDashboardData(data) {
    // Update stat cards
    if (data.stats) {
        Object.keys(data.stats).forEach(key => {
            const statElement = document.querySelector(`[data-stat="${key}"]`);
            if (statElement) {
                const currentValue = parseInt(statElement.textContent) || 0;
                const newValue = data.stats[key];
                if (currentValue !== newValue) {
                    animateNumber(statElement, currentValue, newValue, 800);
                }
            }
        });
    }
    
    // Update activity feed
    if (data.activities) {
        updateActivityFeed(data.activities);
    }
    
    // Update recent items
    if (data.recent_assignments) {
        updateRecentAssignments(data.recent_assignments);
    }
    
    if (data.recent_courses) {
        updateRecentCourses(data.recent_courses);
    }
}

// Setup charts (if chart library is available)
function setupCharts() {
    // Progress chart
    const progressChart = document.getElementById('progressChart');
    if (progressChart && typeof Chart !== 'undefined') {
        createProgressChart(progressChart);
    }
    
    // Activity chart
    const activityChart = document.getElementById('activityChart');
    if (activityChart && typeof Chart !== 'undefined') {
        createActivityChart(activityChart);
    }
}

// Create progress chart
function createProgressChart(canvas) {
    const ctx = canvas.getContext('2d');
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['مكتملة', 'قيد التنفيذ', 'متأخرة'],
            datasets: [{
                data: [65, 25, 10],
                backgroundColor: [
                    '#48bb78',
                    '#4299e1',
                    '#f56565'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                }
            }
        }
    });
}

// Create activity chart
function createActivityChart(canvas) {
    const ctx = canvas.getContext('2d');
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'],
            datasets: [{
                label: 'النشاط اليومي',
                data: [12, 19, 15, 25, 22, 18, 20],
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(0, 0, 0, 0.1)'
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// Setup notification center
function setupNotificationCenter() {
    const notificationToggle = document.querySelector('.notification-toggle');
    const notificationPanel = document.querySelector('.notification-panel');
    
    if (notificationToggle && notificationPanel) {
        notificationToggle.addEventListener('click', function(e) {
            e.preventDefault();
            toggleNotificationPanel();
        });
        
        // Close panel when clicking outside
        document.addEventListener('click', function(e) {
            if (!notificationPanel.contains(e.target) && !notificationToggle.contains(e.target)) {
                closeNotificationPanel();
            }
        });
    }
}

// Toggle notification panel
function toggleNotificationPanel() {
    const panel = document.querySelector('.notification-panel');
    if (panel) {
        panel.classList.toggle('show');
        
        if (panel.classList.contains('show')) {
            loadNotifications();
        }
    }
}

// Close notification panel
function closeNotificationPanel() {
    const panel = document.querySelector('.notification-panel');
    if (panel) {
        panel.classList.remove('show');
    }
}

// Load notifications
async function loadNotifications() {
    const notificationList = document.querySelector('.notification-list');
    if (!notificationList) return;
    
    try {
        const response = await fetch('/api/notifications/');
        if (response.ok) {
            const data = await response.json();
            displayNotifications(data.notifications);
        }
    } catch (error) {
        console.error('Error loading notifications:', error);
    }
}

// Display notifications
function displayNotifications(notifications) {
    const notificationList = document.querySelector('.notification-list');
    if (!notificationList) return;
    
    notificationList.innerHTML = '';
    
    if (notifications.length === 0) {
        notificationList.innerHTML = `
            <div class="empty-notifications">
                <i class="fas fa-bell-slash"></i>
                <p>لا توجد إشعارات جديدة</p>
            </div>
        `;
        return;
    }
    
    notifications.forEach(notification => {
        const item = createNotificationItem(notification);
        notificationList.appendChild(item);
    });
}

// Create notification item
function createNotificationItem(notification) {
    const item = document.createElement('div');
    item.className = `notification-item ${notification.is_read ? 'read' : 'unread'}`;
    item.setAttribute('data-notification-id', notification.id);
    
    item.innerHTML = `
        <div class="notification-icon">
            <i class="fas fa-${getNotificationTypeIcon(notification.type)}"></i>
        </div>
        <div class="notification-content">
            <h6>${notification.title}</h6>
            <p>${notification.message}</p>
            <span class="notification-time">${TaskExchange.getRelativeTime(notification.created_at)}</span>
        </div>
        ${!notification.is_read ? '<div class="notification-dot"></div>' : ''}
    `;
    
    return item;
}

// Get notification type icon
function getNotificationTypeIcon(type) {
    const icons = {
        assignment: 'tasks',
        submission: 'file-alt',
        grade: 'star',
        message: 'envelope',
        course: 'graduation-cap',
        system: 'cog'
    };
    return icons[type] || 'bell';
}

// Update recent assignments
function updateRecentAssignments(assignments) {
    const container = document.querySelector('.assignments-list');
    if (!container) return;
    
    container.innerHTML = '';
    
    assignments.forEach(assignment => {
        const item = document.createElement('div');
        item.className = 'assignment-item';
        item.innerHTML = `
            <div class="assignment-info">
                <h4>${assignment.title}</h4>
                <p class="course-name">${assignment.course_name}</p>
            </div>
            <div class="assignment-meta">
                <span class="due-date">
                    <i class="fas fa-clock"></i>
                    ${TaskExchange.formatDate(assignment.due_date)}
                </span>
            </div>
        `;
        
        item.addEventListener('click', () => {
            window.location.href = `/assignments/${assignment.id}/`;
        });
        
        container.appendChild(item);
    });
}

// Update recent courses
function updateRecentCourses(courses) {
    const container = document.querySelector('.courses-grid');
    if (!container) return;
    
    container.innerHTML = '';
    
    courses.forEach(course => {
        const item = document.createElement('div');
        item.className = 'course-card';
        item.innerHTML = `
            <div class="course-header">
                <h4>${course.name}</h4>
                <span class="course-code">${course.code}</span>
            </div>
            <p class="course-teacher">${course.teacher_name}</p>
            <a href="/courses/${course.id}/" class="course-link">
                عرض الدورة
            </a>
        `;
        
        container.appendChild(item);
    });
}

// Open message modal
function openMessageModal() {
    TaskExchange.openModal('messageModal');
}

// Keyboard shortcuts for dashboard
document.addEventListener('keydown', function(e) {
    // Alt + D for dashboard
    if (e.altKey && e.key === 'd') {
        e.preventDefault();
        window.location.href = '/dashboard/';
    }
    
    // Alt + N for notifications
    if (e.altKey && e.key === 'n') {
        e.preventDefault();
        toggleNotificationPanel();
    }
    
    // Alt + R for refresh
    if (e.altKey && e.key === 'r') {
        e.preventDefault();
        refreshDashboardData();
    }
});

// Export functions for use in other scripts
window.DashboardUtils = {
    refreshDashboardData,
    toggleNotificationPanel,
    animateNumber,
    updateActivityFeed
};

