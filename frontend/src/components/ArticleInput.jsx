/**
 * Article Input Component
 * Text area and URL input for article submission
 */

import { useState } from 'react';
import './ArticleInput.css';

const ArticleInput = ({ onAnalyze, isLoading }) => {
  const [text, setText] = useState('');
  const [url, setUrl] = useState('');
  const [inputMode, setInputMode] = useState('text'); // 'text' or 'url'

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (inputMode === 'url' && url.trim()) {
      onAnalyze({ url: url.trim() });
    } else if (text.trim()) {
      onAnalyze({ text: text.trim() });
    }
  };

  const handleClear = () => {
    setText('');
    setUrl('');
  };

  const isValid = inputMode === 'url' 
    ? url.trim().length > 0 
    : text.trim().length >= 50;

  return (
    <div className="article-input card">
      <div className="card-header">
        <span className="card-icon">📝</span>
        <h2 className="card-title">Analyze Article</h2>
      </div>

      {/* Input Mode Toggle */}
      <div className="input-mode-toggle">
        <button 
          className={`mode-btn ${inputMode === 'text' ? 'active' : ''}`}
          onClick={() => setInputMode('text')}
        >
          📄 Paste Text
        </button>
        <button 
          className={`mode-btn ${inputMode === 'url' ? 'active' : ''}`}
          onClick={() => setInputMode('url')}
        >
          🔗 Enter URL
        </button>
      </div>

      <form onSubmit={handleSubmit}>
        {inputMode === 'url' ? (
          <div className="input-group">
            <label className="input-label">Article URL</label>
            <input
              type="url"
              className="input"
              placeholder="https://example.com/article..."
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              disabled={isLoading}
            />
          </div>
        ) : (
          <div className="input-group">
            <label className="input-label">
              Article Text 
              <span className="char-count">
                {text.length} characters {text.length < 50 && '(min 50)'}
              </span>
            </label>
            <textarea
              className="input textarea"
              placeholder="Paste the news article text here for analysis..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              disabled={isLoading}
            />
          </div>
        )}

        <div className="button-group">
          <button 
            type="submit" 
            className="btn btn-primary"
            disabled={!isValid || isLoading}
          >
            {isLoading ? (
              <>
                <span className="spinner-small"></span>
                Analyzing...
              </>
            ) : (
              <>🔬 Analyze Article</>
            )}
          </button>
          
          {(text || url) && !isLoading && (
            <button 
              type="button" 
              className="btn btn-secondary"
              onClick={handleClear}
            >
              Clear
            </button>
          )}
        </div>
      </form>

      {/* Sample Articles */}
      <div className="sample-articles">
        <p className="sample-title">Try a sample:</p>
        <div className="sample-buttons">
          <button 
            className="sample-btn"
            onClick={() => {
              setInputMode('text');
              setText(`According to a peer-reviewed study published in Nature, researchers have confirmed that renewable energy adoption has increased by 25% globally. Scientists from Oxford University and MIT collaborated on this comprehensive analysis, which was independently verified by the International Energy Agency. The study followed strict scientific protocols and collected data from 150 countries over a 10-year period.`);
            }}
          >
            ✅ Credible Article
          </button>
          <button 
            className="sample-btn"
            onClick={() => {
              setInputMode('text');
              setText(`SHOCKING! You won't believe what they don't want you to know! This URGENT BREAKING NEWS exposes the UNBELIEVABLE truth about the SECRET conspiracy that has been hidden from the public! Scientists are TERRIFIED and the government is trying to COVER IT UP! Share before they DELETE this!`);
            }}
          >
            ⚠️ Suspicious Article
          </button>
        </div>
      </div>
    </div>
  );
};

export default ArticleInput;
