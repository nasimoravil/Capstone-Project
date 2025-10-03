/**
 * INTELLIGENT PROXY ROTATOR DASHBOARD
 * JavaScript Logic Implementation
 * Tron-Inspired Dynamic Functionality
 */

// ===== 1. CORE CONSTANTS AND STATE ===== //
const COLORS = {
    TRON_BLUE: '#00FFFF',
    ORANGE: '#FF9900',
    RED: '#FF3333',
    DARK_CARD: '#1A1A1A',
    LIGHT_TEXT: '#E0E0E0'
};

// Backend API endpoint
const BACKEND_URL = 'http://localhost:8000/api/rotate_proxy';

// Auto-rotation variables
let autoRotationTimer = null;
let rotationFrequency = 60; // seconds

// Global state variables
let isSystemActive = false;
let isSettingsVisible = false;
let rotationCount = 42;
let currentIP = '192.168.1.105';
let successRate = 94.7;

// ===== 2. DOM READY INITIALIZATION ===== //
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Intelligent Proxy Rotator Dashboard Initialized');
    
    initializeSystemState();
    bindEventListeners();
    updateMetrics();
    
    // Initialize system health indicators
    initializeStatusIndicators();
});

// ===== 3. INITIALIZATION FUNCTIONS ===== //
function initializeSystemState() {
    // Set power toggle to OFF state
    const powerToggle = document.getElementById('power-toggle-btn');
    if (powerToggle) {
        powerToggle.classList.add('off');
        powerToggle.classList.remove('on');
        
        const statusText = powerToggle.querySelector('.status-text');
        if (statusText) {
            statusText.textContent = 'OFF';
            statusText.style.color = COLORS.ORANGE;
        }
        
        // Set button border and icon color
        powerToggle.style.borderColor = COLORS.ORANGE;
        powerToggle.style.color = COLORS.ORANGE;
    }
    
    // Hide settings view initially
    const settingsView = document.getElementById('settings-view');
    const dashboardView = document.getElementById('dashboard-view');
    
    if (settingsView) {
        settingsView.style.display = 'none';
    }
    if (dashboardView) {
        dashboardView.style.display = 'grid';
    }
}

function initializeStatusIndicators() {
    // Set all system components to "Online" state
    const statusCards = ['fastapi-status', 'swiftshadow-status', 'mitmproxy-status'];
    
    statusCards.forEach(cardId => {
        const card = document.getElementById(cardId);
        if (card) {
            const indicator = card.querySelector('.status-indicator');
            const statusText = card.querySelector('.status-text');
            
            if (indicator) {
                indicator.classList.add('active');
                indicator.style.background = COLORS.TRON_BLUE;
                indicator.style.boxShadow = `0 0 10px rgba(0, 255, 255, 0.5)`;
            }
            
            if (statusText) {
                statusText.textContent = cardId.includes('fastapi') ? 'Running' : 
                                       cardId.includes('swiftshadow') ? 'Connected' : 'Intercepting';
                statusText.style.color = COLORS.TRON_BLUE;
            }
        }
    });
}

function updateMetrics() {
    // Update current IP
    const currentIpElement = document.querySelector('.metric-card .metric-value');
    if (currentIpElement && currentIpElement.closest('.metric-card').querySelector('h4').textContent === 'Current IP') {
        currentIpElement.textContent = currentIP;
    }
    
    // Update rotation count
    const rotationElements = document.querySelectorAll('.metric-card');
    rotationElements.forEach(card => {
        const title = card.querySelector('h4');
        const value = card.querySelector('.metric-value');
        
        if (title && value) {
            if (title.textContent === 'Current IP') {
                value.textContent = currentIP;
            } else if (title.textContent === 'Rotation Count') {
                value.textContent = rotationCount.toLocaleString();
            } else if (title.textContent === 'Success Rate') {
                value.textContent = `${successRate}%`;
            }
        }
    });
}

// ===== 4. EVENT LISTENERS ===== //
function bindEventListeners() {
    // Power Toggle Button
    const powerToggle = document.getElementById('power-toggle-btn');
    if (powerToggle) {
        powerToggle.addEventListener('click', handlePowerToggle);
    }
    
    // Settings Toggle Button
    const userProfileBtn = document.getElementById('user-profile-btn');
    if (userProfileBtn) {
        userProfileBtn.addEventListener('click', handleSettingsToggle);
    }
    
    // Send Request Button
    const sendRequestBtn = document.getElementById('send-request-btn');
    if (sendRequestBtn) {
        sendRequestBtn.addEventListener('click', handleSendRequest);
    }
    
    // Navigation items
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', handleNavigation);
    });
    
    // Settings form controls
    bindSettingsListeners();
}

