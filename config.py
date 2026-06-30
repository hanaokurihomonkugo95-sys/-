import os

ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN", "あなたのThreadsアクセストークン")
USER_ID = os.environ.get("USER_ID", "あなたのThreadsユーザーID")
LINE_OPEN_CHAT_URL = os.environ.get("LINE_OPEN_CHAT_URL", "あなたのLINEオープンチャットURL")
BUZZ_THRESHOLD = int(os.environ.get("BUZZ_THRESHOLD", "10"))
LOG_FILE = os.environ.get("LOG_FILE", "posts_log.csv")
SPREADSHEET_ID = os.environ.get("SPREADSHEET_ID", "あなたのスプレッドシートID")
SERVICE_ACCOUNT_FILE = os.environ.get("SERVICE_ACCOUNT_FILE", "service_account.json")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "あなたのAnthropicAPIキー")
