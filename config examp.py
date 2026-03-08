import os
BOT_TOKEN = os.getenv("BOT_TOKEN", "your_BOT_TOKEN")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "your_WEATHER_API_KEY")
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN", "your_PAYMENT_TOKEN")  
DB_URL = "sqlite+aiosqlite:///bot_database.sqlite3"
