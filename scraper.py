import requests
from bs4 import BeautifulSoup
import database
from nlp import categorize_news


def scrape_education_news():
    url = "https://www.thehindu.com/education/"

    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")

        articles = soup.find_all("a")

        for article in articles:
            title = article.get_text(strip=True)
            link = article.get("href")

            if title and link and "education" in link:
                category = categorize_news(title)

                database.insert_news(
                    title=title,
                    content="Click below to read full article.",
                    category=category,
                    source="The Hindu",
                    url=link
                )

        print("Scraping completed!")

    except Exception as e:
        print("Error:", e)