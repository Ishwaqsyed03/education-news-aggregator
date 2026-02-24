"""
NLP Service for Educational News Aggregator
Uses TF-IDF + Logistic Regression for text classification
"""

import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import numpy as np

# Path to save/load the trained model
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
MODEL_PATH = os.path.join(MODEL_DIR, "classifier.joblib")

# Available categories
CATEGORIES = ["Exams", "Scholarships", "Results", "Jobs", "Admissions", "General"]

# Training data - manually curated educational news samples
TRAINING_DATA = [
    # Exams
    ("JEE Main 2024 exam date announced by NTA", "Exams"),
    ("NEET UG examination registration begins today", "Exams"),
    ("Board exam schedule released for class 10 and 12", "Exams"),
    ("UPSC civil services preliminary exam pattern changed", "Exams"),
    ("CAT exam registration deadline extended", "Exams"),
    ("GATE 2024 exam to be conducted in February", "Exams"),
    ("SSC CGL tier 2 examination dates out", "Exams"),
    ("CUET UG exam city slip available for download", "Exams"),
    ("Medical entrance test NEET scheduled for May", "Exams"),
    ("Engineering entrance exam JEE Advanced date fixed", "Exams"),
    ("State board examination timetable announced", "Exams"),
    ("IBPS PO preliminary exam admit card released", "Exams"),
    
    # Scholarships
    ("National scholarship portal opens for applications", "Scholarships"),
    ("Merit scholarship for engineering students announced", "Scholarships"),
    ("Government launches new scholarship scheme for girls", "Scholarships"),
    ("Fulbright scholarship applications now open", "Scholarships"),
    ("PM scholarship for defence personnel children", "Scholarships"),
    ("State government announces free education scholarship", "Scholarships"),
    ("Research fellowship grants available for PhD students", "Scholarships"),
    ("Financial aid program for underprivileged students", "Scholarships"),
    ("Sports scholarship scheme launched by ministry", "Scholarships"),
    ("International scholarship for postgraduate studies", "Scholarships"),
    ("Minority scholarship application deadline approaching", "Scholarships"),
    ("AICTE pragati scholarship for female students", "Scholarships"),
    
    # Results
    ("CBSE class 12 results declared on official website", "Results"),
    ("JEE Main result 2024 announced check scores", "Results"),
    ("University semester exam results published", "Results"),
    ("NEET UG result scorecard available for download", "Results"),
    ("Board result marksheet distribution begins", "Results"),
    ("Competitive exam rank list released today", "Results"),
    ("Final year degree results out check now", "Results"),
    ("Merit list published for admission process", "Results"),
    ("Entrance exam score card released by NTA", "Results"),
    ("State board class 10 results declared", "Results"),
    ("UPSC final result and cut off marks announced", "Results"),
    ("University convocation results and grades published", "Results"),
    
    # Jobs
    ("Teaching recruitment notification for government schools", "Jobs"),
    ("Bank PO vacancy announced 5000 posts available", "Jobs"),
    ("Railway recruitment board announces new jobs", "Jobs"),
    ("Government job openings in education sector", "Jobs"),
    ("Professor vacancy at central university apply now", "Jobs"),
    ("School teacher hiring drive in state schools", "Jobs"),
    ("Education officer recruitment notification released", "Jobs"),
    ("University faculty positions available apply online", "Jobs"),
    ("UPSC recruitment for assistant professor posts", "Jobs"),
    ("State PSC lecturer vacancy notification out", "Jobs"),
    ("Campus placement drive for engineering graduates", "Jobs"),
    ("Research assistant positions in IITs announced", "Jobs"),
    
    # Admissions
    ("IIT admission process begins for BTech programs", "Admissions"),
    ("MBA admission counselling schedule released", "Admissions"),
    ("College admission portal opens for new session", "Admissions"),
    ("Medical college MBBS admission cut off announced", "Admissions"),
    ("Engineering admission through JoSAA counselling", "Admissions"),
    ("University undergraduate admission form available", "Admissions"),
    ("School admission process for academic year starts", "Admissions"),
    ("PhD admission interview schedule published", "Admissions"),
    ("Lateral entry admission for diploma holders", "Admissions"),
    ("Distance education admission open for all courses", "Admissions"),
    ("Law college admission through CLAT counselling", "Admissions"),
    ("Foreign university admission guidance session", "Admissions"),
    
    # General
    ("New education policy implementation updates", "General"),
    ("Ministry announces changes in curriculum", "General"),
    ("Online learning platforms see increased usage", "General"),
    ("Education technology trends in schools", "General"),
    ("Student welfare measures announced by government", "General"),
    ("Academic calendar for new session released", "General"),
    ("Education summit discusses future of learning", "General"),
    ("Digital literacy program launched nationwide", "General"),
    ("School safety guidelines updated by ministry", "General"),
    ("Education budget allocation increased this year", "General"),
    ("New guidelines for online classes issued", "General"),
    ("International education conference held in Delhi", "General"),
]


