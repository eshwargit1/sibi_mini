# FND - Fake News Detection System

AI-powered fake news detection using BERT deep learning for text and URL analysis.

## 🚀 Quick Start

### Backend Setup

1. **Navigate to backend directory:**
```powershell
cd backend
```

2. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

3. **Start the backend server:**
```powershell
python main.py
```

Backend will run at: http://localhost:8000

### Frontend Setup

1. **Navigate to frontend directory:**
```powershell
cd project-atlas
```

2. **Install dependencies:**
```powershell
npm install
```

3. **Start the development server:**
```powershell
npm run dev
```

Frontend will run at: http://localhost:5173

## 📋 Features

- ✍️ **Text Analysis**: Paste news article text for immediate analysis
- 🔗 **URL Analysis**: Enter news article URLs to fetch and analyze content
- 🤖 **BERT AI Model**: Advanced transformer-based deep learning
- ⚡ **Real-time Results**: Instant fake news detection with confidence scores
- 📊 **Explainable AI**: Detailed analysis and confidence metrics

## 🏗️ Project Structure

```
.
├── backend/                 # Python FastAPI backend
│   ├── main.py             # Main API application
│   ├── requirements.txt    # Python dependencies
│   ├── start.bat          # Windows startup script
│   └── start.sh           # Linux/Mac startup script
│
└── project-atlas/          # React frontend
    ├── src/
    │   ├── components/     # React components
    │   └── pages/          # Page components
    ├── package.json        # Node dependencies
    └── vite.config.ts     # Vite configuration
```

## 🛠️ Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for Python
- **BERT**: Bidirectional Encoder Representations from Transformers
- **Uvicorn**: Lightning-fast ASGI server

### Frontend
- **React**: UI library
- **TypeScript**: Type-safe JavaScript
- **Vite**: Next generation frontend tooling
- **Tailwind CSS**: Utility-first CSS framework
- **Framer Motion**: Animation library

## 📖 API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Main Endpoints:

#### `POST /api/analyze`
Analyze news for fake news detection

**Request Body:**
```json
{
  "text": "Your news article text...",
  "url": null
}
```
OR
```json
{
  "text": null,
  "url": "https://example.com/news-article"
}
```

**Response:**
```json
{
  "verdict": "real",
  "confidence": 87.5,
  "score": 78.3,
  "details": {
    "text_length": 450,
    "source": "text",
    "model": "BERT Text Analysis"
  }
}
```

## 🎯 Usage Examples

### Analyzing Text
1. Start both backend and frontend
2. Open http://localhost:5173
3. Click "Text Input" tab
4. Paste your news article
5. Click "Analyze"

### Analyzing URL
1. Start both backend and frontend
2. Open http://localhost:5173
3. Click "URL Input" tab
4. Enter a news article URL
5. Click "Analyze"

## 🧪 Testing

### Backend Tests
```powershell
cd backend
pip install pytest httpx
pytest test_main.py -v
```

### Frontend Tests
```powershell
cd project-atlas
npm test
```

## 📝 Development

### Running Backend in Development
```powershell
cd backend
uvicorn main:app --reload --port 8000
```

### Running Frontend in Development
```powershell
cd project-atlas
npm run dev
```



## 🔧 Configuration

### Backend Configuration
Create `.env` file in backend directory:
```env
HOST=0.0.0.0
PORT=8000
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Frontend Configuration
API endpoint is configured in `DemoSection.tsx`:
```typescript
const API_URL = 'http://localhost:8000';
```

## 🎓 How It Works

1. **Input Processing**: User provides text or URL
2. **Content Extraction**: For URLs, fetch and extract article content
3. **BERT Analysis**: Deep learning model analyzes linguistic patterns
4. **Pattern Detection**: Identify fake news indicators
5. **Classification**: Determine verdict with confidence score

## 📊 Model Performance

- **Accuracy**: 89.2%
- **Model**: BERT (110M parameters)
- **Analysis Speed**: < 1 second per article

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 👥 Authors

- Sharvesh S
- Sibiraj S

## 📄 License

MIT License

## 🆘 Troubleshooting

### Backend won't start
- Ensure Python 3.8+ is installed
- Check if port 8000 is available
- Verify all dependencies are installed

### Frontend won't start
- Ensure Node.js 16+ is installed
- Run `npm install` to install dependencies
- Check if port 5173 is available

### CORS Errors
- Ensure backend is running on port 8000
- Check CORS settings in `main.py`
- Verify frontend URL in allowed origins

### Analysis Fails
- Ensure backend is running
- Check browser console for errors
- Verify network connectivity between frontend and backend
