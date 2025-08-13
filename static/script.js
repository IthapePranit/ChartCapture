// Bitcoin Trading Pattern Analysis - Frontend JavaScript

let lastAnalysisTime = null;
let refreshInterval = null;
let nextAnalysisTimer = null;

// Indian timezone offset configuration
const IST_OFFSET = 5.5 * 60 * 60 * 1000; // IST is UTC+5:30

// Convert UTC time to IST
function toISTTime(utcTimeString) {
    const utcTime = new Date(utcTimeString);
    const istTime = new Date(utcTime.getTime() + IST_OFFSET);
    return istTime;
}

// Format time in IST
function formatISTTime(date) {
    return date.toLocaleString('en-IN', {
        timeZone: 'Asia/Kolkata',
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
}

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Feather icons
    feather.replace();
    
    // Load initial data
    refreshData();
    
    // Set up auto-refresh every 30 seconds
    refreshInterval = setInterval(refreshData, 30000);
    
    // Start next analysis countdown
    startNextAnalysisTimer();
    
    console.log('Bitcoin Trading Pattern Analysis initialized');
});

// Main data refresh function
async function refreshData() {
    try {
        await Promise.all([
            loadStatistics(),
            loadResults(),
            checkLatestAnalysis()
        ]);
        
        updateLastUpdateTime();
        
    } catch (error) {
        console.error('Error refreshing data:', error);
        showErrorStatus();
    }
}

// Load statistics data
async function loadStatistics() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        if (data.success && data.stats) {
            updateStatistics(data.stats);
        }
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

// Load analysis results
async function loadResults() {
    try {
        const response = await fetch('/api/results');
        const data = await response.json();
        
        if (data.success) {
            displayResults(data.results);
            
            if (data.results.length === 0) {
                showNoData();
            } else {
                hideNoData();
            }
        }
    } catch (error) {
        console.error('Error loading results:', error);
        showErrorInTable();
    }
}

// Check for latest analysis and show alert
async function checkLatestAnalysis() {
    try {
        const response = await fetch('/api/latest');
        const data = await response.json();
        
        if (data.success && data.result) {
            const analysisTime = new Date(data.result.timestamp);
            
            // Only show alert if this is a new analysis
            if (!lastAnalysisTime || analysisTime > lastAnalysisTime) {
                lastAnalysisTime = analysisTime;
                showLatestAnalysisAlert(data.result);
            }
        }
    } catch (error) {
        console.error('Error checking latest analysis:', error);
    }
}

// Update statistics display
function updateStatistics(stats) {
    document.getElementById('total-analyses').textContent = stats.total_analyses || 0;
    document.getElementById('patterns-detected').textContent = stats.patterns_detected || 0;
    document.getElementById('bullish-patterns').textContent = stats.bullish_patterns || 0;
    document.getElementById('bearish-patterns').textContent = stats.bearish_patterns || 0;
    document.getElementById('high-confidence').textContent = stats.high_confidence_trades || 0;
}

// Display analysis results in table
function displayResults(results) {
    const tbody = document.getElementById('results-tbody');
    tbody.innerHTML = '';
    
    if (results.length === 0) {
        showNoData();
        return;
    }
    
    // Sort results by timestamp (newest first)
    const sortedResults = results.sort((a, b) => 
        new Date(b.timestamp) - new Date(a.timestamp)
    );
    
    sortedResults.forEach(result => {
        const row = createResultRow(result);
        tbody.appendChild(row);
    });
}

