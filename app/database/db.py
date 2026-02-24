"""
Database module for Educational News Aggregator
Handles SQLite operations for news, users, and preferences
"""

import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "database.db")


def get_db_path():
    """Ensure data directory exists and return database path"""
    data_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
    return DB_PATH


def create_connection():
    """Create database connection"""
    return sqlite3.connect(get_db_path())


def create_tables():
    """Create all required tables"""
    conn = create_connection()
    cursor = conn.cursor()

    # News table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            content TEXT NOT NULL,
            category TEXT,
            source TEXT,
            url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # User preferences table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_preferences (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, category)
        )
    """)

    # OCR extracted content table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ocr_content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            extracted_text TEXT NOT NULL,
            category TEXT,
            filename TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Speech-to-text content table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS speech_content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            transcribed_text TEXT NOT NULL,
            category TEXT,
            filename TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # College Announcements table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            image_path TEXT NOT NULL,
            extracted_text TEXT,
            summary TEXT,
            posted_by INTEGER,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (posted_by) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    
    # Create default admin user
    create_admin_user()


def create_admin_user():
    """Create default admin superuser if not exists"""
    conn = create_connection()
    cursor = conn.cursor()
    
    # Check if admin already exists
    cursor.execute("SELECT id FROM users WHERE username = ?", ("admin",))
    if cursor.fetchone() is None:
        # Create admin with password 'admin123'
        admin_password_hash = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute("""
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
        """, ("admin", admin_password_hash))
        conn.commit()
        print("Admin user created: username='admin', password='admin123'")
    
    conn.close()


# ==================== NEWS OPERATIONS ====================

def insert_news(title, content, category, source, url):
    """Insert news article (ignores duplicates)"""
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO news (title, content, category, source, url)
            VALUES (?, ?, ?, ?, ?)
        """, (title.strip(), content, category, source, url))
        conn.commit()
    except sqlite3.IntegrityError:
        pass  # Duplicate title
    conn.close()


def get_all_news():
    """Get all news articles (latest first)"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM news ORDER BY id DESC")
    data = cursor.fetchall()
    conn.close()
    return data


def get_news_by_categories(categories):
    """Get news filtered by categories"""
    if not categories:
        return get_all_news()
    
    conn = create_connection()
    cursor = conn.cursor()
    placeholders = ",".join("?" * len(categories))
    cursor.execute(f"""
        SELECT * FROM news 
        WHERE category IN ({placeholders})
        ORDER BY id DESC
    """, categories)
    data = cursor.fetchall()
    conn.close()
    return data


def clear_news():
    """Delete all news"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM news")
    conn.commit()
    conn.close()


# ==================== USER OPERATIONS ====================

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(username, password):
    """Create new user"""
    conn = create_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO users (username, password_hash)
            VALUES (?, ?)
        """, (username, hash_password(password)))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False  # Username already exists
    conn.close()
    return success


def verify_user(username, password):
    """Verify user credentials"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, username FROM users 
        WHERE username = ? AND password_hash = ?
    """, (username, hash_password(password)))
    user = cursor.fetchone()
    conn.close()
    return user


def get_user_by_username(username):
    """Get user by username"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user


# ==================== PREFERENCE OPERATIONS ====================

def set_user_preferences(user_id, categories):
    """Set user category preferences (replaces existing)"""
    conn = create_connection()
    cursor = conn.cursor()
    
    # Clear existing preferences
    cursor.execute("DELETE FROM user_preferences WHERE user_id = ?", (user_id,))
    
    # Insert new preferences
    for category in categories:
        cursor.execute("""
            INSERT INTO user_preferences (user_id, category)
            VALUES (?, ?)
        """, (user_id, category))
    
    conn.commit()
    conn.close()


def get_user_preferences(user_id):
    """Get user's preferred categories"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT category FROM user_preferences WHERE user_id = ?
    """, (user_id,))
    prefs = [row[0] for row in cursor.fetchall()]
    conn.close()
    return prefs


# ==================== OCR OPERATIONS ====================

def save_ocr_content(user_id, extracted_text, category, filename):
    """Save OCR extracted content"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ocr_content (user_id, extracted_text, category, filename)
        VALUES (?, ?, ?, ?)
    """, (user_id, extracted_text, category, filename))
    conn.commit()
    conn.close()


def get_ocr_history(user_id=None):
    """Get OCR extraction history"""
    conn = create_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute("""
            SELECT * FROM ocr_content WHERE user_id = ? ORDER BY id DESC
        """, (user_id,))
    else:
        cursor.execute("SELECT * FROM ocr_content ORDER BY id DESC")
    data = cursor.fetchall()
    conn.close()
    return data


# ==================== SPEECH OPERATIONS ====================

def save_speech_content(user_id, transcribed_text, category, filename):
    """Save speech-to-text content"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO speech_content (user_id, transcribed_text, category, filename)
        VALUES (?, ?, ?, ?)
    """, (user_id, transcribed_text, category, filename))
    conn.commit()
    conn.close()


def get_speech_history(user_id=None):
    """Get speech transcription history"""
    conn = create_connection()
    cursor = conn.cursor()
    if user_id:
        cursor.execute("""
            SELECT * FROM speech_content WHERE user_id = ? ORDER BY id DESC
        """, (user_id,))
    else:
        cursor.execute("SELECT * FROM speech_content ORDER BY id DESC")
    data = cursor.fetchall()
    conn.close()
    return data


# ==================== ANNOUNCEMENT OPERATIONS ====================

def create_announcement(title, image_path, extracted_text, summary, posted_by):
    """Create a new college announcement"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO announcements (title, image_path, extracted_text, summary, posted_by)
        VALUES (?, ?, ?, ?, ?)
    """, (title, image_path, extracted_text, summary, posted_by))
    conn.commit()
    announcement_id = cursor.lastrowid
    conn.close()
    return announcement_id


def get_all_announcements(active_only=True):
    """Get all announcements (latest first)"""
    conn = create_connection()
    cursor = conn.cursor()
    if active_only:
        cursor.execute("""
            SELECT a.*, u.username 
            FROM announcements a 
            LEFT JOIN users u ON a.posted_by = u.id
            WHERE a.is_active = 1
            ORDER BY a.id DESC
        """)
    else:
        cursor.execute("""
            SELECT a.*, u.username 
            FROM announcements a 
            LEFT JOIN users u ON a.posted_by = u.id
            ORDER BY a.id DESC
        """)
    data = cursor.fetchall()
    conn.close()
    return data


def get_announcement_by_id(announcement_id):
    """Get single announcement by ID"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, u.username 
        FROM announcements a 
        LEFT JOIN users u ON a.posted_by = u.id
        WHERE a.id = ?
    """, (announcement_id,))
    data = cursor.fetchone()
    conn.close()
    return data


def delete_announcement(announcement_id):
    """Delete an announcement (soft delete - set inactive)"""
    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE announcements SET is_active = 0 WHERE id = ?
    """, (announcement_id,))
    conn.commit()
    conn.close()


def is_admin(username):
    """Check if user is admin"""
    return username == "admin"


# Initialize tables on import
create_tables()