function bindSettingsListeners() {
    // Save Settings Button
    const saveBtn = document.querySelector('.save-settings-btn');
    if (saveBtn) {
        saveBtn.addEventListener('click', handleSaveSettings);
    }
    
    // Reset Settings Button
    const resetBtn = document.querySelector('.reset-settings-btn');
    if (resetBtn) {
        resetBtn.addEventListener('click', handleResetSettings);
    }
}

// ===== 5. POWER TOGGLE FUNCTIONALITY ===== //
function handlePowerToggle() {
    isSystemActive = !isSystemActive;
    const powerToggle = document.getElementById('power-toggle-btn');
    const statusText = powerToggle.querySelector('.status-text');
    
    if (isSystemActive) {
        // Turn ON - Tron Blue state
        powerToggle.classList.remove('off');
        powerToggle.classList.add('on');
        powerToggle.style.borderColor = COLORS.TRON_BLUE;
        powerToggle.style.color = COLORS.TRON_BLUE;
        powerToggle.style.boxShadow = `0 0 15px rgba(0, 255, 255, 0.3)`;
        
        if (statusText) {
            statusText.textContent = 'ON';
            statusText.style.color = COLORS.TRON_BLUE;
        }
        
        // Update system status message
        updateSystemStatusMessage('Proxy Management System Active - Rotation Enabled');
        
        // Animate status indicators
        animateStatusIndicators(true);
        
        // Start auto-rotation and update proxy display
        startAutoRotation();
        updateProxyDisplay();
        
    } else {
        // Turn OFF - Orange state
        powerToggle.classList.remove('on');
        powerToggle.classList.add('off');
        powerToggle.style.borderColor = COLORS.ORANGE;
        powerToggle.style.color = COLORS.ORANGE;
        powerToggle.style.boxShadow = `0 0 15px rgba(255, 153, 0, 0.3)`;
        
        if (statusText) {
            statusText.textContent = 'OFF';
            statusText.style.color = COLORS.ORANGE;
        }
        
        // Update system status message
        updateSystemStatusMessage('Proxy Management System Inactive - Manual Mode');
        
        // Animate status indicators
        animateStatusIndicators(false);
        
        // Stop auto-rotation
        if (autoRotationTimer) clearInterval(autoRotationTimer);
    }
    
    // Add visual feedback
    powerToggle.style.transform = 'scale(0.95)';
    setTimeout(() => {
        powerToggle.style.transform = 'scale(1)';
    }, 150);
}

function startAutoRotation() {
    if (autoRotationTimer) clearInterval(autoRotationTimer);
    
    autoRotationTimer = setInterval(async () => {
        if (isSystemActive) {
            console.log('🔄 Auto-rotating...');
            try {
                const response = await fetch(BACKEND_URL, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({target_url: 'auto_rotation'})
                });
                if (response.ok) {
                    const data = await response.json();
                    if (data.rotated_ip) {
                        currentIP = data.rotated_ip;
                        rotationCount++;
                        updateMetrics();
                        updateProxyDisplay();
                        console.log(`🔄 Auto-rotated to: ${data.rotated_ip}`);
                    }
                }
            } catch (e) {
                console.error('Auto-rotation failed:', e);
            }
        }
    }, rotationFrequency * 1000);
    
    console.log(`✅ Auto-rotation started: every ${rotationFrequency} seconds`);
}

async function updateProxyDisplay() {
    try {
        const response = await fetch('http://localhost:8000/api/proxy-list');
        if (response.ok) {
            const data = await response.json();
            
            // Update SwiftShadow card with proxy list
            const card = document.getElementById('swiftshadow-status');
            const details = card?.querySelector('.status-details');
            if (details) {
                details.innerHTML = data.proxies.slice(0, 5).map(p => 
                    `<p style="font-size:11px; color:${p.status === 'active' ? '#00FFFF' : p.status === 'blocked' ? '#FF3333' : '#E0E0E0'}; margin: 2px 0;">
                        ${p.status === 'active' ? '🟦' : p.status === 'blocked' ? '🔴' : '🟢'} ${p.proxy}
                    </p>`
                ).join('');
            }
        }
    } catch (e) {
        console.error('Failed to update proxy display:', e);
    }
}

