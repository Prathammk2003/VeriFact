# 🔍 Explainable AI News Credibility & Bias Analyzer

An AI-powered full-stack application that analyzes news articles for credibility, political bias, emotional manipulation, and provides explainable insights into WHY an article is flagged.

## ✨ Features

- **Credibility Detection** - Detect fake news using RoBERTa transformer models
- **Political Bias Analysis** - Identify left/center/right leaning bias
- **Emotional Manipulation Detection** - Detect fear, anger, and sensationalism
- **Explainable AI** - Understand WHY the article was flagged with highlighted text
- **URL Extraction** - Automatically extract and analyze articles from URLs
- **Beautiful Dashboard** - Modern React frontend with visualizations

## 🚀 Advanced Features (Phase 2)

- **Automated Fact-Checking** - Verify claims against Google Fact Check API
- **LLM Deep Reasoning** - AI-powered explanations using GPT-4/Llama 3
- **Analysis History** - SQLite database tracking all analyses
- **Source Trust Mapping** - Track credibility trends per news domain
- **Browser Extension** - Chrome/Edge extension for instant analysis
- **Image Analysis** - Detect manipulation in article images

## 🏗️ Project Structure

```
project/
├── prototype/              # Flask prototype for model experiments
│   ├── app.py              # Flask web interface
│   ├── analyzer/           # NLP analysis modules
│   │   ├── preprocessor.py
│   │   ├── credibility.py
│   │   ├── bias.py
│   │   ├── emotion.py
│   │   └── explainer.py
│   └── requirements.txt
│
├── backend/                # FastAPI production backend
│   ├── main.py             # FastAPI app
│   ├── routers/            # API routes
│   ├── services/           # Business logic
│   ├── models/             # Pydantic schemas
│   └── tests/              # PyTest tests
│
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── services/       # API client
│   │   ├── App.jsx
│   │   └── index.css       # Design system
│   └── package.json
│
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

### 1. Start Flask Prototype (Quick Testing)

```bash
cd prototype
pip install -r requirements.txt
python app.py
```

Visit: http://localhost:5000

### 2. Start FastAPI Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

API Docs: http://localhost:8000/docs

### 3. Start React Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit: http://localhost:3000

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze-article` | Full analysis with all components |
| POST | `/api/credibility-score` | Credibility only |
| POST | `/api/bias-report` | Bias analysis only |
| POST | `/api/emotion-analysis` | Emotion detection only |
| POST | `/api/explanation` | AI explanations |
| GET | `/api/models-info` | Loaded models info |
| GET | `/health` | Health check |

### Example Request

```bash
curl -X POST http://localhost:8000/api/analyze-article \
  -H "Content-Type: application/json" \
  -d '{"text": "Your news article text here..."}'
```

## 🧠 ML Models Used

| Component | Model | Source |
|-----------|-------|--------|
| Credibility | RoBERTa | `hamzab/roberta-fake-news-classification` |
| Bias | DistilRoBERTa | `valurank/distilroberta-bias` |
| Emotion | DistilRoBERTa | `j-hartmann/emotion-english-distilroberta-base` |
| Explainability | SHAP/Pattern-based | Custom implementation |

## 🎨 Tech Stack

### Backend
- Flask (prototype)
- FastAPI + Uvicorn (production)
- HuggingFace Transformers
- PyTorch
- SHAP/LIME

### Frontend
- React 18
- Vite
- Recharts
- Axios

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/test_api.py -v
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 📊 Analysis Output

The analyzer provides:

1. **Credibility Score (0-100)** - How reliable the article appears
2. **Bias Direction** - Left, Center, or Right leaning
3. **Sensationalism Index** - Level of emotional manipulation
4. **Emotion Breakdown** - Fear, anger, joy, etc.
5. **Highlighted Explanations** - Which phrases triggered the flags
6. **Recommendations** - Actionable advice for readers

## 🎓 Course Requirements Covered

- ✅ **LLM Use** - Transformer models (RoBERTa, DistilBERT)
- ✅ **Flask Prototype** - Quick model experimentation
- ✅ **REST APIs** - Clean FastAPI endpoints
- ✅ **FastAPI Backend** - Production-ready API
- ✅ **React Frontend** - Modern dashboard with visualizations
- ✅ **Use Case Testing** - PyTest test suite
- ✅ **Final App** - Complete deployable application

## ⚠️ Disclaimer

This tool provides AI-based analysis for educational purposes. Always verify important information with multiple trusted sources. AI predictions may not be 100% accurate.

## 📝 License

MIT License - Feel free to use for your course project!
