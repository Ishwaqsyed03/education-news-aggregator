"""
Educational News Aggregator - Main Application
FastAPI backend with authentication, OCR, Speech-to-Text, and NLP features
"""

import os
from fastapi import FastAPI, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

# Import database and services
from app.database.db import (
    create_tables, get_all_news, get_news_by_categories,
    create_user, verify_user, get_user_by_username,
    set_user_preferences, get_user_preferences,
    save_ocr_content, get_ocr_history,
    save_speech_content, get_speech_history,
    create_announcement, get_all_announcements, get_announcement_by_id,
    delete_announcement, is_admin
)
from app.services.scraper_service import scrape_education_news
from app.services.nlp_service import get_categories, categorize_text
from app.services.ocr_service import extract_and_categorize_image, check_tesseract, OCRError
from app.services.speech_service import transcribe_and_categorize, SpeechError
from app.services.summary_service import generate_announcement_summary

# Initialize FastAPI app
app = FastAPI(
    title="Educational News Aggregator",
    description="A comprehensive educational news aggregator with OCR, Speech-to-Text, and personalization features",
    version="2.0.0"
)

# Add session middleware for user authentication
app.add_middleware(SessionMiddleware, secret_key="your-super-secret-key-change-in-production")

# Initialize database tables
create_tables()

# Setup static files and templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Setup uploads folder for announcement images
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
if not os.path.exists(UPLOADS_DIR):
    os.makedirs(UPLOADS_DIR)
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")

templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Available categories for preferences
CATEGORIES = get_categories()


# ==================== HELPER FUNCTIONS ====================

def get_current_user(request: Request):
    """Get current logged-in user from session"""
    return request.session.get("user")


def get_current_user_id(request: Request):
    """Get current user ID from session"""
    return request.session.get("user_id")


def is_authenticated(request: Request):
    """Check if user is logged in"""
    return "user" in request.session


def is_admin_user(request: Request):
    """Check if current user is admin"""
    user = get_current_user(request)
    return user and is_admin(user)


# ==================== HOME & NEWS ROUTES ====================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - shows news based on user preferences if logged in"""
    user = get_current_user(request)
    user_id = get_current_user_id(request)
    
    if user and user_id:
        # Get user's preferred categories
        preferences = get_user_preferences(user_id)
        if preferences:
            news_data = get_news_by_categories(preferences)
        else:
            news_data = get_all_news()
    else:
        news_data = get_all_news()
    
    # Get latest announcements (limit to 3 for homepage)
    announcements = get_all_announcements(active_only=True)[:3]
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "news": news_data,
        "user": user,
        "categories": CATEGORIES,
        "announcements": announcements
    })


@app.get("/news", response_class=HTMLResponse)
async def view_news(request: Request, category: str = None):
    """View news with optional category filter"""
    user = get_current_user(request)
    
    if category:
        news_data = get_news_by_categories([category])
    else:
        news_data = get_all_news()
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "news": news_data,
        "user": user,
        "categories": CATEGORIES,
        "selected_category": category
    })


@app.get("/scrape")
async def scrape_news(request: Request):
    """Scrape latest educational news"""
    result = scrape_education_news()
    return RedirectResponse("/?message=News scraped successfully!", status_code=303)


