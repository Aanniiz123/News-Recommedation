from flask import Flask, render_template, request, jsonify
import os
from src.config import load_config
from src.recommender import NewsRecommender
from src.api_service import NewsApiService
from src.logger import log

app = Flask(__name__)

# Professional Configuration Management
config = load_config()

# Initialize Core Services
log.info("Initializing application services...")
recommender = NewsRecommender(config.data_path)
news_service = NewsApiService(config.news_api_key, config.news_api_url)
log.info("Application services started successfully.")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    """
    Endpoint to get news recommendations from either the local dataset or live web.
    """
    data = request.get_json()
    text = data.get('text', '')
    num_articles = int(data.get('num_articles', config.default_num_articles))
    mode = data.get('mode', 'dataset')

    log.info(f"Received recommendation request. Mode: {mode}, Count: {num_articles}")

    if not text:
        log.warning("Recommendation request received without input text.")
        return jsonify({"error": "Please provide news text"}), 400

    try:
        if mode == 'live':
            # 1. Extract a concise query from user input
            keywords = recommender.extract_keywords(text)
            if not keywords:
                log.warning("Could not extract keywords from input text for live search.")
                return jsonify({"error": "Could not extract meaningful keywords for live search"}), 400

            # 2. Fetch a broad set of articles and rank them locally
            live_articles = news_service.fetch_articles(keywords, limit=50)
            recommendations = recommender.rank_external_articles(text, live_articles, num_articles)
        else:
            # Local dataset recommendation
            recommendations = recommender.get_recommendations(text, num_articles)

        log.info(f"Successfully generated {len(recommendations)} recommendations for mode: {mode}")
        return jsonify({"recommendations": recommendations})

    except ValueError as e:
        log.error(f"Configuration error: {str(e)}")
        return jsonify({"error": str(e)}), 401
    except Exception as e:
        log.exception(f"Unexpected error during recommendation: {str(e)}")
        return jsonify({"error": "An internal error occurred. Please try again later."}), 500

if __name__ == '__main__':
    log.info(f"Starting Flask app on port {os.environ.get('PORT', 5000)}")
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