function updateSystemStatusMessage(message) {
    // Create or update a system status message
    let statusMessage = document.querySelector('.system-status-message');
    
    if (!statusMessage) {
        statusMessage = document.createElement('div');
        statusMessage.className = 'system-status-message';
        statusMessage.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${COLORS.DARK_CARD};
            border: 1px solid ${isSystemActive ? COLORS.TRON_BLUE : COLORS.ORANGE};
            border-radius: 8px;
            padding: 10px 15px;
            color: ${isSystemActive ? COLORS.TRON_BLUE : COLORS.ORANGE};
            font-size: 14px;
            font-weight: 600;
            z-index: 9999;
            transition: all 0.3s ease;
            opacity: 0;
            transform: translateY(-20px);
        `;
        document.body.appendChild(statusMessage);
    }
    
    statusMessage.textContent = message;
    statusMessage.style.borderColor = isSystemActive ? COLORS.TRON_BLUE : COLORS.ORANGE;
    statusMessage.style.color = isSystemActive ? COLORS.TRON_BLUE : COLORS.ORANGE;
    
    // Animate in
    requestAnimationFrame(() => {
        statusMessage.style.opacity = '1';
        statusMessage.style.transform = 'translateY(0)';
    });
    
    // Auto hide after 3 seconds
    setTimeout(() => {
        statusMessage.style.opacity = '0';
        statusMessage.style.transform = 'translateY(-20px)';
        setTimeout(() => {
            if (statusMessage.parentNode) {
                statusMessage.parentNode.removeChild(statusMessage);
            }
        }, 300);
    }, 3000);
}

function animateStatusIndicators(isActive) {
    const indicators = document.querySelectorAll('.status-indicator');
    
    indicators.forEach((indicator, index) => {
        setTimeout(() => {
            if (isActive) {
                indicator.style.background = COLORS.TRON_BLUE;
                indicator.style.boxShadow = `0 0 10px rgba(0, 255, 255, 0.5)`;
            } else {
                indicator.style.background = COLORS.ORANGE;
                indicator.style.boxShadow = `0 0 10px rgba(255, 153, 0, 0.5)`;
            }
        }, index * 200);
    });
}

// ===== 6. SETTINGS TOGGLE FUNCTIONALITY ===== //
function handleSettingsToggle() {
    isSettingsVisible = !isSettingsVisible;
    
    const settingsView = document.getElementById('settings-view');
    const dashboardView = document.getElementById('dashboard-view');
    
    if (isSettingsVisible) {
        // Show settings, hide dashboard
        if (settingsView) {
            settingsView.style.display = 'block';
            settingsView.style.opacity = '0';
            settingsView.style.transform = 'translateY(20px)';
            
            requestAnimationFrame(() => {
                settingsView.style.transition = 'all 0.3s ease';
                settingsView.style.opacity = '1';
                settingsView.style.transform = 'translateY(0)';
            });
        }
        
        if (dashboardView) {
            dashboardView.style.display = 'none';
        }
    } else {
        // Show dashboard, hide settings
        if (dashboardView) {
            dashboardView.style.display = 'grid';
        }
        
        if (settingsView) {
            settingsView.style.opacity = '0';
            settingsView.style.transform = 'translateY(20px)';
            
            setTimeout(() => {
                settingsView.style.display = 'none';
            }, 300);
        }
    }
    
    // Visual feedback for profile button
    const userProfileBtn = document.getElementById('user-profile-btn');
    if (userProfileBtn) {
        userProfileBtn.style.transform = 'scale(0.95)';
        setTimeout(() => {
            userProfileBtn.style.transform = 'scale(1)';
        }, 150);
    }
}

// ===== 7. PROXY ROTATION FUNCTIONALITY ===== //
function handleSendRequest() {
    const targetUrlInput = document.getElementById('target-url');
    const sendRequestBtn = document.getElementById('send-request-btn');
    
    if (!targetUrlInput || !sendRequestBtn) return;
    
    const targetUrl = targetUrlInput.value.trim();
    
    // Input validation (optional for logging)
    if (!targetUrl) {
        showResponseMessage('Please enter a URL for logging purposes', COLORS.ORANGE);
        return;
    }
    
    // Start proxy rotation
    simulateProxyRotation(targetUrl, sendRequestBtn);
}

async function simulateProxyRotation(targetUrl, button) {
    // UI Feedback - Loading state
    const originalText = button.innerHTML;
    button.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" opacity="0.3"/>
            <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" stroke-width="2">
                <animateTransform attributeName="transform" type="rotate" values="0 12 12;360 12 12" dur="1s" repeatCount="indefinite"/>
            </path>
        </svg>
        ROTATING...
    `;
    button.disabled = true;
    button.style.opacity = '0.7';
    
    try {
        // Perform proxy rotation request to FastAPI backend
        const response = await fetch(BACKEND_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                target_url: targetUrl
            })
        });
        
        if (response.ok) {
            // Handle SUCCESS (200 OK)
            const data = await response.json();
            
            // Update current IP and rotation count from API response
            if (data.rotated_ip) {
                currentIP = data.rotated_ip;
            }
            rotationCount += 1;
            successRate = Math.min(99.9, successRate + Math.random() * 0.3);
            
            // Update metrics display
            updateMetrics();
            
            // Show success message with Tron Blue color
            showResponseMessage(data.message || `✅ Proxy Rotation Successful! Rotated to: ${data.rotated_ip}`, COLORS.TRON_BLUE);
            
            // Update blocked list with successful entry
            updateBlockedList(targetUrl, false);
            
            // Animate metric cards
            animateMetricCards();
            
        } else {
            // Handle HTTP error responses
            const errorData = await response.json().catch(() => ({}));
            const errorMessage = errorData.detail || `HTTP ${response.status}: ${response.statusText}`;
            
            showResponseMessage(`❌ Server Error: ${errorMessage}`, COLORS.RED);
            
            // Update blocked list with failed entry
            updateBlockedList(targetUrl, true);
            
            // Slight decrease in success rate
            successRate = Math.max(80.0, successRate - Math.random() * 1.5);
            updateMetrics();
        }
        
    } catch (error) {
        // Handle FAILURE (Network/Server Error)
        console.error('Backend connection error:', error);
        
        let errorMessage;
        if (error.name === 'TypeError' && error.message.includes('fetch')) {
            errorMessage = '❌ ERROR: Could not connect to the Proxy Rotator Backend (CORS or Server Down)';
        } else {
            errorMessage = `❌ ERROR: Network failure - ${error.message}`;
        }
        
        showResponseMessage(errorMessage, COLORS.RED);
        
        // Update blocked list with failed entry
        updateBlockedList(targetUrl, true);
        
        // Decrease success rate on network failure
        successRate = Math.max(75.0, successRate - Math.random() * 2.0);
        updateMetrics();
        
    } finally {
        // Final Reset - Re-enable button and reset text
        button.innerHTML = originalText;
        button.disabled = false;
        button.style.opacity = '1';
    }
}