# ==================== AUTHENTICATION ROUTES ====================

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Registration page"""
    if is_authenticated(request):
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse("register.html", {"request": request})


@app.post("/register")
async def register_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    """Handle user registration"""
    if password != confirm_password:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Passwords do not match"
        })
    
    if len(password) < 4:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Password must be at least 4 characters"
        })
    
    success = create_user(username, password)
    if success:
        return RedirectResponse("/login?message=Registration successful! Please login.", status_code=303)
    else:
        return templates.TemplateResponse("register.html", {
            "request": request,
            "error": "Username already exists"
        })


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, message: str = None):
    """Login page"""
    if is_authenticated(request):
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse("login.html", {
        "request": request,
        "message": message
    })


@app.post("/login")
async def login_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    """Handle user login"""
    user = verify_user(username, password)
    
    if user:
        request.session["user"] = user[1]  # username
        request.session["user_id"] = user[0]  # user id
        return RedirectResponse("/", status_code=303)
    else:
        return templates.TemplateResponse("login.html", {
            "request": request,
            "error": "Invalid username or password"
        })


@app.get("/logout")
async def logout(request: Request):
    """Handle user logout"""
    request.session.clear()
    return RedirectResponse("/login", status_code=303)


# ==================== USER PREFERENCES ROUTES ====================

@app.get("/preferences", response_class=HTMLResponse)
async def preferences_page(request: Request):
    """User preferences page"""
    if not is_authenticated(request):
        return RedirectResponse("/login", status_code=303)
    
    user = get_current_user(request)
    user_id = get_current_user_id(request)
    current_prefs = get_user_preferences(user_id)
    
    return templates.TemplateResponse("preferences.html", {
        "request": request,
        "user": user,
        "categories": CATEGORIES,
        "current_preferences": current_prefs
    })


@app.post("/preferences")
async def save_preferences(request: Request):
    """Save user preferences"""
    if not is_authenticated(request):
        return RedirectResponse("/login", status_code=303)
    
    user_id = get_current_user_id(request)
    form_data = await request.form()
    
    # Get selected categories from form
    selected_categories = form_data.getlist("categories")
    
    set_user_preferences(user_id, selected_categories)
    
    return RedirectResponse("/preferences?message=Preferences saved!", status_code=303)


# ==================== OCR ROUTES ====================

@app.get("/ocr", response_class=HTMLResponse)
async def ocr_page(request: Request):
    """OCR upload page"""
    user = get_current_user(request)
    user_id = get_current_user_id(request)
    
    # Get OCR history
    history = get_ocr_history(user_id) if user_id else []
    
    # Check if Tesseract is available
    tesseract_available = check_tesseract()
    
    return templates.TemplateResponse("ocr.html", {
        "request": request,
        "user": user,
        "history": history,
        "tesseract_available": tesseract_available
    })


@app.post("/ocr/upload")
async def upload_ocr_image(request: Request, image: UploadFile = File(...)):
    """Process uploaded image with OCR"""
    user = get_current_user(request)
    user_id = get_current_user_id(request)
    
    # Validate file type
    allowed_types = ['image/png', 'image/jpeg', 'image/jpg', 'image/bmp', 'image/tiff']
    if image.content_type not in allowed_types:
        return templates.TemplateResponse("ocr.html", {
            "request": request,
            "user": user,
            "error": "Invalid file type. Please upload PNG, JPG, BMP, or TIFF images."
        })
    
    try:
        # Read image bytes
        image_bytes = await image.read()
        
        # Extract and categorize text
        result = extract_and_categorize_image(image_bytes=image_bytes)
        
        # Save to database if user is logged in
        if user_id:
            save_ocr_content(user_id, result['text'], result['category'], image.filename)
        
        # Get updated history
        history = get_ocr_history(user_id) if user_id else []
        
        return templates.TemplateResponse("ocr.html", {
            "request": request,
            "user": user,
            "extracted_text": result['text'],
            "category": result['category'],
            "filename": image.filename,
            "history": history,
            "tesseract_available": True
        })
        
    except OCRError as e:
        return templates.TemplateResponse("ocr.html", {
            "request": request,
            "user": user,
            "error": str(e),
            "tesseract_available": check_tesseract()
        })


# ==================== SPEECH-TO-TEXT ROUTES ====================

@app.get("/speech", response_class=HTMLResponse)
async def speech_page(request: Request):
    """Speech-to-text upload page"""
    user = get_current_user(request)
    user_id = get_current_user_id(request)
    
    # Get speech history
    history = get_speech_history(user_id) if user_id else []
    
    return templates.TemplateResponse("speech.html", {
        "request": request,
        "user": user,
        "history": history
    })


@app.post("/speech/upload")
async def upload_audio(request: Request, audio: UploadFile = File(...)):
    """Process uploaded audio file"""
    user = get_current_user(request)
    user_id = get_current_user_id(request)
    
    # Validate file type
    allowed_types = ['audio/wav', 'audio/x-wav', 'audio/flac', 'audio/aiff']
    if audio.content_type not in allowed_types and not audio.filename.endswith(('.wav', '.flac', '.aiff')):
        return templates.TemplateResponse("speech.html", {
            "request": request,
            "user": user,
            "error": "Invalid file type. Please upload WAV, FLAC, or AIFF audio files."
        })
    
    try:
        # Read audio bytes
        audio_bytes = await audio.read()
        
        # Get file extension for format hint
        ext = os.path.splitext(audio.filename)[1].lower() or '.wav'
        
        # Transcribe and categorize
        result = transcribe_and_categorize(audio_bytes=audio_bytes, format_hint=ext)
        
        # Save to database if user is logged in
        if user_id:
            save_speech_content(user_id, result['text'], result['category'], audio.filename)
        
        # Get updated history
        history = get_speech_history(user_id) if user_id else []
        
        return templates.TemplateResponse("speech.html", {
            "request": request,
            "user": user,
            "transcribed_text": result['text'],
            "category": result['category'],
            "filename": audio.filename,
            "history": history
        })
        
    except SpeechError as e:
        return templates.TemplateResponse("speech.html", {
            "request": request,
            "user": user,
            "error": str(e)
        })


# ==================== API ROUTES ====================

@app.get("/api/news")
async def api_get_news(category: str = None):
    """API endpoint to get news as JSON"""
    if category:
        news = get_news_by_categories([category])
    else:
        news = get_all_news()
    
    return {
        "status": "success",
        "count": len(news),
        "data": [
            {
                "id": item[0],
                "title": item[1],
                "content": item[2],
                "category": item[3],
                "source": item[4],
                "url": item[5]
            }
            for item in news
        ]
    }


@app.get("/api/categories")
async def api_get_categories():
    """API endpoint to get available categories"""
    return {
        "status": "success",
        "categories": CATEGORIES
    }


@app.post("/api/categorize")
async def api_categorize_text(text: str = Form(...)):
    """API endpoint to categorize text"""
    category = categorize_text(text)
    return {
        "status": "success",
        "text": text,
        "category": category
    }


# ==================== COLLEGE ANNOUNCEMENTS ROUTES ====================

@app.get("/announcements", response_class=HTMLResponse)
async def view_announcements(request: Request, error: str = None):
    """View all college announcements (for students)"""
    user = get_current_user(request)
    announcements = get_all_announcements(active_only=True)
    
    return templates.TemplateResponse("announcements.html", {
        "request": request,
        "user": user,
        "announcements": announcements,
        "is_admin": is_admin_user(request),
        "error": error
    })


@app.get("/announcements/{announcement_id}", response_class=HTMLResponse)
async def view_single_announcement(request: Request, announcement_id: int):
    """View single announcement details"""
    user = get_current_user(request)
    announcement = get_announcement_by_id(announcement_id)
    
    if not announcement:
        return RedirectResponse("/announcements?error=Announcement not found", status_code=303)
    
    return templates.TemplateResponse("announcement_detail.html", {
        "request": request,
        "user": user,
        "announcement": announcement,
        "is_admin": is_admin_user(request)
    })


@app.get("/admin/announcements", response_class=HTMLResponse)
async def admin_announcements(request: Request, success: str = None, error: str = None):
    """Admin page to manage announcements"""
    if not is_admin_user(request):
        return RedirectResponse("/login?error=Admin access required", status_code=303)
    
    user = get_current_user(request)
    announcements = get_all_announcements(active_only=False)
    tesseract_available = check_tesseract()
    
    return templates.TemplateResponse("admin_announcements.html", {
        "request": request,
        "user": user,
        "announcements": announcements,
        "is_admin": True,
        "tesseract_available": tesseract_available,
        "success": success,
        "error": error
    })


@app.post("/admin/announcements/create")
async def create_new_announcement(
    request: Request,
    title: str = Form(...),
    banner: UploadFile = File(...)
):
    """Admin creates new announcement with banner image"""
    if not is_admin_user(request):
        return RedirectResponse("/login?error=Admin access required", status_code=303)
    
    user_id = get_current_user_id(request)
    
    # Validate file type
    allowed_types = ['image/png', 'image/jpeg', 'image/jpg', 'image/bmp', 'image/tiff']
    if banner.content_type not in allowed_types:
        return RedirectResponse("/admin/announcements?error=Invalid image format", status_code=303)
    
    try:
        # Save image to uploads folder
        import uuid
        file_ext = os.path.splitext(banner.filename)[1]
        unique_filename = f"announcement_{uuid.uuid4().hex}{file_ext}"
        image_path = os.path.join(UPLOADS_DIR, unique_filename)
        
        # Read and save image
        image_bytes = await banner.read()
        with open(image_path, "wb") as f:
            f.write(image_bytes)
        
        # Extract text using OCR
        try:
            result = extract_and_categorize_image(image_bytes=image_bytes)
            extracted_text = result['text']
            
            # Generate structured summary using AI-based text analysis
            summary = generate_announcement_summary(extracted_text, title)
        except OCRError:
            extracted_text = "Text extraction failed. Please view the banner image."
            summary = "📢 ANNOUNCEMENT\n\nUnable to extract text from this banner. Please view the image for details."
        
        # Save to database
        create_announcement(
            title=title,
            image_path=f"/uploads/{unique_filename}",
            extracted_text=extracted_text,
            summary=summary,
            posted_by=user_id
        )
        
        return RedirectResponse("/admin/announcements?success=Announcement posted successfully", status_code=303)
        
    except Exception as e:
        return RedirectResponse(f"/admin/announcements?error=Failed to create announcement: {str(e)}", status_code=303)


@app.post("/admin/announcements/delete/{announcement_id}")
async def delete_announcement_route(request: Request, announcement_id: int):
    """Admin deletes an announcement"""
    if not is_admin_user(request):
        return RedirectResponse("/login?error=Admin access required", status_code=303)
    
    delete_announcement(announcement_id)
    return RedirectResponse("/admin/announcements?success=Announcement deleted", status_code=303)


# ==================== ERROR HANDLERS ====================

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors"""
    return templates.TemplateResponse("error.html", {
        "request": request,
        "error_code": 404,
        "error_message": "Page not found"
    }, status_code=404)


@app.exception_handler(500)
async def server_error_handler(request: Request, exc):
    """Handle 500 errors"""
    return templates.TemplateResponse("error.html", {
        "request": request,
        "error_code": 500,
        "error_message": "Internal server error"
    }, status_code=500)


# Run with: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=True)
