"""
Summary Service for Educational News Aggregator
Generates structured summaries from raw OCR text
"""

import re
from datetime import datetime


def generate_announcement_summary(raw_text, title=""):
    """
    Generate a structured announcement summary from raw OCR text
    
    Args:
        raw_text: Raw text extracted from OCR
        title: Announcement title for context
        
    Returns:
        Structured summary string
    """
    if not raw_text or raw_text.strip() == "":
        return "No content could be extracted from the announcement image."
    
    # Clean up the raw text
    cleaned_text = clean_ocr_text(raw_text)
    
    # Extract key information
    info = extract_key_info(cleaned_text)
    
    # Build structured summary
    summary = build_structured_summary(info, title)
    
    return summary


def clean_ocr_text(text):
    """Clean and normalize OCR extracted text"""
    if not text:
        return ""
    
    # Remove common OCR artifacts from icons/symbols
    # These are characters that often appear when scanning icons, logos, emojis
    garbage_chars = [
        '©', '®', '™', '℗', '℠',  # Legal symbols
        '●', '○', '◐', '◑', '◒', '◓', '◔', '◕', '◖', '◗',  # Circles
        '▪', '▫', '■', '□', '▢', '▣', '▤', '▥', '▦', '▧', '▨', '▩',  # Squares
        '▲', '△', '▴', '▵', '▶', '▷', '▸', '▹', '►', '▻',  # Triangles
        '▼', '▽', '▾', '▿', '◀', '◁', '◂', '◃', '◄', '◅',
        '◆', '◇', '◈', '◉', '◊', '○', '◌', '◍', '◎', '●',
        '★', '☆', '✦', '✧', '✩', '✪', '✫', '✬', '✭', '✮', '✯', '✰',  # Stars
        '♠', '♡', '♢', '♣', '♤', '♥', '♦', '♧',  # Card suits
        '♩', '♪', '♫', '♬', '♭', '♮', '♯',  # Music
        '☀', '☁', '☂', '☃', '☄', '★', '☆', '☇', '☈',  # Weather/misc
        '☎', '☏', '✆', '✇',  # Phone symbols
        '✉', '✎', '✏', '✐', '✑', '✒',  # Mail/writing
        '❤', '❥', '❦', '❧', '❨', '❩', '❪', '❫', '❬', '❭', '❮', '❯',
        '❰', '❱', '❲', '❳', '❴', '❵',
        '➔', '➘', '➙', '➚', '➛', '➜', '➝', '➞', '➟', '➠', '➡', '➢', '➣', '➤', '➥', '➦', '➧', '➨', '➩', '➪', '➫', '➬', '➭', '➮', '➯', '➰', '➱', '➲',
        '⚙', '⚡', '⚪', '⚫', '⚬', '⚭', '⚮', '⚯',  # Misc symbols
        '⛏', '⛐', '⛑', '⛒', '⛓', '⛔',
        '✓', '✔', '✕', '✖', '✗', '✘',  # Check marks
        '〇', '〈', '〉', '《', '》', '「', '」', '『', '』',  # Asian brackets
        '【', '】', '〒', '〓', '〔', '〕', '〖', '〗', '〘', '〙', '〚', '〛',
        'ⓘ', 'Ⓐ', 'Ⓑ', 'Ⓒ', 'Ⓓ', 'Ⓔ', 'Ⓕ', 'Ⓖ', 'Ⓗ', 'Ⓘ', 'Ⓙ', 'Ⓚ', 'Ⓛ', 'Ⓜ', 'Ⓝ', 'Ⓞ', 'Ⓟ', 'Ⓠ', 'Ⓡ', 'Ⓢ', 'Ⓣ', 'Ⓤ', 'Ⓥ', 'Ⓦ', 'Ⓧ', 'Ⓨ', 'Ⓩ',
        '①', '②', '③', '④', '⑤', '⑥', '⑦', '⑧', '⑨', '⑩',
        '⑪', '⑫', '⑬', '⑭', '⑮', '⑯', '⑰', '⑱', '⑲', '⑳',
        '⬤', '⬡', '⬢', '⬣', '⬬', '⬭', '⬮', '⬯',
        '🔗', '🔘', '🔙', '🔚', '🔛', '🔜', '🔝',
    ]
    
    for char in garbage_chars:
        text = text.replace(char, ' ')
    
    # Remove sequences that look like icon scan artifacts
    # Pattern: isolated single special chars or repeated special chars
    text = re.sub(r'[<>»«°•§¶†‡‰′″‴⁗]+', ' ', text)
    
    # Remove camera/device icon artifacts (common patterns)
    artifact_patterns = [
        r'\(\s*[oO0]\s*\)',  # (o) or (O) - often from camera icons
        r'\[\s*[oO0]\s*\]',  # [o] or [O]
        r'[oO]\s*[oO]',  # oo OO - from icons
        r'ie\)',  # Often from scanning icons
        r'\boO\b',  # Standalone oO
        r'\bOo\b',
        r'\b[Oo]{2,}\b',  # Multiple o's
        r'(?<!\w)[N]\s*\)',  # N) artifact
        r'^\s*[•\-\*]\s*[NO]\s*\)',  # bullet point followed by N) or O)
        r'\(\s*©\s*\)',  # Copyright in parens
        r'@\s*@',  # Double @
        r'\be\)\s',  # e) artifact
    ]
    
    for pattern in artifact_patterns:
        text = re.sub(pattern, ' ', text)
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove multiple punctuation
    text = re.sub(r'[.]{2,}', '.', text)
    text = re.sub(r'[,]{2,}', ',', text)
    text = re.sub(r'[-]{3,}', ' ', text)
    text = re.sub(r'[_]{3,}', ' ', text)
    
    # Remove lines that are mostly garbage (less than 30% alphanumeric)
    lines = text.split('\n')
    clean_lines = []
    for line in lines:
        if line.strip():
            alnum_count = sum(1 for c in line if c.isalnum())
            total_count = len(line.replace(' ', ''))
            if total_count > 0 and (alnum_count / total_count) > 0.3:
                clean_lines.append(line.strip())
    
    text = ' '.join(clean_lines)
    
    # Final cleanup
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    return text