function showResponseMessage(message, color) {
    let responseDisplay = document.getElementById('request-response');
    
    if (!responseDisplay) {
        responseDisplay = document.querySelector('.response-display');
    }
    
    if (responseDisplay) {
        responseDisplay.innerHTML = `
            <div style="
                color: ${color};
                font-family: 'Inter', sans-serif;
                font-weight: 500;
                font-size: 14px;
                line-height: 1.5;
                animation: fadeIn 0.5s ease;
            ">${message}</div>
            <div style="
                color: #666;
                font-size: 12px;
                margin-top: 10px;
                font-family: 'Courier New', monospace;
            ">Timestamp: ${new Date().toLocaleTimeString()}</div>
        `;
        
        // Add animation
        responseDisplay.style.transform = 'translateY(5px)';
        responseDisplay.style.opacity = '0';
        
        requestAnimationFrame(() => {
            responseDisplay.style.transition = 'all 0.3s ease';
            responseDisplay.style.transform = 'translateY(0)';
            responseDisplay.style.opacity = '1';
        });
    }
}

function updateBlockedList(item, isBlocked) {
    const blockedList = document.querySelector('.blocked-list');
    
    if (blockedList) {
        const listItem = document.createElement('li');
        const timestamp = new Date().toLocaleTimeString();
        
        listItem.innerHTML = `
            ${isBlocked ? '🚫' : '✅'} ${item} 
            <span class="timestamp">just now</span>
        `;
        
        listItem.style.color = isBlocked ? COLORS.RED : COLORS.TRON_BLUE;
        listItem.style.animation = 'slideIn 0.3s ease';
        
        // Add to top of list
        blockedList.insertBefore(listItem, blockedList.firstChild);
        
        // Keep only last 4 items
        while (blockedList.children.length > 4) {
            blockedList.removeChild(blockedList.lastChild);
        }
    }
}

