"""
Educational News Aggregator - Entry Point
Run with: uvicorn main:app --reload
"""

# Import the app from the app package
from app.main import app

# This allows running with: uvicorn main:app --reload
# from the educational-news-aggregator directory