// Create table row for analysis result
function createResultRow(result) {
    const row = document.createElement('tr');
    
    const timestamp = new Date(result.timestamp);
    const timeStr = formatISTTime(timestamp);
    
    const patternType = result.pattern_detected ? 
        result.pattern_type.replace('_', ' ').toUpperCase() : 'NONE';
    
    const patternBadgeClass = getPatternBadgeClass(result.pattern_type);
    const tradeBadgeClass = getTradeBadgeClass(result.trade_viability);
    
    const screenshotPath = result.screenshot_path ? 
        result.screenshot_path.split('/').pop() : null;
    
    row.innerHTML = `
        <td>
            <small>${timeStr}</small>
        </td>
        <td>
            ${screenshotPath ? `
                <img src="/screenshot/${screenshotPath}" 
                     class="screenshot-thumb" 
                     onclick="showScreenshot('${screenshotPath}')"
                     alt="Chart screenshot">
            ` : '<span class="text-muted">N/A</span>'}
        </td>
        <td>
            <span class="badge ${patternBadgeClass}">${patternType}</span>
        </td>
        <td>
            ${createConfidenceBar(result.confidence_score)}
            <small class="text-muted">${(result.confidence_score * 100).toFixed(0)}%</small>
        </td>
        <td>
            <span class="badge ${tradeBadgeClass}">
                ${result.trade_viability.toUpperCase()}
            </span>
        </td>
        <td>
            ${createConfidenceBar(result.trade_confidence)}
            <small class="text-muted">${(result.trade_confidence * 100).toFixed(0)}%</small>
        </td>
        <td>
            <small>
                ${result.trend_context.toUpperCase()}<br>
                ${result.support_resistance_level ? 
                    '<span class="text-success">S/R Level</span>' : 
                    '<span class="text-muted">No S/R</span>'}
            </small>
        </td>
        <td>
            <button class="btn btn-sm btn-outline-info" 
                    onclick="showDetails(${JSON.stringify(result).replace(/"/g, '&quot;')})">
                <i data-feather="info" style="width: 14px; height: 14px;"></i>
                Details
            </button>
        </td>
    `;
    
    // Re-initialize feather icons in the new row
    feather.replace();
    
    return row;
}

// Create confidence progress bar
function createConfidenceBar(confidence) {
    const percentage = Math.round(confidence * 100);
    const colorClass = getConfidenceColorClass(confidence);
    
    return `
        <div class="progress confidence-bar">
            <div class="progress-bar ${colorClass}" 
                 style="width: ${percentage}%" 
                 title="${percentage}% confidence">
            </div>
        </div>
    `;
}

// Get badge class for pattern type
function getPatternBadgeClass(patternType) {
    switch (patternType) {
        case 'bullish_engulfing':
            return 'bg-success pattern-bullish';
        case 'bearish_engulfing':
            return 'bg-danger pattern-bearish';
        default:
            return 'bg-secondary pattern-none';
    }
}

// Get badge class for trade viability
function getTradeBadgeClass(tradeViability) {
    switch (tradeViability) {
        case 'high':
            return 'bg-success trade-high';
        case 'medium':
            return 'bg-warning trade-medium';
        case 'low':
            return 'bg-danger trade-low';
        default:
            return 'bg-secondary trade-none';
    }
}

// Get confidence color class
function getConfidenceColorClass(confidence) {
    if (confidence >= 0.7) return 'confidence-high';
    if (confidence >= 0.4) return 'confidence-medium';
    return 'confidence-low';
}