function animateMetricCards() {
    const metricCards = document.querySelectorAll('.metric-card');
    
    metricCards.forEach((card, index) => {
        setTimeout(() => {
            card.style.transform = 'scale(1.05)';
            card.style.boxShadow = `0 10px 25px rgba(0, 255, 255, 0.3)`;
            
            setTimeout(() => {
                card.style.transform = 'scale(1)';
                card.style.boxShadow = '';
            }, 200);
        }, index * 100);
    });
}

// ===== 8. NAVIGATION FUNCTIONALITY ===== //
function handleNavigation(event) {
    event.preventDefault();
    
    // Remove active class from all nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    
    // Add active class to clicked item
    event.currentTarget.classList.add('active');
    
    // Get navigation target
    const navId = event.currentTarget.id;
    
    // Handle different navigation states
    switch(navId) {
        case 'nav-dashboard':
            showDashboardView();
            break;
        case 'nav-blocked-list':
            showBlockedListView();
            break;
        case 'nav-settings':
            showSettingsView();
            break;
    }
}

function showDashboardView() {
    const dashboardView = document.getElementById('dashboard-view');
    const settingsView = document.getElementById('settings-view');
    
    if (dashboardView) dashboardView.style.display = 'grid';
    if (settingsView) settingsView.style.display = 'none';
    
    isSettingsVisible = false;
}

function showBlockedListView() {
    // For now, just focus on the blocked list panel
    const blockedPanel = document.getElementById('blocked-list-panel');
    if (blockedPanel) {
        blockedPanel.scrollIntoView({ behavior: 'smooth', block: 'center' });
        
        // Highlight effect
        blockedPanel.style.boxShadow = `0 0 20px rgba(0, 255, 255, 0.4)`;
        setTimeout(() => {
            blockedPanel.style.boxShadow = '';
        }, 2000);
    }
}

function showSettingsView() {
    handleSettingsToggle();
}

// ===== 9. SETTINGS FUNCTIONALITY ===== //
function handleSaveSettings() {
    const settings = {
        rotationFrequency: document.getElementById('rotation-frequency')?.value || '60',
        fontSize: document.getElementById('font-size')?.value || 'medium',
        themeMode: document.getElementById('theme-mode')?.value || 'dark',
        maxRetries: document.getElementById('max-retries')?.value || '3',
        timeoutDuration: document.getElementById('timeout-duration')?.value || '30'
    };
    
    // Save to localStorage
    localStorage.setItem('proxyRotatorSettings', JSON.stringify(settings));
    
    // Show success feedback
    updateSystemStatusMessage('Settings saved successfully!');
    
    // Apply settings
    applySettings(settings);
}

function handleResetSettings() {
    // Reset all form values to defaults
    const defaults = {
        'rotation-frequency': '60',
        'font-size': 'medium',
        'theme-mode': 'dark',
        'max-retries': '3',
        'timeout-duration': '30'
    };
    
    Object.entries(defaults).forEach(([id, value]) => {
        const element = document.getElementById(id);
        if (element) {
            element.value = value;
        }
    });
    
    // Clear localStorage
    localStorage.removeItem('proxyRotatorSettings');
    
    // Show reset feedback
    updateSystemStatusMessage('Settings reset to defaults');
}

function applySettings(settings) {
    // Apply font size setting
    const root = document.documentElement;
    
    switch(settings.fontSize) {
        case 'small':
            root.style.fontSize = '14px';
            break;
        case 'large':
            root.style.fontSize = '18px';
            break;
        default:
            root.style.fontSize = '16px';
    }
    
    // Store settings globally for other functions to use
    window.appSettings = settings;
}

// ===== 10. UTILITY FUNCTIONS ===== //
function loadSavedSettings() {
    const saved = localStorage.getItem('proxyRotatorSettings');
    
    if (saved) {
        try {
            const settings = JSON.parse(saved);
            
            // Apply saved values to form
            Object.entries(settings).forEach(([key, value]) => {
                const element = document.getElementById(key.replace(/([A-Z])/g, '-$1').toLowerCase());
                if (element) {
                    element.value = value;
                }
            });
            
            // Apply settings
            applySettings(settings);
        } catch (error) {
            console.error('Error loading saved settings:', error);
        }
    }
}

// Load saved settings on initialization
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(loadSavedSettings, 100);
});

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes slideIn {
        from { transform: translateX(-20px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
`;
document.head.appendChild(style);

console.log('🎯 Intelligent Proxy Rotator Dashboard - All systems ready!');