def extract_key_info(text):
    """Extract key information from announcement text"""
    info = {
        'dates': [],
        'times': [],
        'locations': [],
        'contacts': [],
        'requirements': [],
        'platforms': [],
        'sentences': [],
        'has_deadline': False,
        'has_exam': False,
        'has_event': False,
        'has_holiday': False,
        'has_fee': False,
        'has_signup': False,
        'has_welcome': False,
        'has_meeting': False,
        'main_content': text
    }
    
    text_lower = text.lower()
    
    # Extract dates (various formats)
    date_patterns = [
        r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}',  # DD/MM/YYYY or DD-MM-YYYY
        r'\d{1,2}\s*(?:st|nd|rd|th)?\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d{2,4}',
        r'(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d{1,2}\s*,?\s*\d{2,4}',
        r'\d{1,2}\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*',
    ]
    for pattern in date_patterns:
        matches = re.findall(pattern, text_lower)
        info['dates'].extend(matches)
    info['dates'] = list(set(info['dates']))[:5]
    
    # Extract times
    time_patterns = [
        r'\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)?',
        r'\d{1,2}\s*(?:am|pm|AM|PM)',
    ]
    for pattern in time_patterns:
        matches = re.findall(pattern, text)
        info['times'].extend(matches)
    info['times'] = list(set(info['times']))[:3]
    
    # Check for keywords - expanded categories
    info['has_deadline'] = any(word in text_lower for word in ['deadline', 'last date', 'due date', 'submit by', 'before'])
    info['has_exam'] = any(word in text_lower for word in ['exam', 'test', 'assessment', 'evaluation', 'marks', 'grade'])
    info['has_event'] = any(word in text_lower for word in ['event', 'function', 'ceremony', 'celebration', 'fest', 'seminar', 'workshop'])
    info['has_holiday'] = any(word in text_lower for word in ['holiday', 'vacation', 'leave', 'closed', 'off day'])
    info['has_fee'] = any(word in text_lower for word in ['fee', 'payment', 'amount', 'rs', 'rupees', 'inr', '₹'])
    info['has_signup'] = any(word in text_lower for word in ['sign up', 'signup', 'register', 'create account', 'email address', 'sign in', 'login', 'account'])
    info['has_welcome'] = any(word in text_lower for word in ['welcome', 'back to school', 'new session', 'academic year', 'orientation'])
    info['has_meeting'] = any(word in text_lower for word in ['meeting', 'zoom', 'teams', 'google meet', 'conference', 'webinar'])
    
    # Extract requirements
    req_patterns = [
        r'(?:you will need|requirements?|required|must have|bring)[:\s]*([^.!?\n]+)',
        r'(?:please)[:\s]+([^.!?\n]+)',
    ]
    for pattern in req_patterns:
        matches = re.findall(pattern, text_lower)
        info['requirements'].extend([m.strip() for m in matches if len(m.strip()) > 5])
    info['requirements'] = info['requirements'][:5]
    
    # Extract platform/app mentions
    platform_keywords = ['classroom', 'google classroom', 'piktochart', 'canvas', 'moodle', 'teams', 'zoom', 
                        'google meet', 'blackboard', 'edmodo', 'schoology', 'microsoft teams']
    for platform in platform_keywords:
        if platform in text_lower:
            info['platforms'].append(platform.title())
    info['platforms'] = list(set(info['platforms']))[:4]
    
    # Extract location hints
    location_keywords = ['room', 'hall', 'auditorium', 'campus', 'building', 'floor', 'block', 'lab', 'library', 'ground']
    for keyword in location_keywords:
        pattern = rf'{keyword}\s*(?:no\.?|number)?\s*[\w\d-]+'
        matches = re.findall(pattern, text_lower)
        info['locations'].extend(matches)
    info['locations'] = list(set(info['locations']))[:3]
    
    # Extract contact info
    phone_pattern = r'(?:\+91)?[\s-]?\d{10}|\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'
    email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
    info['contacts'].extend(re.findall(phone_pattern, text))
    info['contacts'].extend(re.findall(email_pattern, text_lower))
    info['contacts'] = list(set(info['contacts']))[:3]
    
    # Split into meaningful sentences - filter out garbage
    sentences = re.split(r'[.!?\n]+', text)
    clean_sentences = []
    for s in sentences:
        s = s.strip()
        # Filter: must have at least 3 words and reasonable alphanumeric ratio
        words = s.split()
        if len(words) >= 3 and len(s) > 15:
            alnum = sum(1 for c in s if c.isalnum())
            if alnum / max(len(s), 1) > 0.5:  # At least 50% alphanumeric
                clean_sentences.append(s)
    
    info['sentences'] = clean_sentences[:10]
    
    return info


