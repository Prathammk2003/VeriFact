/**
 * Content Script - Injected into web pages
 * Provides floating analysis badge on news sites
 */

// Check if this looks like a news article page
function isArticlePage() {
    // Look for article indicators
    const hasArticle = document.querySelector('article') !== null;
    const hasLongText = document.body.innerText.length > 2000;
    const hasNewsIndicators = /news|article|story|post|blog/i.test(window.location.href);

    return (hasArticle || hasLongText) && hasNewsIndicators;
}

// Create floating badge
function createFloatingBadge() {
    const badge = document.createElement('div');
    badge.id = 'news-analyzer-badge';
    badge.innerHTML = `
    <div class="na-badge-content">
      <span class="na-icon">🔍</span>
      <span class="na-text">Analyze</span>
    </div>
  `;

    badge.addEventListener('click', () => {
        // Open extension popup or trigger analysis
        chrome.runtime.sendMessage({ action: 'analyzeCurrentPage' });
    });

    document.body.appendChild(badge);
}

// Initialize on article pages
if (isArticlePage()) {
    createFloatingBadge();
}

// Listen for messages from popup
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'getPageContent') {
        // Extract article content
        const article = document.querySelector('article');
        const content = article ? article.innerText : document.body.innerText;
        sendResponse({ content: content.substring(0, 10000) });
    }
    return true;
});
