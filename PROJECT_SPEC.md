# PROJECT SPECIFICATION & INTERFACE CONTRACT (QUY CHUẨN GHÉP NỐI MODULE)

> **Hướng dẫn sử dụng cho thành viên nhóm:** Khi dùng AI để sinh code (vibe code) cho bất kỳ file nào, hãy **gửi kèm toàn bộ file `PROJECT_SPEC.md` và `config.py` này** vào khung chat và yêu cầu AI: *"Tuân thủ tuyệt đối chữ ký hàm (function signature) và cấu trúc dữ liệu đầu vào/đầu ra được quy định trong `PROJECT_SPEC.md`."*

---

## 1. Bối cảnh & Ràng buộc cứng (Bắt buộc tuân thủ)
* **Môn học:** Nhập môn Công nghệ thông tin (CSC00004) – Project 2.
* **Hệ điều hành:** Windows (Python 3.10+).
* **Ngôn ngữ dữ liệu:** Tiếng Việt (UTF-8).
* **Quy tắc đạo đức/kỹ thuật:** **TUYỆT ĐỐI KHÔNG** gọi bất kỳ API Generative AI nào (OpenAI, Gemini, Claude, Grok...) trong mã nguồn của các module OCR và rút trích từ khóa. Chỉ dùng thư viện truyền thống.
* **Xử lý đường dẫn:** Luôn dùng `pathlib.Path` từ `config.py`, không dùng đường dẫn cứng kiểu `C:\Users\...`.

---

## 2. Cấu trúc thư mục chuẩn

```text
ocr_search_project/
├── .env                    # Chứa TAVILY_API_KEY (không commit lên Git)
├── .env.example            # Mẫu file .env
├── requirements.txt        # Danh sách thư viện thống nhất
├── PROJECT_SPEC.md         # File quy chuẩn này
├── config.py               # Cấu hình dùng chung (đã chuẩn hóa)
├── preprocess.py           # Thành viên 1 phụ trách
├── ocr_engine.py           # Thành viên 2 phụ trách
├── keyword_engine.py       # Thành viên 3 phụ trách
├── search_engine.py        # Thành viên 4 phụ trách
├── pipeline.py             # Thành viên 5 phụ trách
├── app.py                  # Thành viên 5 phụ trách
└── data/
    ├── images/             # 10 ảnh test (img01.jpg ... img10.jpg)
    ├── cache/              # Cache JSON kết quả tìm kiếm
    └── logs/               # Log JSON chi tiết từng ảnh
```

---

## 3. Hợp đồng giao tiếp giữa các Module (Interface Contracts)

Mọi module phải giữ nguyên **tên file**, **tên hàm chính**, **kiểu dữ liệu tham số** và **các khóa (keys) trong `dict` trả về**.

### Module 1: `preprocess.py` (Tiền xử lý ảnh)
* **Hàm bắt buộc:**
  ```python
  def preprocess_image(image_path: str, enable_denoise: bool = True) -> dict:
  ```
* **Đầu vào:**
  * `image_path` (`str`): Đường dẫn tới file ảnh gốc.
  * `enable_denoise` (`bool`): Bật/tắt khử nhiễu nhẹ.
* **Đầu ra (`dict` bắt buộc có đủ các key sau):**
  ```python
  {
      "success": True,                 # bool: True nếu đọc và xử lý ảnh thành công
      "processed_image": np.ndarray,   # numpy.ndarray (ảnh xám/đã tăng tương phản để đưa vào OCR)
      "processed_path": "data/logs/tmp_preprocessed.png", # str: Đường dẫn ảnh tạm đã lưu để hiển thị lên UI
      "steps_applied": ["grayscale", "clahe_contrast", "denoise"], # list[str]: Các bước đã áp dụng
      "error": None                    # str | None: Thông báo lỗi nếu success=False
  }
  ```

---

### Module 2: `ocr_engine.py` (Nhận dạng ký tự tiếng Việt)
* **Hàm bắt buộc:**
  ```python
  def extract_text_from_image(image_input, use_preprocessed: bool = True) -> dict:
  ```
* **Đầu vào:**
  * `image_input`: Có thể là `str` (đường dẫn file ảnh) hoặc `numpy.ndarray` (ảnh từ `preprocess.py`).
  * `use_preprocessed` (`bool`): Cờ đánh dấu có đang dùng ảnh đã tiền xử lý hay không (để ghi log).
* **Đầu ra (`dict` bắt buộc có đủ các key sau):**
  ```python
  {
      "success": True,                 # bool
      "raw_text": "Định lý Pythagoras trong tam giác vuông...", # str: Toàn bộ văn bản tiếng Việt đọc được
      "confidence": 0.89,              # float: Độ tự tin trung bình (0.0 -> 1.0)
      "engine_name": "EasyOCR (vi)",   # str: Tên công cụ OCR truyền thống sử dụng
      "error": None                    # str | None
  }
  ```

