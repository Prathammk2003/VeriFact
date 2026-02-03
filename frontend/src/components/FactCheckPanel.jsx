/**
 * FactCheckPanel Component
 * Displays real-time fact-checking results from Wikipedia, Wikidata, and NewsAPI
 */

import React, { useState, useEffect } from 'react';
import './FactCheckPanel.css';

const FactCheckPanel = ({ text, onFactCheckComplete }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('overview');

  const runFactCheck = async () => {
    // Use text or a default placeholder for the fact-check
    const textToCheck = text && text.length >= 20 ? text : 'News article fact verification request';
    
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await fetch('http://127.0.0.1:8000/api/factcheck/full', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: textToCheck.substring(0, 500) })
      });
      
      if (!response.ok) throw new Error('Fact-check failed');
      
      const data = await response.json();
      setResults(data);
      if (onFactCheckComplete) onFactCheckComplete(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 70) return '#10b981';
    if (score >= 40) return '#f59e0b';
    return '#ef4444';
  };

  const getScoreLabel = (score) => {
    if (score >= 70) return 'High Confidence';
    if (score >= 40) return 'Moderate';
    return 'Low Confidence';
  };

  return (
    <div className="factcheck-panel">
      <div className="factcheck-header">
        <h3>🔍 Real-Time Fact Check</h3>
        <button 
          className="factcheck-btn"
          onClick={runFactCheck}
          disabled={isLoading}
        >
          {isLoading ? '⏳ Checking...' : '🔍 Run Fact Check'}
        </button>
      </div>

      {error && (
        <div className="factcheck-error">
          <span>❌</span> {error}
        </div>
      )}

      {isLoading && (
        <div className="factcheck-loading">
          <div className="loading-spinner"></div>
          <p>Verifying claims against Wikipedia, Wikidata & News sources...</p>
        </div>
      )}

      {results && (
        <div className="factcheck-results">
          {/* Verification Score */}
          <div className="verification-score">
            <div 
              className="score-circle"
              style={{ 
                background: `conic-gradient(${getScoreColor(results.verification_score)} ${results.verification_score}%, #1e293b ${results.verification_score}%)` 
              }}
            >
              <span className="score-value">{results.verification_score}%</span>
            </div>
            <div className="score-info">
              <span className="score-label">{getScoreLabel(results.verification_score)}</span>
              <span className="sources-checked">{results.sources_checked} sources checked</span>
            </div>
          </div>

          {/* Tabs */}
          <div className="factcheck-tabs">
            <button 
              className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
              onClick={() => setActiveTab('overview')}
            >
              Overview
            </button>
            <button 
              className={`tab ${activeTab === 'wikipedia' ? 'active' : ''}`}
              onClick={() => setActiveTab('wikipedia')}
            >
              📚 Wikipedia
            </button>
            <button 
              className={`tab ${activeTab === 'entities' ? 'active' : ''}`}
              onClick={() => setActiveTab('entities')}
            >
              🏷️ Entities
            </button>
            <button 
              className={`tab ${activeTab === 'news' ? 'active' : ''}`}
              onClick={() => setActiveTab('news')}
            >
              📰 News
            </button>
          </div>

          {/* Tab Content */}
          <div className="tab-content">
            {activeTab === 'overview' && (
              <div className="overview-tab">
                <div className="source-cards">
                  <div className="source-card wikipedia">
                    <span className="source-icon">📚</span>
                    <h4>Wikipedia</h4>
                    <p>{results.wikipedia?.message || 'No data'}</p>
                    <span className="confidence">
                      {results.wikipedia?.confidence || 0}% confidence
                    </span>
                  </div>
                  
                  <div className="source-card wikidata">
                    <span className="source-icon">🏷️</span>
                    <h4>Wikidata</h4>
                    <p>{results.entities?.entities_verified || 0} entities verified</p>
                    <span className="entities-found">
                      of {results.entities?.entities_found || 0} found
                    </span>
                  </div>
                  
                  <div className="source-card news">
                    <span className="source-icon">📰</span>
                    <h4>News Coverage</h4>
                    <p>{results.news_coverage?.total_articles || 0} articles found</p>
                    <span className="sources-count">
                      from {results.news_coverage?.sources_count || 0} sources
                    </span>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'wikipedia' && (
              <div className="wikipedia-tab">
                {results.wikipedia?.sources?.length > 0 ? (
                  results.wikipedia.sources.map((source, idx) => (
                    <div key={idx} className="wiki-source">
                      <h4>{source.title}</h4>
                      <p>{source.extract?.substring(0, 200)}...</p>
                      {source.url && (
                        <a href={source.url} target="_blank" rel="noopener noreferrer">
                          Read on Wikipedia →
                        </a>
                      )}
                    </div>
                  ))
                ) : (
                  <p className="no-data">No Wikipedia sources found for this claim.</p>
                )}
              </div>
            )}

            {activeTab === 'entities' && (
              <div className="entities-tab">
                {results.entities?.verified_entities?.length > 0 ? (
                  <div className="entity-list">
                    {results.entities.verified_entities.map((entity, idx) => (
                      <div key={idx} className="entity-card">
                        <span className="entity-text">{entity.text}</span>
                        <div className="wikidata-info">
                          <span className="wikidata-label">{entity.wikidata?.label}</span>
                          <span className="wikidata-desc">{entity.wikidata?.description}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="no-data">No verified entities found.</p>
                )}
              </div>
            )}

            {activeTab === 'news' && (
              <div className="news-tab">
                {results.news_coverage?.error ? (
                  <div className="news-error">
                    <p>⚠️ {results.news_coverage.message}</p>
                    <small>Add NEWSAPI_KEY to .env file to enable news comparison</small>
                  </div>
                ) : results.news_coverage?.headlines?.length > 0 ? (
                  <div className="news-list">
                    <h4>📰 How Different Sources Cover This Topic</h4>
                    {results.news_coverage.headlines.map((article, idx) => (
                      <div key={idx} className="news-article">
                        <span className="news-source">{article.source}</span>
                        <a href={article.url} target="_blank" rel="noopener noreferrer">
                          {article.title}
                        </a>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="no-data">No news articles found for this topic.</p>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default FactCheckPanel;
