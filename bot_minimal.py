import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
print(f"Токен: {TOKEN}")

if TOKEN and TOKEN != 'your_bot_token_here':
    print("✅ Токен найден! Бот готов к запуску.")
else:
    print("❌ Токен не найден. Добавьте TELEGRAM_BOT_TOKEN в .env")