class NLPService:
    """NLP classification service using ML"""
    
    def __init__(self):
        self.model = None
        self._ensure_model_dir()
        self._load_or_train_model()
    
    def _ensure_model_dir(self):
        """Create models directory if it doesn't exist"""
        if not os.path.exists(MODEL_DIR):
            os.makedirs(MODEL_DIR)
    
    def _load_or_train_model(self):
        """Load existing model or train new one"""
        if os.path.exists(MODEL_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                print("Loaded existing NLP model")
            except Exception as e:
                print(f"Error loading model: {e}")
                self._train_model()
        else:
            self._train_model()
    
    def _train_model(self):
        """Train the classification model"""
        print("Training new NLP classification model...")
        
        texts = [item[0] for item in TRAINING_DATA]
        labels = [item[1] for item in TRAINING_DATA]
        
        # Create pipeline with TF-IDF and Logistic Regression
        self.model = Pipeline([
            ('tfidf', TfidfVectorizer(
                lowercase=True,
                max_features=1000,
                ngram_range=(1, 2),
                stop_words='english'
            )),
            ('classifier', LogisticRegression(
                max_iter=1000,
                random_state=42,
                multi_class='multinomial'
            ))
        ])
        
        # Train the model
        self.model.fit(texts, labels)
        
        # Save the model
        joblib.dump(self.model, MODEL_PATH)
        print(f"Model trained and saved to {MODEL_PATH}")
    
    def categorize(self, text):
        """
        Categorize text using ML model
        Returns category and confidence score
        """
        if not text or not text.strip():
            return "General", 0.0
        
        try:
            # Get prediction and probability
            prediction = self.model.predict([text])[0]
            probabilities = self.model.predict_proba([text])[0]
            confidence = max(probabilities)
            
            # If confidence is too low, return General
            if confidence < 0.3:
                return "General", confidence
            
            return prediction, confidence
        except Exception as e:
            print(f"Classification error: {e}")
            return "General", 0.0
    
    def categorize_simple(self, text):
        """Simple categorization - returns just the category"""
        category, _ = self.categorize(text)
        return category
    
    def get_all_categories(self):
        """Get list of all available categories"""
        return CATEGORIES.copy()
    
    def retrain_model(self, additional_data=None):
        """
        Retrain the model with optional additional data
        additional_data: list of (text, category) tuples
        """
        global TRAINING_DATA
        
        if additional_data:
            # Validate categories
            valid_data = [
                (text, cat) for text, cat in additional_data 
                if cat in CATEGORIES
            ]
            TRAINING_DATA.extend(valid_data)
        
        self._train_model()
        return True


# Create singleton instance
_nlp_service = None

def get_nlp_service():
    """Get or create NLP service singleton"""
    global _nlp_service
    if _nlp_service is None:
        _nlp_service = NLPService()
    return _nlp_service


def categorize_text(text):
    """Convenience function to categorize text"""
    service = get_nlp_service()
    return service.categorize_simple(text)


def categorize_with_confidence(text):
    """Convenience function to categorize text with confidence score"""
    service = get_nlp_service()
    return service.categorize(text)


def get_categories():
    """Get all available categories"""
    return CATEGORIES.copy()
