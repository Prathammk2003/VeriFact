/**
 * API Service for News Analyzer
 * Handles all API calls to the FastAPI backend
 */

import axios from 'axios';

const API_BASE = '/api';

// Create axios instance with default config
const api = axios.create({
    baseURL: API_BASE,
    timeout: 120000, // 2 minutes for ML model processing
    headers: {
        'Content-Type': 'application/json'
    }
});

/**
 * Analyze article - full analysis with all components
 * @param {Object} params - { text?: string, url?: string }
 * @returns {Promise} Analysis results
 */
export const analyzeArticle = async ({ text, url }) => {
    const response = await api.post('/analyze-article', { text, url });
    return response.data;
};

/**
 * Get credibility score only
 * @param {string} text - Article text
 * @returns {Promise} Credibility analysis
 */
export const getCredibilityScore = async (text) => {
    const response = await api.post('/credibility-score', { text });
    return response.data;
};

/**
 * Get bias report only
 * @param {string} text - Article text
 * @returns {Promise} Bias analysis
 */
export const getBiasReport = async (text) => {
    const response = await api.post('/bias-report', { text });
    return response.data;
};

/**
 * Get emotion analysis only
 * @param {string} text - Article text
 * @returns {Promise} Emotion analysis
 */
export const getEmotionAnalysis = async (text) => {
    const response = await api.post('/emotion-analysis', { text });
    return response.data;
};

/**
 * Get AI explanations
 * @param {string} text - Article text
 * @returns {Promise} Explanation details
 */
export const getExplanation = async (text) => {
    const response = await api.post('/explanation', { text });
    return response.data;
};

/**
 * Extract article from URL
 * @param {string} url - Article URL
 * @returns {Promise} Extracted article content
 */
export const extractArticle = async (url) => {
    const response = await api.post('/extract-article', { url });
    return response.data;
};

/**
 * Get health status
 * @returns {Promise} Health check response
 */
export const getHealth = async () => {
    const response = await api.get('/health');
    return response.data;
};

/**
 * Get models info
 * @returns {Promise} Model information
 */
export const getModelsInfo = async () => {
    const response = await api.get('/models-info');
    return response.data;
};

export default api;
