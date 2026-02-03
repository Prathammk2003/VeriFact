/**
 * Emotion Chart Component
 * Displays emotion analysis with visual breakdown
 */

import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import './EmotionChart.css';

const EMOTION_COLORS = {
  fear: '#9c27b0',
  anger: '#f44336',
  joy: '#4caf50',
  sadness: '#2196f3',
  surprise: '#ff9800',
  disgust: '#795548',
  neutral: '#607d8b'
};

const EmotionChart = ({ data }) => {
  if (!data) return null;

  const topEmotions = data.top_emotions || [];
  const dominantEmotion = data.dominant_emotion || 'neutral';
  const manipulationScore = data.manipulation_score || 0;
  const manipulationLevel = data.manipulation_level || 'low';
  const intensity = data.emotional_intensity || 'low';

  // Prepare chart data
  const chartData = topEmotions.map(e => ({
    name: e.emotion.charAt(0).toUpperCase() + e.emotion.slice(1),
    value: e.score,
    color: EMOTION_COLORS[e.emotion] || '#607d8b'
  }));

  // Get manipulation level class
  const getManipulationClass = () => {
    switch (manipulationLevel) {
      case 'high': return 'danger';
      case 'medium': return 'warning';
      default: return 'success';
    }
  };

  return (
    <div className="emotion-chart card fade-in">
      <div className="card-header">
        <span className="card-icon">😨</span>
        <h3 className="card-title">Emotional Analysis</h3>
      </div>

      <div className="emotion-content">
        {/* Emotion Chart */}
        <div className="chart-section">
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                formatter={(value) => `${value.toFixed(1)}%`}
                contentStyle={{
                  background: 'rgba(0,0,0,0.8)',
                  border: 'none',
                  borderRadius: '8px',
                  color: '#fff'
                }}
              />
            </PieChart>
          </ResponsiveContainer>

          {/* Dominant Emotion */}
          <div className="dominant-emotion">
            <span className="dominant-label">Dominant Emotion</span>
            <span 
              className={`dominant-value tag ${dominantEmotion}`}
              style={{ background: EMOTION_COLORS[dominantEmotion] }}
            >
              {dominantEmotion.charAt(0).toUpperCase() + dominantEmotion.slice(1)}
            </span>
          </div>
        </div>

        {/* Emotion Tags */}
        <div className="emotion-tags-section">
          <h4 className="section-label">Top Emotions Detected</h4>
          <div className="emotion-tags">
            {topEmotions.map((emotion, index) => (
              <span 
                key={index} 
                className={`tag ${emotion.emotion}`}
              >
                {emotion.emotion}: {emotion.score.toFixed(1)}%
              </span>
            ))}
          </div>
        </div>

        {/* Manipulation Meter */}
        <div className="manipulation-section">
          <div className="manipulation-header">
            <h4 className="section-label">Emotional Manipulation Score</h4>
            <span className={`manipulation-badge ${getManipulationClass()}`}>
              {manipulationLevel.toUpperCase()}
            </span>
          </div>
          
          <div className="manipulation-meter">
            <div className="score-bar">
              <div 
                className={`score-fill ${getManipulationClass() === 'danger' ? 'low' : getManipulationClass() === 'warning' ? 'medium' : 'high'}`}
                style={{ width: `${manipulationScore}%` }}
              />
            </div>
            <span className="manipulation-value">{Math.round(manipulationScore)}%</span>
          </div>

          <p className="manipulation-description">
            {manipulationLevel === 'high' && 
              "⚠️ High emotional manipulation detected. The article uses strong emotional language to influence readers."}
            {manipulationLevel === 'medium' && 
              "Moderate emotional content present. Some emotionally charged language detected."}
            {manipulationLevel === 'low' && 
              "Low emotional manipulation. The article maintains a relatively neutral emotional tone."}
          </p>
        </div>

        {/* Intensity Badge */}
        <div className="intensity-section">
          <span className="intensity-label">Emotional Intensity:</span>
          <span className={`intensity-badge ${intensity}`}>
            {intensity.toUpperCase()}
          </span>
        </div>
      </div>
    </div>
  );
};

export default EmotionChart;
