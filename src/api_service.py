import requests
from .logger import log

class NewsApiService:
    """
    Handles interaction with the external News API.
    """
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url

    def fetch_articles(self, keywords, limit=20):
        """
        Fetches recent articles from NewsAPI.org based on keywords.
        """
        if not self.api_key or self.api_key == "YOUR_NEWS_API_KEY_HERE":
            log.error("News API key is missing or not configured.")
            raise ValueError("News API key is not configured. Please update config.yaml")

        log.info(f"Fetching live articles from API with query: '{keywords}' (limit: {limit})")

        params = {
            'q': keywords,
            'apiKey': self.api_key,
            'pageSize': limit,
            'sortBy': 'relevancy',
            'language': 'en'
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            articles = data.get('articles', [])
            log.info(f"Successfully retrieved {len(articles)} articles from API.")

            return [
                {
                    "title": art.get('title', ''),
                    "summary": art.get('description', ''),
                    "link": art.get('url', '')
                }
                for art in articles
            ]
        except requests.exceptions.RequestException as e:
            log.error(f"Network error occurred while fetching news: {e}")
            raise Exception(f"Failed to fetch live news: {str(e)}")
