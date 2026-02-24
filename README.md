# Educational News Aggregator

A comprehensive educational news aggregator with OCR, Speech-to-Text, and personalization features.

## Features

- **News Aggregation**: Scrapes educational news from multiple sources
- **ML-based Categorization**: Uses TF-IDF + Logistic Regression for text classification
- **OCR Support**: Extract text from images using Tesseract
- **Speech-to-Text**: Convert audio files to text
- **User Authentication**: Register, login, and personalize preferences
- **Category Filtering**: Filter news by category based on user preferences

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML + Bootstrap 5 + Jinja2
- **Database**: SQLite
- **Web Scraping**: BeautifulSoup
- **NLP**: Scikit-learn (TF-IDF + Logistic Regression)
- **OCR**: Tesseract (pytesseract)
- **Speech**: SpeechRecognition + PocketSphinx

## Project Structure

```
app/
├── main.py              # FastAPI application
├── database/
│   └── db.py            # Database operations
├── services/
│   ├── nlp_service.py   # ML text classification
│   ├── ocr_service.py   # OCR functionality
│   ├── speech_service.py# Speech-to-text
│   └── scraper_service.py# Web scraping
├── models/              # ML models (auto-generated)
├── templates/           # HTML templates
├── static/              # CSS files
└── data/                # SQLite database (auto-created)
```

## Installation

1. Create and activate virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Tesseract OCR (for OCR feature):
   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - Linux: `sudo apt install tesseract-ocr`
   - Mac: `brew install tesseract`

## Running the Application

```bash
cd educational-news-aggregator
uvicorn app.main:app --reload
```

Or use the entry point:
```bash
python -m uvicorn main_new:app --reload
```

Visit: http://127.0.0.1:8000

## Usage

1. **Home Page**: View all educational news
2. **Scrape News**: Click to fetch latest news
3. **Register/Login**: Create account for personalized experience
4. **Preferences**: Select preferred categories
5. **OCR**: Upload images to extract text
6. **Speech**: Upload audio files to transcribe

## API Endpoints

- `GET /` - Home page
- `GET /news` - View news (with optional category filter)
- `GET /scrape` - Scrape latest news
- `GET /ocr` - OCR page
- `POST /ocr/upload` - Upload image for OCR
- `GET /speech` - Speech-to-text page
- `POST /speech/upload` - Upload audio for transcription
- `GET /api/news` - JSON API for news
- `GET /api/categories` - Get available categories

## License

MIT License
