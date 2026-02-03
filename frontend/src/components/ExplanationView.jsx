/**
 * Explanation View Component
 * Shows AI explanations and recommendations
 */

import './ExplanationView.css';

const ExplanationView = ({ data }) => {
  if (!data) return null;

  const summary = data.summary || '';
  const recommendations = data.recommendations || [];
  const credibilityExplanation = data.credibility_explanation || {};
  const biasExplanation = data.bias_explanation || {};
  const emotionExplanation = data.emotion_explanation || {};

  return (
    <div className="explanation-view card fade-in">
      <div className="card-header">
        <span className="card-icon">💡</span>
        <h3 className="card-title">AI Explanation</h3>
      </div>

      {/* Summary */}
      <div className="summary-section">
        <p className="summary-text">{summary}</p>
      </div>

      {/* Credibility Factors */}
      <div className="factors-section">
        <h4 className="section-title">Credibility Factors</h4>
        
        {credibilityExplanation.credibility_boosters?.length > 0 && (
          <div className="factor-group positive">
            <h5 className="factor-label">✅ Credibility Boosters</h5>
            <ul className="factor-list">
              {credibilityExplanation.credibility_boosters.map((item, index) => (
                <li key={index} className="factor-item">
                  <span className="phrase-highlight positive">"{item.phrase}"</span>
                  <span className="phrase-reason">{item.reason}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {credibilityExplanation.credibility_reducers?.length > 0 && (
          <div className="factor-group negative">
            <h5 className="factor-label">⚠️ Credibility Concerns</h5>
            <ul className="factor-list">
              {credibilityExplanation.credibility_reducers.map((item, index) => (
                <li key={index} className="factor-item">
                  <span className="phrase-highlight negative">"{item.phrase}"</span>
                  <span className="phrase-reason">{item.reason}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {!credibilityExplanation.credibility_boosters?.length && 
         !credibilityExplanation.credibility_reducers?.length && (
          <p className="no-factors">No specific credibility indicators detected.</p>
        )}
      </div>

      {/* Bias Indicators */}
      <div className="factors-section">
        <h4 className="section-title">Bias Indicators</h4>
        
        <div className="bias-indicators">
          {biasExplanation.left_indicators?.length > 0 && (
            <div className="indicator-group left">
              <h5 className="indicator-label">← Left-Leaning Phrases</h5>
              <div className="indicator-chips">
                {biasExplanation.left_indicators.map((item, index) => (
                  <span key={index} className="indicator-chip left">
                    {item.phrase}
                  </span>
                ))}
              </div>
            </div>
          )}

          {biasExplanation.right_indicators?.length > 0 && (
            <div className="indicator-group right">
              <h5 className="indicator-label">Right-Leaning Phrases →</h5>
              <div className="indicator-chips">
                {biasExplanation.right_indicators.map((item, index) => (
                  <span key={index} className="indicator-chip right">
                    {item.phrase}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {!biasExplanation.left_indicators?.length && 
         !biasExplanation.right_indicators?.length && (
          <p className="no-factors">No strong bias indicators detected.</p>
        )}
      </div>

      {/* Emotional Phrases */}
      {emotionExplanation.emotional_phrases?.length > 0 && (
        <div className="factors-section">
          <h4 className="section-title">Emotional Phrases Detected</h4>
          <div className="emotional-phrases">
            {emotionExplanation.emotional_phrases.map((item, index) => (
              <div key={index} className="emotional-phrase">
                <span className={`phrase-chip ${item.emotion}`}>
                  {item.phrase}
                </span>
                <span className="phrase-emotion">{item.emotion}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Reasoning */}
      {credibilityExplanation.reasoning?.length > 0 && (
        <div className="reasoning-section">
          <h4 className="section-title">Analysis Reasoning</h4>
          <ul className="reasoning-list">
            {credibilityExplanation.reasoning.map((reason, index) => (
              <li key={index}>{reason}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Recommendations */}
      <div className="recommendations-section">
        <h4 className="section-title">📋 Recommendations for Readers</h4>
        <ul className="recommendation-list">
          {recommendations.map((rec, index) => (
            <li key={index} className="recommendation-item">
              <span className="recommendation-icon">💡</span>
              <span>{rec}</span>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
};

export default ExplanationView;
