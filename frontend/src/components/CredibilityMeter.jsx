/**
 * Credibility Meter Component
 * Visual gauge showing credibility score
 */

import './CredibilityMeter.css';

const CredibilityMeter = ({ data }) => {
  if (!data) return null;

  const score = data.credibility_score || 0;
  const label = data.credibility_label || 'Unknown';
  const riskLevel = data.risk_level || 'unknown';
  const confidence = data.confidence || 0;

  // Determine color class based on score
  const getScoreClass = () => {
    if (score >= 70) return 'high';
    if (score >= 40) return 'medium';
    return 'low';
  };

  // Get risk badge color
  const getRiskBadgeClass = () => {
    switch (riskLevel) {
      case 'low': return 'risk-low';
      case 'medium': return 'risk-medium';
      case 'high': return 'risk-high';
      default: return 'risk-unknown';
    }
  };

  return (
    <div className="credibility-meter card fade-in">
      <div className="card-header">
        <span className="card-icon">📊</span>
        <h3 className="card-title">Credibility Score</h3>
        <span className={`risk-badge ${getRiskBadgeClass()}`}>
          {riskLevel.toUpperCase()} RISK
        </span>
      </div>

      <div className="meter-container">
        {/* Circular Gauge */}
        <div className="gauge-wrapper">
          <svg className="gauge" viewBox="0 0 120 120">
            {/* Background arc */}
            <circle
              className="gauge-bg"
              cx="60"
              cy="60"
              r="50"
              fill="none"
              strokeWidth="12"
            />
            {/* Score arc */}
            <circle
              className={`gauge-fill ${getScoreClass()}`}
              cx="60"
              cy="60"
              r="50"
              fill="none"
              strokeWidth="12"
              strokeDasharray={`${score * 3.14} 314`}
              strokeLinecap="round"
              transform="rotate(-90 60 60)"
            />
          </svg>
          <div className="gauge-text">
            <span className={`score-value ${getScoreClass()}`}>{Math.round(score)}</span>
            <span className="score-max">/100</span>
          </div>
        </div>

        {/* Score bar alternative */}
        <div className="score-details">
          <div className="detail-row">
            <span className="detail-label">Credibility</span>
            <div className="score-bar">
              <div 
                className={`score-fill ${getScoreClass()}`}
                style={{ width: `${score}%` }}
              />
            </div>
            <span className="detail-value">{Math.round(score)}%</span>
          </div>

          <div className="detail-row">
            <span className="detail-label">Confidence</span>
            <div className="score-bar">
              <div 
                className="score-fill high"
                style={{ width: `${confidence}%` }}
              />
            </div>
            <span className="detail-value">{Math.round(confidence)}%</span>
          </div>
        </div>
      </div>

      <div className="credibility-label">
        <span className={`label-text ${getScoreClass()}`}>{label}</span>
        <p className="label-description">
          {score >= 70 && "This article shows indicators of credible journalism."}
          {score >= 40 && score < 70 && "This article has mixed credibility signals."}
          {score < 40 && "This article shows concerning indicators. Verify with other sources."}
        </p>
      </div>
    </div>
  );
};

export default CredibilityMeter;
