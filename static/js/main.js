/**
 * Daily System Health Report - Interactive Features
 * Handles auto-refresh, manual refresh, and dynamic updates
 */

(function() {
    'use strict';
    
    // Configuration
    const CONFIG = {
        refreshInterval: 5 * 60 * 1000, // 5 minutes in milliseconds
        apiEndpoint: '/api/metrics'
    };
    
    // State
    let autoRefreshEnabled = false;
    let refreshTimer = null;
    
    // DOM Elements
    const refreshBtn = document.getElementById('refreshBtn');
    const autoRefreshToggle = document.getElementById('autoRefresh');
    
    /**
     * Initialize the application
     */
    function init() {
        console.log('Daily System Health Report initialized');
        
        // Set up event listeners
        if (refreshBtn) {
            refreshBtn.addEventListener('click', handleManualRefresh);
        }
        
        if (autoRefreshToggle) {
            autoRefreshToggle.addEventListener('change', handleAutoRefreshToggle);
            
            // Check localStorage for saved preference
            const savedPreference = localStorage.getItem('autoRefresh');
            if (savedPreference === 'true') {
                autoRefreshToggle.checked = true;
                enableAutoRefresh();
            }
        }
        
        // Add smooth scroll to sections
        addSmoothScroll();
        
        // Add table sorting (optional enhancement)
        addTableSorting();
        
        console.log('Event listeners attached');
    }
    
    /**
     * Handle manual refresh button click
     */
    function handleManualRefresh(event) {
        event.preventDefault();
        console.log('Manual refresh triggered');
        
        // Add spinning animation to button icon
        const icon = refreshBtn.querySelector('.btn-icon');
        if (icon) {
            icon.style.animation = 'spin 0.5s ease-in-out';
            setTimeout(() => {
                icon.style.animation = '';
            }, 500);
        }
        
        // Reload the page
        window.location.reload();
    }
    
    /**
     * Handle auto-refresh toggle change
     */
    function handleAutoRefreshToggle(event) {
        const isEnabled = event.target.checked;
        console.log('Auto-refresh toggled:', isEnabled);
        
        // Save preference to localStorage
        localStorage.setItem('autoRefresh', isEnabled);
        
        if (isEnabled) {
            enableAutoRefresh();
        } else {
            disableAutoRefresh();
        }
    }
    
    /**
     * Enable auto-refresh
     */
    function enableAutoRefresh() {
        if (autoRefreshEnabled) return;
        
        autoRefreshEnabled = true;
        console.log(`Auto-refresh enabled (interval: ${CONFIG.refreshInterval / 1000}s)`);
        
        // Set up refresh timer
        refreshTimer = setInterval(() => {
            console.log('Auto-refresh triggered');
            window.location.reload();
        }, CONFIG.refreshInterval);
        
        // Show notification
        showNotification('Auto-refresh enabled', 'success');
    }
    
    /**
     * Disable auto-refresh
     */
    function disableAutoRefresh() {
        if (!autoRefreshEnabled) return;
        
        autoRefreshEnabled = false;
        console.log('Auto-refresh disabled');
        
        // Clear refresh timer
        if (refreshTimer) {
            clearInterval(refreshTimer);
            refreshTimer = null;
        }
        
        // Show notification
        showNotification('Auto-refresh disabled', 'info');
    }
    
    /**
     * Show a temporary notification
     */
    function showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            bottom: 2rem;
            right: 2rem;
            padding: 1rem 1.5rem;
            background: var(--color-bg-tertiary);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-md);
            color: var(--color-text-primary);
            font-size: var(--font-size-sm);
            font-weight: 500;
            box-shadow: var(--shadow-lg);
            z-index: 1000;
            animation: slideIn 0.3s ease-out;
        `;
        
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 3000);
    }
    
    /**
     * Add smooth scroll behavior to anchor links
     */
    function addSmoothScroll() {
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function(e) {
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
    }
    
    /**
     * Add table sorting functionality
     */
    function addTableSorting() {
        const tables = document.querySelectorAll('.table');
        
        tables.forEach(table => {
            const headers = table.querySelectorAll('th');
            
            headers.forEach((header, index) => {
                // Skip if header is empty or contains only icons
                if (!header.textContent.trim()) return;
                
                // Make header clickable
                header.style.cursor = 'pointer';
                header.style.userSelect = 'none';
                
                // Add sort indicator
                const indicator = document.createElement('span');
                indicator.style.marginLeft = '0.5rem';
                indicator.style.opacity = '0.5';
                indicator.textContent = '⇅';
                header.appendChild(indicator);
                
                // Add click handler
                header.addEventListener('click', () => {
                    sortTable(table, index);
                });
            });
        });
    }
    
    /**
     * Sort table by column
     */
    function sortTable(table, columnIndex) {
        const tbody = table.querySelector('tbody');
        const rows = Array.from(tbody.querySelectorAll('tr'));
        
        // Determine sort direction
        const currentDirection = table.dataset.sortDirection || 'asc';
        const newDirection = currentDirection === 'asc' ? 'desc' : 'asc';
        table.dataset.sortDirection = newDirection;
        
        // Sort rows
        rows.sort((a, b) => {
            const aCell = a.cells[columnIndex];
            const bCell = b.cells[columnIndex];
            
            if (!aCell || !bCell) return 0;
            
            // Try to parse as number
            const aValue = parseFloat(aCell.textContent) || aCell.textContent.trim();
            const bValue = parseFloat(bCell.textContent) || bCell.textContent.trim();
            
            if (typeof aValue === 'number' && typeof bValue === 'number') {
                return newDirection === 'asc' ? aValue - bValue : bValue - aValue;
            } else {
                return newDirection === 'asc' 
                    ? String(aValue).localeCompare(String(bValue))
                    : String(bValue).localeCompare(String(aValue));
            }
        });
        
        // Re-append rows in sorted order
        rows.forEach(row => tbody.appendChild(row));
        
        console.log(`Table sorted by column ${columnIndex} (${newDirection})`);
    }
    
    /**
     * Add CSS animations for notifications
     */
    function addNotificationStyles() {
        const style = document.createElement('style');
        style.textContent = `
            @keyframes slideIn {
                from {
                    transform: translateX(100%);
                    opacity: 0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1;
                }
            }
            
            @keyframes slideOut {
                from {
                    transform: translateX(0);
                    opacity: 1;
                }
                to {
                    transform: translateX(100%);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
    }
    
    /**
     * Handle visibility change (pause auto-refresh when tab is hidden)
     */
    function handleVisibilityChange() {
        if (document.hidden && autoRefreshEnabled) {
            console.log('Tab hidden, pausing auto-refresh');
            disableAutoRefresh();
        }
    }
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
    
    // Add notification styles
    addNotificationStyles();
    
    // Handle visibility change
    document.addEventListener('visibilitychange', handleVisibilityChange);
    
    // Clean up on page unload
    window.addEventListener('beforeunload', () => {
        if (refreshTimer) {
            clearInterval(refreshTimer);
        }
    });
    
})();
