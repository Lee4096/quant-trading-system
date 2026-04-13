# config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEFAULT_MODEL = "deepseek/deepseek-chat"
CACHE_DIR = "./data_cache"
os.makedirs(CACHE_DIR, exist_ok=True)
