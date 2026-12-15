import os
from pathlib import Path
from dotenv import load_dotenv

# Tải biến môi trường từ file .env ở thư mục gốc dự án
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Định nghĩa các thư mục dữ liệu chuẩn
DATA_DIR = BASE_DIR / "data"
IMAGES_DIR = DATA_DIR / "images"
CACHE_DIR = DATA_DIR / "cache"
LOGS_DIR = DATA_DIR / "logs"

# Tự động tạo các thư mục nếu chưa tồn tại trên máy thành viên
for directory in (IMAGES_DIR, CACHE_DIR, LOGS_DIR):
    directory.mkdir(parents=True, exist_ok=True)

# Cấu hình API & Tham số xử lý mặc định
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()
OCR_LANGUAGES = ["vi", "en"]
TOP_K_KEYWORDS = 5
MAX_SEARCH_RESULTS = 5
SEARCH_TIMEOUT_SECONDS = 10