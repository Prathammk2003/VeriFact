/**
 * News Credibility Analyzer - Main App Component
 */

import { useState } from 'react';
import { 
  ArticleInput, 
  CredibilityMeter, 
  BiasSpectrum, 
  EmotionChart, 
  ExplanationView,
  FactCheckPanel
} from './components';
import { analyzeArticle } from './services/api';
import './App.css';

function App() {
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);
  const [analyzedText, setAnalyzedText] = useState('');

  const handleAnalyze = async ({ text, url }) => {
    setIsLoading(true);
    setError(null);
    setResults(null);
    setAnalyzedText(text || '');

    try {
      const data = await analyzeArticle({ text, url });
      setResults(data);
      // Use extracted text from response if available, otherwise use input text
      setAnalyzedText(data.extracted_text || text || '');
    } catch (err) {
      console.error('Analysis error:', err);
      setError(
        err.response?.data?.detail || 
        err.message || 
        'An error occurred while analyzing the article'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="container">
          <div className="header-content">
            <h1 className="app-title">
              <span className="title-icon">🔍</span>
              <span className="text-gradient">News Credibility Analyzer</span>
            </h1>
            <p className="app-subtitle">
              Explainable AI for detecting bias, credibility, and emotional manipulation
            </p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="app-main">
        <div className="container">
          {/* Input Section */}
          <ArticleInput onAnalyze={handleAnalyze} isLoading={isLoading} />

          {/* Loading State */}
          {isLoading && (
            <div className="loading-container card">
              <div className="spinner"></div>
              <p className="loading-text">Analyzing article with AI models...</p>
              <p className="loading-subtext">This may take a moment for first-time model loading</p>
            </div>
          )}

          {/* Error State */}
          {error && (
            <div className="error-container card">
              <span className="error-icon">⚠️</span>
              <h3>Analysis Error</h3>
              <p>{error}</p>
              <button 
                className="btn btn-secondary"
                onClick={() => setError(null)}
              >
                Dismiss
              </button>
            </div>
          )}

          {/* Results */}
          {results && !isLoading && (
            <div className="results-section fade-in">
              <div className="results-header">
                <h2 className="results-title">
                  📊 Analysis Results
                  {results.title && (
                    <span className="article-title">: {results.title}</span>
                  )}
                </h2>
                <span className="text-length">
                  Analyzed {results.text_length} characters
                </span>
              </div>

              {/* Results Grid */}
              <div className="results-grid">
                {/* Credibility */}
                <div className="result-item">
                  <CredibilityMeter data={results.credibility} />
                </div>

                {/* Bias */}
                <div className="result-item">
                  <BiasSpectrum data={results.bias} />
                </div>

                {/* Emotion */}
                <div className="result-item full-width">
                  <EmotionChart data={results.emotion} />
                </div>

                {/* Explanation */}
                <div className="result-item full-width">
                  <ExplanationView data={results.explanation} />
                </div>

                {/* Fact Check Panel */}
                <div className="result-item full-width">
                  <FactCheckPanel text={analyzedText || results.extracted_text || results.content || 'Analysis complete'} />
                </div>
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <div className="container">
          <p className="footer-note">
            This tool provides AI-based analysis. Always verify important information with multiple sources.
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
