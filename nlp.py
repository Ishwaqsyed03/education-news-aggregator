from sklearn.feature_extraction.text import TfidfVectorizer

# Predefined categories with keywords
categories = {
    "Exams": ["exam", "test", "board", "entrance", "jee", "neet"],
    "Scholarships": ["scholarship", "funding", "grant"],
    "Results": ["result", "rank", "score", "marks"],
    "Jobs": ["job", "recruitment", "vacancy", "hiring"],
}

def categorize_news(title):
    title_lower = title.lower()

    for category, keywords in categories.items():
        for word in keywords:
            if word in title_lower:
                return category

    return "General"