// Show pattern details modal
function showDetails(result) {
    const modal = new bootstrap.Modal(document.getElementById('detailsModal'));
    const modalContent = document.getElementById('modal-content');
    
    const timestamp = new Date(result.timestamp);
    
    modalContent.innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <h6>Pattern Analysis</h6>
                <div class="detail-row">
                    <span class="detail-label">Pattern Type:</span>
                    <span class="detail-value">
                        <span class="badge ${getPatternBadgeClass(result.pattern_type)}">
                            ${result.pattern_detected ? 
                                result.pattern_type.replace('_', ' ').toUpperCase() : 'NONE'}
                        </span>
                    </span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Pattern Confidence:</span>
                    <span class="detail-value">${(result.confidence_score * 100).toFixed(1)}%</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Trade Viability:</span>
                    <span class="detail-value">
                        <span class="badge ${getTradeBadgeClass(result.trade_viability)}">
                            ${result.trade_viability.toUpperCase()}
                        </span>
                    </span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Trade Confidence:</span>
                    <span class="detail-value">${(result.trade_confidence * 100).toFixed(1)}%</span>
                </div>
            </div>
            <div class="col-md-6">
                <h6>Market Context</h6>
                <div class="detail-row">
                    <span class="detail-label">Trend Context:</span>
                    <span class="detail-value">${result.trend_context.toUpperCase()}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Support/Resistance:</span>
                    <span class="detail-value">
                        ${result.support_resistance_level ? 
                            '<span class="text-success">Yes</span>' : 
                            '<span class="text-muted">No</span>'}
                    </span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Entry Zone:</span>
                    <span class="detail-value">${result.entry_price_zone || 'N/A'}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Stop Loss:</span>
                    <span class="detail-value">${result.stop_loss_suggestion || 'N/A'}</span>
                </div>
                <div class="detail-row">
                    <span class="detail-label">Target:</span>
                    <span class="detail-value">${result.target_suggestion || 'N/A'}</span>
                </div>
            </div>
        </div>
        
        <div class="mt-3">
            <h6>Analysis Notes</h6>
            <div class="alert alert-light">
                ${result.market_structure_notes || 'No additional notes available.'}
            </div>
        </div>
        
        <div class="mt-2">
            <small class="text-muted">Analysis performed: ${formatISTTime(timestamp)} IST</small>
        </div>
    `;
    
    modal.show();
}

// Show screenshot in modal
function showScreenshot(filename) {
    const modal = new bootstrap.Modal(document.getElementById('detailsModal'));
    const modalContent = document.getElementById('modal-content');
    
    modalContent.innerHTML = `
        <div class="text-center">
            <img src="/screenshot/${filename}" 
                 class="img-fluid" 
                 alt="Bitcoin Chart Screenshot"
                 style="max-width: 100%; height: auto;">
        </div>
    `;
    
    modal.show();
}

// Show latest analysis alert
function showLatestAnalysisAlert(result) {
    const alertDiv = document.getElementById('latest-alert');
    const contentDiv = document.getElementById('latest-content');
    
    const patternType = result.pattern_detected ? 
        result.pattern_type.replace('_', ' ').toUpperCase() : 'NONE';
    
    const alertClass = result.pattern_detected ? 
        (result.pattern_type === 'bullish_engulfing' ? 'alert-success' : 'alert-danger') : 
        'alert-info';
    
    alertDiv.className = `alert ${alertClass}`;
    
    contentDiv.innerHTML = `
        <strong>Pattern: ${patternType}</strong> 
        (Confidence: ${(result.confidence_score * 100).toFixed(0)}%) |
        <strong>Trade Viability: ${result.trade_viability.toUpperCase()}</strong> 
        (Confidence: ${(result.trade_confidence * 100).toFixed(0)}%) |
        <strong>Context: ${result.trend_context.toUpperCase()}</strong>
        ${result.support_resistance_level ? ' | <strong>At S/R Level</strong>' : ''}
    `;
    
    alertDiv.style.display = 'block';
    
    // Auto-hide after 10 seconds
    setTimeout(() => {
        alertDiv.style.display = 'none';
    }, 10000);
}

// Show/hide no data message
function showNoData() {
    document.getElementById('no-data').style.display = 'block';
    document.getElementById('results-table').style.display = 'none';
}

function hideNoData() {
    document.getElementById('no-data').style.display = 'none';
    document.getElementById('results-table').style.display = 'table';
}

// Show error in table
function showErrorInTable() {
    const tbody = document.getElementById('results-tbody');
    tbody.innerHTML = `
        <tr>
            <td colspan="8" class="text-center text-danger">
                <i data-feather="alert-circle" class="me-2"></i>
                Error loading analysis results. Please try refreshing.
            </td>
        </tr>
    `;
    feather.replace();
}

// Update status and last update time
function updateLastUpdateTime() {
    const now = new Date();
    const istTime = formatISTTime(now);
    document.getElementById('last-update').textContent = 
        `Last update: ${istTime} IST`;
    
    // Update status badge
    const statusBadge = document.getElementById('status-badge');
    statusBadge.className = 'badge bg-success status-running';
    statusBadge.textContent = 'Running';
}

function showErrorStatus() {
    const statusBadge = document.getElementById('status-badge');
    statusBadge.className = 'badge bg-danger status-error';
    statusBadge.textContent = 'Error';
}

// Next analysis timer
function startNextAnalysisTimer() {
    updateNextAnalysisTime();
    nextAnalysisTimer = setInterval(updateNextAnalysisTime, 60000); // Update every minute
}

function updateNextAnalysisTime() {
    const now = new Date();
    const nextQuarter = new Date(now);
    
    // Calculate next 15-minute interval
    const minutes = now.getMinutes();
    const nextMinutes = Math.ceil(minutes / 15) * 15;
    
    nextQuarter.setMinutes(nextMinutes, 0, 0);
    
    // If we've passed into the next hour, adjust
    if (nextQuarter <= now) {
        nextQuarter.setMinutes(nextQuarter.getMinutes() + 15);
    }
    
    const timeUntilNext = nextQuarter - now;
    const minutesUntil = Math.floor(timeUntilNext / 60000);
    
    // Convert to IST for display
    const istNextTime = nextQuarter.toLocaleTimeString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour: '2-digit', 
        minute: '2-digit'
    });
    
    document.getElementById('next-analysis').textContent = 
        `${istNextTime} (${minutesUntil}m)`;
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (refreshInterval) clearInterval(refreshInterval);
    if (nextAnalysisTimer) clearInterval(nextAnalysisTimer);
});
