import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

BASE_DIR = Path(__file__).parent.parent
DATA_FILE = Path(os.getenv("DATA_FILE", BASE_DIR / "data" / "math_bot_data.json"))
UPLOADS_DIR = Path(os.getenv("UPLOADS_DIR", BASE_DIR / "uploads"))

# Создаем папки для разных типов материалов
FILES_DIR = UPLOADS_DIR / "files"
HOMEWORK_DIR = UPLOADS_DIR / "homework"
NOTES_DIR = UPLOADS_DIR / "notes"
TASKS_DIR = UPLOADS_DIR / "tasks"
VIDEOS_DIR = UPLOADS_DIR / "videos"

# Добавьте эту строку
FLYMEET_SLOT_LINK = "https://t.me/flymeetbot/slots?startapp=1146739963-69abec82d3728"

DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

for dir_path in [UPLOADS_DIR, FILES_DIR, HOMEWORK_DIR, NOTES_DIR, TASKS_DIR, VIDEOS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)
