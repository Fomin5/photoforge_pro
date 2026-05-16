import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
    PICKLE_FILE = "photoforge_data.pickle"
    
    # API Keys
    OPENAI_KEY = os.getenv("OPENAI_API_KEY", "")
    GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
    CLAUDE_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    REPLICATE_TOKEN = os.getenv("REPLICATE_API_TOKEN", "")
    STRIPE_SECRET = os.getenv("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///photoforge.db")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # Rate Limits
    RATE_LIMIT_IMAGE = 5
    RATE_LIMIT_TEXT = 30
    RATE_LIMIT_PERIOD = 60
    
    # Credits
    FREE_CREDITS = 100
    PRICES = {
        "gpt-3.5": 1, "gpt-4": 5, "claude": 4,
        "gemini": 1, "image": 10, "custom_image": 15,
    }
    
    # Subscriptions (Stars)
    SUBSCRIPTIONS = {
        "basic": {"name": "Basic", "stars": 100, "credits": 500, "days": 30},
        "pro": {"name": "Pro", "stars": 450, "credits": 3000, "days": 30},
        "business": {"name": "Business", "stars": 900, "credits": 15000, "days": 30},
    }
    
    # Micro payments
    MICRO_PLANS = {
        "micro_10": {"stars": 10, "credits": 20},
        "micro_50": {"stars": 50, "credits": 150},
        "micro_100": {"stars": 100, "credits": 350},
    }
    
    # Custom LoRA model
    CUSTOM_MODEL_ID = os.getenv("CUSTOM_MODEL_ID")
    CUSTOM_TRIGGER_WORD = os.getenv("CUSTOM_TRIGGER_WORD", "PHOTOFORGE_STYLE")
    
    # Markets
    MARKETS = {
        "WB": "Wildberries — clean white background, product centered",
        "OZON": "OZON — lifestyle context, slightly warm background",
        "AMAZON": "Amazon — pure white #FFFFFF background",
        "INSTAGRAM": "Instagram — aspirational lifestyle, soft bokeh",
        "TIKTOK": "TikTok — bold, eye-catching, vertical format",
    }
    
    # Models
    MODELS = {
        "gpt4": {"name": "🤖 GPT-4", "cost": 5},
        "gpt3.5": {"name": "⚡ GPT-3.5", "cost": 1},
        "claude": {"name": "🧠 Claude", "cost": 4},
        "gemini": {"name": "✨ Gemini", "cost": 1},
    }
    
    # Segments
    SEGMENTS = {
        "seller": {"name": "📦 Селлер (WB/Ozon)", "emoji": "📦", "price_multiplier": 1.0},
        "advertiser": {"name": "📢 Рекламщик", "emoji": "📢", "price_multiplier": 1.2},
        "blogger": {"name": "🎥 Блогер", "emoji": "🎥", "price_multiplier": 0.8},
        "regular": {"name": "👤 Обычный", "emoji": "👤", "price_multiplier": 0.6},
    }
