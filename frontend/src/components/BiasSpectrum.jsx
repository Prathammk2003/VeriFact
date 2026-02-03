/**
 * Bias Spectrum Component
 * Visualizes political bias on left-center-right spectrum
 */

import './BiasSpectrum.css';

const BiasSpectrum = ({ data }) => {
  if (!data) return null;

  const direction = data.bias_direction || 'neutral';
  const intensity = data.bias_intensity || 0;
  const sensationalism = data.sensationalism || {};
  const confidence = data.confidence || 0;

  // Calculate marker position (0 = left, 50 = center, 100 = right)
  const getMarkerPosition = () => {
    if (direction === 'left') {
      return 50 - (intensity / 2);
    } else if (direction === 'right') {
      return 50 + (intensity / 2);
    }
    return 50;
  };

  // Get direction label with emoji
  const getDirectionLabel = () => {
    switch (direction) {
      case 'left': return '← Left-Leaning';
      case 'right': return 'Right-Leaning →';
      default: return '⚖️ Neutral/Balanced';
    }
  };

  // Get sensationalism level class
  const getSensationalismClass = () => {
    const level = sensationalism.level || 'low';
    return level;
  };

  return (
    <div className="bias-spectrum-card card fade-in">
      <div className="card-header">
        <span className="card-icon">⚖️</span>
        <h3 className="card-title">Political Bias Analysis</h3>
      </div>

      {/* Main Spectrum */}
      <div className="spectrum-container">
        <div className="bias-spectrum">
          <span className="spectrum-label left">Left</span>
          <div className="spectrum-bar">
            <div className="spectrum-zones">
              <div className="zone zone-left"></div>
              <div className="zone zone-center"></div>
              <div className="zone zone-right"></div>
            </div>
            <div 
              className="spectrum-marker"
              style={{ left: `${getMarkerPosition()}%` }}
            />
          </div>
          <span className="spectrum-label right">Right</span>
        </div>

        <div className="bias-result">
          <span className={`direction-label ${direction}`}>
            {getDirectionLabel()}
          </span>
          <span className="intensity-value">
            Intensity: {Math.round(intensity)}%
          </span>
        </div>
      </div>

      {/* Sensationalism Section */}
      <div className="sensationalism-section">
        <h4 className="section-title">Sensationalism Level</h4>
        
        <div className="sensationalism-meter">
          <div className="meter-labels">
            <span>Low</span>
            <span>Medium</span>
            <span>High</span>
          </div>
          <div className="meter-bar">
            <div 
              className={`meter-fill ${getSensationalismClass()}`}
              style={{ width: `${sensationalism.score || 0}%` }}
            />
          </div>
        </div>

        <div className="sensationalism-stats">
          <div className="stat-item">
            <span className="stat-icon">📢</span>
            <span className="stat-value">{sensationalism.sensational_words_found || 0}</span>
            <span className="stat-label">Sensational Words</span>
          </div>
          <div className="stat-item">
            <span className="stat-icon">❗</span>
            <span className="stat-value">{sensationalism.exclamation_marks || 0}</span>
            <span className="stat-label">Exclamations</span>
          </div>
          <div className="stat-item">
            <span className="stat-icon">🔠</span>
            <span className="stat-value">{sensationalism.caps_words || 0}</span>
            <span className="stat-label">ALL CAPS Words</span>
          </div>
        </div>
      </div>

      {/* Confidence */}
      <div className="confidence-footer">
        <span className="confidence-label">Analysis Confidence:</span>
        <span className="confidence-value">{Math.round(confidence)}%</span>
      </div>
    </div>
  );
};

export default BiasSpectrum;