---

### Module 3: `keyword_engine.py` (Rút trích từ khóa tiếng Việt)
* **Hàm bắt buộc:**
  ```python
  def extract_keywords(raw_text: str, top_k: int = 5) -> dict:
  ```
* **Đầu vào:**
  * `raw_text` (`str`): Chuỗi văn bản đầu ra từ `ocr_engine.py`.
  * `top_k` (`int`): Số lượng từ khóa/cụm từ khóa tối đa cần rút trích (mặc định lấy từ `config.TOP_K_KEYWORDS`).
* **Đầu ra (`dict` bắt buộc có đủ các key sau):**
  ```python
  {
      "success": True,                 # bool
      "clean_text": "Định lý Pythagoras trong tam giác vuông", # str: Văn bản sau khi lọc ký tự rác OCR
      "keywords": ["Định lý Pythagoras", "tam giác vuông"],    # list[str]: Danh sách từ khóa chính
      "query": "Định lý Pythagoras tam giác vuông",            # str: Chuỗi truy vấn ghép sẵn để đưa vào Search
      "extractor_name": "YAKE (vi)",   # str: Tên thuật toán rút trích truyền thống
      "error": None                    # str | None
  }
  ```

---

### Module 4: `search_engine.py` (Tìm kiếm Tavily -> DDGS -> Cache JSON)
* **Hàm bắt buộc:**
  ```python
  def search_documents(query: str, max_results: int = 5, use_cache_only: bool = False, cache_key_hint: str = "") -> dict:
  ```
* **Đầu vào:**
  * `query` (`str`): Chuỗi truy vấn nhận từ `keyword_engine.py`.
  * `max_results` (`int`): Số lượng kết quả tối đa (mặc định từ `config.MAX_SEARCH_RESULTS`).
  * `use_cache_only` (`bool`): Nếu `True`, ưu tiên đọc trực tiếp từ `data/cache/*.json` (dùng khi quay video demo).
  * `cache_key_hint` (`str`): Tên gợi ý (ví dụ tên file ảnh `img01`) giúp tạo tên file cache dễ nhận diện.
* **Logic bắt buộc bên trong:**
  1. Nếu `use_cache_only=True` và có file cache tương ứng -> đọc file JSON và trả về `source="cache"`.
  2. Nếu không, gọi **Tavily API** (`TAVILY_API_KEY` từ `config.py`). Thành công -> lưu/cập nhật file JSON vào `data/cache/` và trả về `source="tavily"`.
  3. Nếu Tavily lỗi (mất mạng, sai key, hết quota, timeout) -> fallback sang **`ddgs`**. Thành công -> lưu vào `data/cache/` và trả về `source="ddgs"`.
  4. Nếu cả Tavily và `ddgs` đều lỗi -> tìm file cache khớp nhất trong `data/cache/`. Nếu có -> trả về `source="cache"`; nếu không -> trả về `success=False`.
* **Đầu ra (`dict` bắt buộc có đủ các key sau):**
  ```python
  {
      "success": True,                 # bool
      "source": "tavily",              # str: Bắt buộc là một trong 3 giá trị: "tavily" | "ddgs" | "cache"
      "query_used": "Định lý Pythagoras tam giác vuông", # str
      "results": [                     # list[dict]: Mỗi phần tử có đúng 3 key bên dưới
          {
              "title": "Định lý Pythagoras – Wikipedia tiếng Việt",
              "url": "https://vi.wikipedia.org/wiki/...",
              "snippet": "Trong hình học, định lý Pythagoras là một liên hệ căn bản..."
          }
      ],
      "error": None                    # str | None
  }
  ```

---

### Module 5: `pipeline.py` (Bộ điều phối & Xuất log)
* **Hàm bắt buộc:**
  ```python
  def run_pipeline(image_path: str, enable_preprocess: bool = True, use_cache_only: bool = False) -> dict:
  ```
* **Nhiệm vụ:** Gọi tuần tự `preprocess_image` -> `extract_text_from_image` -> `extract_keywords` -> `search_documents`, đo thời gian chạy từng bước (`timings`), lưu toàn bộ kết quả ra `data/logs/<ten_anh>_log.json` và trả về một `dict` tổng hợp cho `app.py` hiển thị.

---

## 4. Quy tắc kiểm thử độc lập ở cuối mỗi file
Mỗi module (`preprocess.py`, `ocr_engine.py`, `keyword_engine.py`, `search_engine.py`) **bắt buộc** có khối `if __name__ == "__main__":` ở cuối file để thành viên tự chạy `python <ten_file>.py` trên Windows và kiểm tra định dạng `dict` đầu ra trước khi gửi cho người ghép `pipeline.py`.