def build_structured_summary(info, title=""):
    """Build a well-structured announcement summary"""
    sections = []
    
    # Header
    sections.append("📢 ANNOUNCEMENT SUMMARY")
    sections.append("=" * 35)
    
    # Determine announcement type
    ann_type = determine_announcement_type(info)
    sections.append(f"\n🏷️ Category: {ann_type}")
    
    # Add dates if found
    if info['dates']:
        sections.append(f"\n📅 Date(s): {', '.join(info['dates'][:3]).title()}")
    
    # Add times if found
    if info['times']:
        sections.append(f"⏰ Time: {', '.join(info['times'][:2])}")
    
    # Add platforms if found
    if info['platforms']:
        sections.append(f"\n💻 Platform(s): {', '.join(info['platforms'])}")
    
    # Add deadline warning
    if info['has_deadline']:
        sections.append("\n⚠️ ATTENTION: This contains a deadline!")
    
    # Add location if found
    if info['locations']:
        sections.append(f"\n📍 Location: {', '.join(info['locations'][:2]).title()}")
    
    # Add contact info if found
    if info['contacts']:
        sections.append(f"\n📧 Contact: {', '.join(info['contacts'][:2])}")
    
    # Main content summary
    sections.append("\n" + "-" * 35)
    sections.append("📋 KEY INFORMATION:")
    sections.append("-" * 35)
    
    # Add requirements if found
    if info['requirements']:
        sections.append("\n📌 Requirements:")
        for req in info['requirements'][:3]:
            req = req.strip().capitalize()
            if req:
                sections.append(f"   • {req}")
    
    # Add key sentences (structured)
    if info['sentences']:
        if info['requirements']:
            sections.append("\n📝 Details:")
        for sentence in info['sentences'][:4]:
            sentence = sentence.strip()
            if sentence and len(sentence) > 10:
                # Capitalize first letter
                sentence = sentence[0].upper() + sentence[1:] if len(sentence) > 1 else sentence.upper()
                # Clean up any remaining artifacts
                sentence = re.sub(r'\s+', ' ', sentence)
                sections.append(f"   • {sentence}")
    else:
        # Fallback to main content (cleaned)
        main_content = info['main_content'][:250].strip()
        if main_content:
            sections.append(f"\n{main_content}")
    
    # Add action items based on type
    sections.append("\n" + "-" * 35)
    sections.append("✅ WHAT YOU NEED TO DO:")
    sections.append("-" * 35)
    
    if info['has_signup']:
        sections.append("   • Sign up/Register using your school email")
        sections.append("   • Keep your login credentials safe")
        if info['platforms']:
            sections.append(f"   • Access the platform: {', '.join(info['platforms'][:2])}")
    elif info['has_exam']:
        sections.append("   • Prepare for the examination")
        sections.append("   • Carry your ID card and hall ticket")
        sections.append("   • Arrive at least 15 minutes early")
    elif info['has_event']:
        sections.append("   • Mark your calendar")
        sections.append("   • Register if required")
    elif info['has_meeting']:
        sections.append("   • Note the meeting time")
        sections.append("   • Ensure you have access to the platform")
        sections.append("   • Test your audio/video before joining")
    elif info['has_holiday']:
        sections.append("   • Note the holiday dates")
        sections.append("   • Plan your schedule accordingly")
    elif info['has_fee']:
        sections.append("   • Complete payment before deadline")
        sections.append("   • Keep payment receipt safe")
    elif info['has_welcome']:
        sections.append("   • Review all instructions carefully")
        sections.append("   • Complete any required registrations")
        sections.append("   • Contact admin for any questions")
    elif info['has_deadline']:
        sections.append("   • Complete submission before deadline")
        sections.append("   • Contact administration for queries")
    else:
        sections.append("   • Read the full announcement")
        sections.append("   • Contact office for clarifications")
    
    sections.append("\n" + "=" * 35)
    sections.append("📞 For queries, contact the administration")
    
    return "\n".join(sections)


def determine_announcement_type(info):
    """Determine the type of announcement"""
    if info.get('has_welcome'):
        return "🎓 Welcome / New Session"
    elif info.get('has_signup'):
        return "🔐 Account / Registration"
    elif info.get('has_exam'):
        return "📝 Examination Notice"
    elif info.get('has_meeting'):
        return "💻 Meeting / Webinar"
    elif info.get('has_event'):
        return "🎉 Event Notification"
    elif info.get('has_holiday'):
        return "🏖️ Holiday Notice"
    elif info.get('has_fee'):
        return "💰 Fee / Payment Notice"
    elif info.get('has_deadline'):
        return "⏳ Deadline Reminder"
    else:
        return "📋 General Announcement"


def format_for_display(summary):
    """Format summary for HTML display (convert to HTML-friendly format)"""
    # Replace newlines with <br> for HTML
    html_summary = summary.replace("\n", "<br>")
    return html_summary
