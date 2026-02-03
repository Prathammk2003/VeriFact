"""
Flask Prototype Application
Quick testing interface for news analysis models
"""

from flask import Flask, request, jsonify, render_template_string
from analyzer import (
    TextPreprocessor,
    CredibilityAnalyzer,
    BiasAnalyzer,
    EmotionAnalyzer,
    ExplainabilityEngine
)

app = Flask(__name__)

# Initialize analyzers (lazy loading to handle missing models gracefully)
preprocessor = None
credibility_analyzer = None
bias_analyzer = None
emotion_analyzer = None
explainer = None


def init_analyzers():
    """Initialize all analyzers"""
    global preprocessor, credibility_analyzer, bias_analyzer, emotion_analyzer, explainer
    
    print("Initializing analyzers...")
    preprocessor = TextPreprocessor()
    credibility_analyzer = CredibilityAnalyzer()
    bias_analyzer = BiasAnalyzer()
    emotion_analyzer = EmotionAnalyzer()
    explainer = ExplainabilityEngine()
    print("All analyzers initialized!")


# HTML Template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>News Credibility Analyzer - Prototype</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            color: #fff;
            padding: 2rem;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
        }
        
        h1 {
            text-align: center;
            font-size: 2.5rem;
            margin-bottom: 2rem;
            background: linear-gradient(90deg, #00d4ff, #7b2cbf);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .input-section {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 2rem;
            margin-bottom: 2rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        textarea {
            width: 100%;
            height: 200px;
            padding: 1rem;
            border-radius: 10px;
            border: none;
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
            font-size: 1rem;
            resize: vertical;
        }
        
        textarea::placeholder {
            color: rgba(255, 255, 255, 0.5);
        }
        
        .url-input {
            width: 100%;
            padding: 1rem;
            border-radius: 10px;
            border: none;
            background: rgba(255, 255, 255, 0.1);
            color: #fff;
            font-size: 1rem;
            margin-bottom: 1rem;
        }
        
        .btn {
            background: linear-gradient(90deg, #00d4ff, #7b2cbf);
            color: white;
            border: none;
            padding: 1rem 2rem;
            font-size: 1.1rem;
            border-radius: 10px;
            cursor: pointer;
            width: 100%;
            margin-top: 1rem;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(0, 212, 255, 0.3);
        }
        
        .btn:disabled {
            background: #666;
            cursor: not-allowed;
        }
        
        .results {
            display: none;
        }
        
        .results.show {
            display: block;
        }
        
        .result-card {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 15px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .result-card h3 {
            color: #00d4ff;
            margin-bottom: 1rem;
            font-size: 1.3rem;
        }
        
        .score-bar {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            height: 30px;
            overflow: hidden;
            margin: 0.5rem 0;
        }
        
        .score-fill {
            height: 100%;
            border-radius: 10px;
            transition: width 0.5s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
        }
        
        .score-fill.high {
            background: linear-gradient(90deg, #00c853, #69f0ae);
        }
        
        .score-fill.medium {
            background: linear-gradient(90deg, #ffc107, #ffeb3b);
            color: #000;
        }
        
        .score-fill.low {
            background: linear-gradient(90deg, #ff5252, #ff1744);
        }
        
        .bias-spectrum {
            display: flex;
            align-items: center;
            margin: 1rem 0;
        }
        
        .spectrum-bar {
            flex: 1;
            height: 20px;
            background: linear-gradient(90deg, #2196f3, #9e9e9e, #f44336);
            border-radius: 10px;
            position: relative;
        }
        
        .spectrum-marker {
            position: absolute;
            top: -5px;
            width: 30px;
            height: 30px;
            background: #fff;
            border-radius: 50%;
            transform: translateX(-50%);
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
        }
        
        .emotion-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        
        .emotion-tag {
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
        }
        
        .emotion-tag.fear { background: #9c27b0; }
        .emotion-tag.anger { background: #f44336; }
        .emotion-tag.joy { background: #4caf50; }
        .emotion-tag.sadness { background: #2196f3; }
        .emotion-tag.surprise { background: #ff9800; }
        .emotion-tag.disgust { background: #795548; }
        .emotion-tag.neutral { background: #607d8b; }
        
        .explanation-list {
            list-style: none;
            padding: 0;
        }
        
        .explanation-list li {
            padding: 0.5rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .explanation-list li:last-child {
            border-bottom: none;
        }
        
        .highlight-positive {
            background: rgba(76, 175, 80, 0.3);
            padding: 2px 4px;
            border-radius: 3px;
        }
        
        .highlight-negative {
            background: rgba(244, 67, 54, 0.3);
            padding: 2px 4px;
            border-radius: 3px;
        }
        
        .loading {
            text-align: center;
            padding: 2rem;
            display: none;
        }
        
        .loading.show {
            display: block;
        }
        
        .spinner {
            border: 4px solid rgba(255, 255, 255, 0.1);
            border-top: 4px solid #00d4ff;
            border-radius: 50%;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 0 auto 1rem;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .or-divider {
            text-align: center;
            color: rgba(255, 255, 255, 0.5);
            margin: 1rem 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 News Credibility Analyzer</h1>
        <p style="text-align: center; margin-bottom: 2rem; opacity: 0.7;">
            Explainable AI for detecting bias, credibility, and emotional manipulation
        </p>
        
        <div class="input-section">
            <input type="text" class="url-input" id="urlInput" 
                   placeholder="Paste article URL here...">
            
            <div class="or-divider">— OR —</div>
            
            <textarea id="textInput" 
                      placeholder="Paste article text here for analysis..."></textarea>
            
            <button class="btn" onclick="analyzeArticle()">
                🔬 Analyze Article
            </button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Analyzing article with AI models...</p>
        </div>
        
        <div class="results" id="results">
            <!-- Results will be inserted here -->
        </div>
    </div>
    
    <script>
        async function analyzeArticle() {
            const urlInput = document.getElementById('urlInput').value.trim();
            const textInput = document.getElementById('textInput').value.trim();
            
            if (!urlInput && !textInput) {
                alert('Please enter a URL or paste article text');
                return;
            }
            
            // Show loading
            document.getElementById('loading').classList.add('show');
            document.getElementById('results').classList.remove('show');
            
            try {
                const response = await fetch('/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        url: urlInput || null,
                        text: textInput || null
                    })
                });
                
                const data = await response.json();
                
                if (data.error) {
                    throw new Error(data.error);
                }
                
                displayResults(data);
            } catch (error) {
                alert('Error: ' + error.message);
            } finally {
                document.getElementById('loading').classList.remove('show');
            }
        }
        
        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            
            // Determine score classes
            const credClass = data.credibility.credibility_score >= 70 ? 'high' : 
                             data.credibility.credibility_score >= 40 ? 'medium' : 'low';
            
            const manipClass = data.emotion.manipulation_score <= 35 ? 'high' :
                              data.emotion.manipulation_score <= 60 ? 'medium' : 'low';
            
            // Calculate bias position (0-100, 50 is center)
            const biasPosition = 50 + (data.bias.bias_direction === 'left' ? 
                                       -data.bias.bias_intensity/2 : 
                                       data.bias.bias_direction === 'right' ?
                                       data.bias.bias_intensity/2 : 0);
            
            resultsDiv.innerHTML = `
                <div class="result-card">
                    <h3>📊 Credibility Score</h3>
                    <div class="score-bar">
                        <div class="score-fill ${credClass}" 
                             style="width: ${data.credibility.credibility_score}%">
                            ${data.credibility.credibility_score}%
                        </div>
                    </div>
                    <p style="margin-top: 0.5rem; opacity: 0.8;">
                        ${data.credibility.credibility_label} • Risk: ${data.credibility.risk_level}
                    </p>
                </div>
                
                <div class="result-card">
                    <h3>⚖️ Political Bias</h3>
                    <div class="bias-spectrum">
                        <span>Left</span>
                        <div class="spectrum-bar" style="margin: 0 1rem;">
                            <div class="spectrum-marker" style="left: ${biasPosition}%"></div>
                        </div>
                        <span>Right</span>
                    </div>
                    <p style="opacity: 0.8;">
                        Direction: <strong>${data.bias.bias_direction}</strong> • 
                        Intensity: ${data.bias.bias_intensity}%
                    </p>
                    <p style="opacity: 0.8; margin-top: 0.5rem;">
                        Sensationalism: ${data.bias.sensationalism.level} 
                        (${data.bias.sensationalism.score}%)
                    </p>
                </div>
                
                <div class="result-card">
                    <h3>😨 Emotional Analysis</h3>
                    <div class="emotion-tags">
                        ${data.emotion.top_emotions.map(e => 
                            `<span class="emotion-tag ${e.emotion}">${e.emotion}: ${e.score}%</span>`
                        ).join('')}
                    </div>
                    <div class="score-bar" style="margin-top: 1rem;">
                        <div class="score-fill ${manipClass}" 
                             style="width: ${data.emotion.manipulation_score}%">
                            Manipulation: ${data.emotion.manipulation_score}%
                        </div>
                    </div>
                </div>
                
                <div class="result-card">
                    <h3>💡 Explanation</h3>
                    <p style="margin-bottom: 1rem;">${data.explanation.summary}</p>
                    <h4 style="color: #00d4ff; margin-bottom: 0.5rem;">Recommendations:</h4>
                    <ul class="explanation-list">
                        ${data.explanation.recommendations.map(r => 
                            `<li>• ${r}</li>`
                        ).join('')}
                    </ul>
                </div>
            `;
            
            resultsDiv.classList.add('show');
        }
    </script>
</body>
</html>
"""


@app.route('/')
def home():
    """Render the main analysis interface"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Main analysis endpoint
    Accepts URL or text, returns full analysis
    """
    if not credibility_analyzer:
        init_analyzers()
    
    data = request.get_json()
    url = data.get('url')
    text = data.get('text')
    
    # Extract text from URL if provided
    if url:
        extraction = preprocessor.extract_from_url(url)
        if not extraction['success']:
            return jsonify({
                "error": f"Failed to extract article: {extraction.get('error', 'Unknown error')}"
            }), 400
        text = extraction['text']
        title = extraction['title']
    else:
        title = "Direct Text Input"
    
    # Validate text
    if not text or not preprocessor.is_valid_text(text):
        return jsonify({
            "error": "Text is too short for analysis (minimum 50 characters)"
        }), 400
    
    # Clean text
    cleaned_text = preprocessor.clean_text(text)
    
    # Run all analyses
    credibility_result = credibility_analyzer.analyze(cleaned_text)
    bias_result = bias_analyzer.analyze(cleaned_text)
    emotion_result = emotion_analyzer.analyze(cleaned_text)
    
    # Generate explanations
    explanation_result = explainer.generate_full_explanation(
        cleaned_text,
        credibility_result,
        bias_result,
        emotion_result
    )
    
    return jsonify({
        "title": title,
        "text_length": len(cleaned_text),
        "credibility": credibility_result,
        "bias": bias_result,
        "emotion": emotion_result,
        "explanation": explanation_result
    })


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "analyzers_loaded": credibility_analyzer is not None
    })


if __name__ == '__main__':
    print("\n" + "="*50)
    print("🔍 News Credibility Analyzer - Flask Prototype")
    print("="*50 + "\n")
    
    init_analyzers()
    
    print("\n" + "="*50)
    print("Starting server at http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
