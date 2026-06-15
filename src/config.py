import yaml
import os
from dataclasses import dataclass

@dataclass
class AppConfig:
    data_path: str
    app_name: str
    default_num_articles: int
    news_api_key: str
    news_api_url: str

def load_config(config_path="config.yaml") -> AppConfig:
    """
    Loads configuration from a YAML file and returns an AppConfig object.
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found at {config_path}")

    with open(config_path, "r") as f:
        config_data = yaml.safe_load(f)

    return AppConfig(
        data_path=config_data.get("data_path", "data/clean.csv"),
        app_name=config_data.get("app_name", "News Recommendation System"),
        default_num_articles=int(config_data.get("default_num_articles", 5)),
        news_api_key=config_data.get("news_api_key", ""),
        news_api_url=config_data.get("news_api_url", "https://newsapi.org/v2/everything")
    )
