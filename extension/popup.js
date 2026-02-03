/**
 * News Credibility Analyzer - Extension Popup Script
 */

const API_BASE = 'http://localhost:8000';

// DOM Elements
const statusBadge = document.getElementById('connection-status');
const analyzeBtn = document.getElementById('analyze-btn');
const historyBtn = document.getElementById('history-btn');
const resultsSection = document.getElementById('results-section');
const loadingSection = document.getElementById('loading-section');
const errorSection = document.getElementById('error-section');
const errorMessage = document.getElementById('error-message');
const retryBtn = document.getElementById('retry-btn');
const viewFullBtn = document.getElementById('view-full-btn');

// Result elements
const credibilityScore = document.getElementById('credibility-score');
const credibilityBar = document.getElementById('credibility-bar').querySelector('.score-fill');
const biasValue = document.getElementById('bias-value');
const emotionValue = document.getElementById('emotion-value');
const riskValue = document.getElementById('risk-value');

// State
let currentUrl = null;
let lastResults = null;

// Initialize
document.addEventListener('DOMContentLoaded', init);

async function init() {
    // Check API connection
    await checkConnection();

    // Get current tab URL
    const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tabs[0]) {
        currentUrl = tabs[0].url;
    }

    // Set up event listeners
    analyzeBtn.addEventListener('click', analyzeCurrentPage);
    historyBtn.addEventListener('click', openHistory);
    retryBtn.addEventListener('click', analyzeCurrentPage);
    viewFullBtn.addEventListener('click', openFullReport);
}

async function checkConnection() {
    try {
        const response = await fetch(`${API_BASE}/health`, { timeout: 5000 });
        if (response.ok) {
            statusBadge.textContent = '✓ Connected';
            statusBadge.className = 'status-badge connected';
            analyzeBtn.disabled = false;
        } else {
            throw new Error('API not healthy');
        }
    } catch (error) {
        statusBadge.textContent = '✗ Backend Offline';
        statusBadge.className = 'status-badge disconnected';
        analyzeBtn.disabled = true;
    }
}

async function analyzeCurrentPage() {
    if (!currentUrl) {
        showError('No URL detected');
        return;
    }

    // Show loading
    hideAllSections();
    loadingSection.classList.remove('hidden');

    try {
        const response = await fetch(`${API_BASE}/api/analyze-article`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: currentUrl })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Analysis failed');
        }

        const results = await response.json();
        lastResults = results;
        displayResults(results);

    } catch (error) {
        showError(error.message);
    }
}

function displayResults(results) {
    hideAllSections();
    resultsSection.classList.remove('hidden');

    // Credibility
    const cred = results.credibility || {};
    const credScore = Math.round(cred.credibility_score || 0);
    credibilityScore.textContent = credScore;
    credibilityBar.style.width = `${credScore}%`;
    credibilityBar.className = `score-fill ${getScoreClass(credScore)}`;

    // Bias
    const bias = results.bias || {};
    const biasDir = bias.bias_direction || 'neutral';
    biasValue.textContent = capitalizeFirst(biasDir);
    biasValue.className = `bias-indicator ${biasDir}`;

    // Emotion
    const emotion = results.emotion || {};
    const dominant = emotion.dominant_emotion || 'neutral';
    emotionValue.textContent = capitalizeFirst(dominant);

    // Risk
    const risk = cred.risk_level || 'unknown';
    riskValue.textContent = risk.toUpperCase();
    riskValue.className = `risk-badge ${risk}`;
}

function showError(message) {
    hideAllSections();
    errorSection.classList.remove('hidden');
    errorMessage.textContent = message;
}

function hideAllSections() {
    resultsSection.classList.add('hidden');
    loadingSection.classList.add('hidden');
    errorSection.classList.add('hidden');
}

function getScoreClass(score) {
    if (score >= 70) return 'high';
    if (score >= 40) return 'medium';
    return 'low';
}

function capitalizeFirst(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

function openHistory() {
    chrome.tabs.create({ url: 'http://localhost:3000/history' });
}

function openFullReport() {
    // Store results in local storage and open dashboard
    if (lastResults) {
        chrome.storage.local.set({ lastAnalysis: lastResults }, () => {
            chrome.tabs.create({ url: 'http://localhost:3000' });
        });
    }
}
