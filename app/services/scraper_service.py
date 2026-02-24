"""
Web Scraper Service for Educational News Aggregator
Scrapes educational news from various sources
"""

import requests
from bs4 import BeautifulSoup
from ..database.db import insert_news
from .nlp_service import categorize_text


class ScraperService:
    """Web scraper for educational news"""
    
    def __init__(self):
        self.sources = [
            {
                'name': 'The Hindu Education',
                'url': 'https://www.thehindu.com/education/',
                'parser': self._parse_thehindu
            },
            {
                'name': 'NDTV Education',
                'url': 'https://www.ndtv.com/education',
                'parser': self._parse_ndtv
            },
            {
                'name': 'India Today Education',
                'url': 'https://www.indiatoday.in/education-today',
                'parser': self._parse_indiatoday
            }
        ]
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def scrape_all_sources(self):
        """Scrape news from all configured sources"""
        total_count = 0
        errors = []
        
        for source in self.sources:
            try:
                count = self._scrape_source(source)
                total_count += count
                print(f"Scraped {count} articles from {source['name']}")
            except Exception as e:
                errors.append(f"{source['name']}: {str(e)}")
                print(f"Error scraping {source['name']}: {e}")
        
        return {
            'total': total_count,
            'errors': errors
        }
    
    def scrape_source(self, source_name):
        """Scrape news from a specific source"""
        for source in self.sources:
            if source['name'].lower() == source_name.lower():
                return self._scrape_source(source)
        raise ScraperError(f"Source not found: {source_name}")
    
    def _scrape_source(self, source):
        """Internal method to scrape a single source"""
        try:
            response = requests.get(source['url'], headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            articles = source['parser'](soup, source['url'])
            
            count = 0
            for article in articles:
                if article.get('title') and article.get('url'):
                    category = categorize_text(article['title'])
                    insert_news(
                        title=article['title'],
                        content=article.get('content', 'Click below to read full article.'),
                        category=category,
                        source=source['name'],
                        url=article['url']
                    )
                    count += 1
            
            return count
            
        except requests.RequestException as e:
            raise ScraperError(f"Network error: {str(e)}")
        except Exception as e:
            raise ScraperError(f"Scraping error: {str(e)}")
    
    def _parse_thehindu(self, soup, base_url):
        """Parse The Hindu Education articles"""
        articles = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            title = link.get_text(strip=True)
            
            if title and 'education' in href.lower():
                # Ensure absolute URL
                if href.startswith('/'):
                    href = 'https://www.thehindu.com' + href
                elif not href.startswith('http'):
                    continue
                
                if len(title) > 20:  # Filter out navigation links
                    articles.append({
                        'title': title,
                        'url': href,
                        'content': 'Click below to read full article.'
                    })
        
        return articles[:20]  # Limit to 20 articles
    
    def _parse_ndtv(self, soup, base_url):
        """Parse NDTV Education articles"""
        articles = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            title = link.get_text(strip=True)
            
            if title and 'education' in href.lower():
                if href.startswith('/'):
                    href = 'https://www.ndtv.com' + href
                elif not href.startswith('http'):
                    continue
                
                if len(title) > 20:
                    articles.append({
                        'title': title,
                        'url': href,
                        'content': 'Click below to read full article.'
                    })
        
        return articles[:20]
    
    def _parse_indiatoday(self, soup, base_url):
        """Parse India Today Education articles"""
        articles = []
        
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            title = link.get_text(strip=True)
            
            if title and ('education' in href.lower() or 'exam' in href.lower()):
                if href.startswith('/'):
                    href = 'https://www.indiatoday.in' + href
                elif not href.startswith('http'):
                    continue
                
                if len(title) > 20:
                    articles.append({
                        'title': title,
                        'url': href,
                        'content': 'Click below to read full article.'
                    })
        
        return articles[:20]
    
    def get_available_sources(self):
        """Get list of available news sources"""
        return [source['name'] for source in self.sources]


class ScraperError(Exception):
    """Custom exception for scraper errors"""
    pass


# Create singleton instance
_scraper_service = None

def get_scraper_service():
    """Get or create scraper service singleton"""
    global _scraper_service
    if _scraper_service is None:
        _scraper_service = ScraperService()
    return _scraper_service


def scrape_education_news():
    """Convenience function to scrape all sources"""
    service = get_scraper_service()
    return service.scrape_all_sources()


def scrape_from_source(source_name):
    """Convenience function to scrape from specific source"""
    service = get_scraper_service()
    return service.scrape_source(source_name)


def get_sources():
    """Get available news sources"""
    service = get_scraper_service()
    return service.get_available_sources()
