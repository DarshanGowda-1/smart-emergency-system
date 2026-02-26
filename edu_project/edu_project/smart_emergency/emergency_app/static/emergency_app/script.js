// Smart Emergency Management System - JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('Dashboard loaded successfully');
    initializeDashboard();
    setupEventListeners();
});

function initializeDashboard() {
    // Initialize dashboard components
    const statusBadges = document.querySelectorAll('.status-badge');
    
    statusBadges.forEach(badge => {
        badge.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05)';
        });
        
        badge.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });

    // Add smooth transitions to cards
    const cards = document.querySelectorAll('.status-card, .alerts-section, .stat-card');
    cards.forEach(card => {
        card.style.transition = 'all 0.3s ease';
    });

    // Animate stat cards on load
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
            card.style.transition = 'all 0.5s ease';
        }, index * 100);
    });
}

function setupEventListeners() {
    // Setup filter form listeners
    const filterForm = document.querySelector('.filter-form');
    if (filterForm) {
        filterForm.addEventListener('submit', function(e) {
            // Form will submit naturally
            console.log('Filter applied');
        });
    }

    // Setup alert row click handlers
    const alertRows = document.querySelectorAll('.alert-row');
    alertRows.forEach(row => {
        row.addEventListener('mouseenter', function() {
            this.style.backgroundColor = '#f9f9f9';
        });
        row.addEventListener('mouseleave', function() {
            this.style.backgroundColor = '';
        });
    });

    // Setup responsive navigation
    const navLinks = document.querySelectorAll('header nav a');
    navLinks.forEach(link => {
        if (window.location.pathname.includes(link.getAttribute('href'))) {
            link.classList.add('active');
        }
    });
}

// Function to fetch emergency alerts from API
function fetchEmergencyAlerts() {
    fetch('/api/alerts/')
        .then(response => response.json())
        .then(data => {
            console.log('Alerts fetched:', data);
            updateAlertsDisplay(data.data);
        })
        .catch(error => console.error('Error fetching alerts:', error));
}

// Function to update dashboard with alert data
function updateAlertsDisplay(alerts) {
    const alertsContainer = document.querySelector('.alerts-section');
    if (!alertsContainer) return;

    if (alerts.length === 0) {
        alertsContainer.innerHTML = '<p>No active alerts at this time.</p>';
        return;
    }

    let html = '<table class="alerts-table"><thead><tr><th>Title</th><th>Priority</th><th>Status</th><th>Location</th></tr></thead><tbody>';
    
    alerts.forEach(alert => {
        html += `
            <tr class="priority-${alert.priority}">
                <td>${alert.title}</td>
                <td><span class="priority-badge priority-${alert.priority}">${capitalize(alert.priority)}</span></td>
                <td><span class="status-badge status-${alert.status}">${capitalize(alert.status)}</span></td>
                <td>${alert.location}</td>
            </tr>
        `;
    });
    
    html += '</tbody></table>';
    alertsContainer.innerHTML = html;
}

// Function to update dashboard status
function updateDashboardStatus(status) {
    const statusElement = document.querySelector('.status-badge');
    if (statusElement) {
        statusElement.textContent = status;
        statusElement.className = `status-badge status-${status.toLowerCase()}`;
    }
}

// Function to format time ago
function timeAgo(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const seconds = Math.floor((now - date) / 1000);

    if (seconds < 60) return 'just now';
    if (seconds < 3600) return Math.floor(seconds / 60) + ' minutes ago';
    if (seconds < 86400) return Math.floor(seconds / 3600) + ' hours ago';
    return Math.floor(seconds / 86400) + ' days ago';
}

// Utility function to capitalize strings
function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1).replace('_', ' ');
}

// Auto-refresh dashboard every 30 seconds
let refreshInterval = setInterval(function() {
    console.log('Dashboard refresh cycle');
    fetchEmergencyAlerts();
    fetchStatistics();
}, 30000);

// Function to fetch and display statistics
function fetchStatistics() {
    fetch('/api/statistics/')
        .then(response => response.json())
        .then(data => {
            console.log('Statistics updated:', data);
            updateStatisticsDisplay(data.data);
        })
        .catch(error => console.error('Error fetching statistics:', error));
}

// Function to update statistics display
function updateStatisticsDisplay(stats) {
    // Update stat cards if they exist
    const cards = {
        'active_alerts': document.querySelector('.stat-card.active .stat-number'),
        'total_alerts': document.querySelector('.stat-card .stat-number'),
        'resolved_alerts': document.querySelector('.stat-card.resolved .stat-number'),
        'pending_alerts': document.querySelector('.stat-card.pending .stat-number'),
    };

    if (cards.active_alerts && stats.active_alerts !== undefined) {
        cards.active_alerts.textContent = stats.active_alerts;
    }
    if (cards.total_alerts && stats.total_alerts !== undefined) {
        cards.total_alerts.textContent = stats.total_alerts;
    }
    if (cards.resolved_alerts && stats.resolved_alerts !== undefined) {
        cards.resolved_alerts.textContent = stats.resolved_alerts;
    }
    if (cards.pending_alerts && stats.pending_alerts !== undefined) {
        cards.pending_alerts.textContent = stats.pending_alerts;
    }
}

// Cleanup on page unload
window.addEventListener('unload', function() {
    if (refreshInterval) {
        clearInterval(refreshInterval);
    }
});

// Form validation for alert creation
function validateAlertForm() {
    const form = document.querySelector('.alert-form');
    if (!form) return true;

    const title = form.querySelector('#title').value.trim();
    const description = form.querySelector('#description').value.trim();
    const location = form.querySelector('#location').value.trim();

    if (!title || !description || !location) {
        alert('Please fill in all required fields');
        return false;
    }

    return true;
}

// Add form submission validation
document.addEventListener('submit', function(e) {
    if (e.target.classList.contains('alert-form')) {
        if (!validateAlertForm()) {
            e.preventDefault();
        }
    }
});

// Add keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl+K to focus search
    if (e.ctrlKey && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('.search-input');
        if (searchInput) {
            searchInput.focus();
        }
    }
});

console.log('Script initialized - Emergency Management System Ready');
