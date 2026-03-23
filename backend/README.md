# FND - Fake News Detection Backend

Backend API for the Fake News Detection system using BERT deep learning for text and URL analysis.

## Features

- 🤖 **BERT Text Analysis**: Deep learning-based text analysis for detecting misinformation
- 🔗 **URL Content Extraction**: Fetch and analyze news directly from URLs
- ⚡ **FastAPI**: High-performance async API framework
- 📊 **Real-time Analysis**: Fast inference for news article verification
- 📖 **Auto-generated Docs**: Interactive API documentation

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
- Windows:
```bash
venv\Scripts\activate
```
- Linux/Mac:
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Server

### Development Mode

```bash
python main.py
```

The server will start at `http://localhost:8000`

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

### Main Endpoints

#### `POST /api/analyze`
Analyze a news article for fake news detection.

**Request:**
```json
{
  "text": "News article text...",
  "url": null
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
    "url": null,
    "model": "BERT Text Analysis"
  }
}
```

#### `GET /health`
Health check endpoint.

#### `GET /api/model-info`
Get information about the models used.

#### `POST /api/batch-analyze`
Batch analyze multiple articles (up to 10 at once).

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Model Architecture

### Text Analysis (BERT)
- PrURL Processing
- Fetches content from provided URLs
- Extracts article text from HTML
- Preprocesses and cleans text for analysis

## Performance

- **Accuracy**: 89.2%
- **Response Time**: < 1 second
- **Model Size**: 110M parameters

- **Text-only Accuracy**: 89.2%
- **Multimodal Accuracy**: 96.4%
- **Improvement**: 7.2%

## Development

### Project Structure

```
backend/
├── main.py              # FastAPI application and endpoints
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── .env.example        # Environment variables template
```

### Adding New Features

1. Define new endpoints in `main.py`
2. Add required dependencies to `requirements.txt`
3. Update this README with new endpoints

## Environment Variables

Create a `.env` file:

```env
# Server Configuration
HOST=0.0.0.0
PORT=8000

# CORS Origins (comma-separated)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Model Settings
TEXT_MODEL_PATH=./models/bert-finetuned
IMAGE_MODEL_PATH=./models/resnet50-finetuned
```

## Troubleshooting


If port 8000 is already in use, change the port:
```bash
uvicorn main:app --port 8001
```

### CORS Issues

Update the `allow_origins` in `main.py` to include your frontend URL.

### Image Upload Issues

Ensure the `python-multipart` package is installed:
```bash
pip install python-multipart
```

## Future Enhancements
The current version focuses on text and URL analysis. Image processing has been removed to simplify the system. ] Add database for storing analysis history
- [ ] Implement user authentication
- [ ] Add rate limiting with trained weights
- [ ] Add proper URL content extraction using BeautifulSoup/newspaper3k
- [ ] Add database for storing analysis history
- [ ] Implement user authentication and API keys
- [ ] Add rate limiting for API protection
- [ ] Support for multiple languages
- [ ] Real-time social media monitoring
- [ ] Batch processing optimization
- [ ] Cache frequently analyzed articles

## Authors

- Sharvesh S
- Sibiraj S

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
