# Hệ thống Tìm kiếm Thông tin từ Hình ảnh Văn bản Tiếng Việt

> **Đồ án môn học:** Nhập môn Công nghệ thông tin (`CSC00004`) – Project 2  
> **Trường:** Đại học Khoa học Tự nhiên, ĐHQG-HCM (FIT - HCMUS)  
> **Môi trường:** Windows | Python 3.10+ | Streamlit (Localhost)

---

## 1. Giới thiệu & Nguyên tắc kỹ thuật

Dự án xây dựng một đường ống xử lý tự động (**Pipeline**) nhận đầu vào là hình ảnh chứa văn bản tiếng Việt và trả về danh sách các tài liệu liên quan trên Internet thông qua 4 bước nối tiếp:

```text
Ảnh đầu vào ──▶ Tiền xử lý ảnh ──▶ OCR Tiếng Việt ──▶ Rút trích từ khóa ──▶ Tìm kiếm Web (Tavily / DDGS / Cache)
```

### Quy tắc bắt buộc
* **Không dùng Generative AI:** Tuyệt đối không sử dụng các mô hình AI tạo sinh (ChatGPT, Gemini, Claude...) để đọc ảnh hoặc rút trích từ khóa. Toàn bộ hệ thống sử dụng thư viện xử lý ảnh, OCR và thuật toán rút trích từ khóa truyền thống.
* **Cơ chế tìm kiếm 3 tầng ổn định:** Ưu tiên gọi **Tavily API** $\rightarrow$ tự động chuyển sang **`ddgs`** nếu Tavily lỗi/hết quota $\rightarrow$ đọc từ **Cache JSON cục bộ** (`data/cache/`) để đảm bảo hoạt động mượt mà kể cả khi mất mạng lúc demo.

---

## 2. Cấu trúc thư mục dự án

```text
ocr_search_project/
├── .env                    # Chứa TAVILY_API_KEY thật (tự tạo trên máy, KHÔNG commit lên Git)
├── .env.example            # File mẫu cấu hình biến môi trường
├── .gitignore              # Danh sách file/thư mục Git tự động bỏ qua
├── PROJECT_SPEC.md         # Quy chuẩn tên hàm & định dạng dữ liệu giữa các module
├── README.md               # Tài liệu hướng dẫn này
├── requirements.txt        # Danh sách thư viện Python cần thiết
├── config.py               # Cấu hình đường dẫn & tham số dùng chung
│
├── preprocess.py           # Module 1: Tiền xử lý ảnh (Grayscale, CLAHE, Denoise)
├── ocr_engine.py           # Module 2: Nhận dạng ký tự tiếng Việt (EasyOCR / Tesseract)
├── keyword_engine.py       # Module 3: Làm sạch văn bản & Rút trích từ khóa (YAKE / RAKE)
├── search_engine.py        # Module 4: Tìm kiếm Tavily -> Fallback DDGS -> Cache JSON
├── pipeline.py             # Bộ điều phối: Nối 4 module và xuất log chi tiết
├── app.py                  # Giao diện người dùng cục bộ (Streamlit)
│
└── data/
    ├── images/             # Bộ 10 ảnh kiểm thử tiếng Việt (đa dạng góc chụp, nền, độ sáng, nhiễu)
    ├── cache/              # Lưu trữ các file .json kết quả tìm kiếm dự phòng
    └── logs/               # Lưu log đầu vào/đầu ra từng bước của từng ảnh (bị ignore trên Git)
```

---

## 3. Hướng dẫn cài đặt & Chạy trên Windows

### Bước 1: Clone repository về máy
```bash
git clone <URL_REPO_GITHUB_CUA_NHOM>
cd <TEN_THU_MUC_DU_AN>
```

### Bước 2: Tạo và kích hoạt môi trường ảo Python (`.venv`)
Mở terminal (**Command Prompt** hoặc **PowerShell**) tại thư mục dự án:
```powershell
python -m venv .venv
.venv\Scripts\activate
```
*(Khi kích hoạt thành công, dấu nhắc dòng lệnh sẽ hiển thị tiền tố `(.venv)` ở đầu).*

### Bước 3: Cài đặt thư viện
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Bước 4: Cấu hình API Key
1. Tạo bản sao của file `.env.example` và đổi tên thành **`.env`** ở thư mục gốc.
2. Mở file `.env` và điền API Key Tavily của nhóm:
   ```env
   TAVILY_API_KEY=tvly-xxxxxxxxxxxxxxxxxxxxxxxx
   ```

### Bước 5: Chạy kiểm thử từng module hoặc chạy giao diện
* **Chạy kiểm thử độc lập từng module:**
  ```bash
  python preprocess.py
  python ocr_engine.py
  python keyword_engine.py
  python search_engine.py
  ```
* **Chạy giao diện ứng dụng cục bộ (Streamlit):**
  ```bash
  streamlit run app.py
  ```
  Trình duyệt sẽ tự mở tại địa chỉ `http://localhost:8501`.

---

## 4. Quy trình làm việc nhóm & Vibe Code (7 Thành viên)

Để các module ghép nối trơn tru vào `pipeline.py`, toàn bộ thành viên tuân thủ quy trình sau:

1. **Tạo nhánh riêng cho từng phần việc (không code trực tiếp trên `main`):**
   ```bash
   git switch main
   git pull origin main
   git switch -c feat/ten-module-cua-ban
   ```
2. **Đính kèm quy chuẩn khi dùng AI hỗ trợ code:** Luôn gửi kèm `PROJECT_SPEC.md` và `config.py` cho AI để đảm bảo giữ đúng tên hàm, kiểu tham số đầu vào và các khóa (`keys`) trong `dict` trả về.
3. **Kiểm tra trước khi đẩy code (`git push`):**
   * Chạy thử `python <ten_file>.py` không báo lỗi.
   * Chạy `git status` để đảm bảo không đẩy nhầm file `.env`, thư mục `.venv/` hoặc file tạm.
   * Tạo **Pull Request (PR)** trên GitHub để merge vào `main`.

---

## 5. Phân công phụ trách chính

| Thành viên | Mảng phụ trách chính | File / Thư mục chính |
| :--- | :--- | :--- |
| **Thành viên 1** | Tiền xử lý ảnh đầu vào | `preprocess.py` |
| **Thành viên 2** | Nhận dạng ký tự tiếng Việt (OCR) | `ocr_engine.py` |
| **Thành viên 3** | Làm sạch text & Rút trích từ khóa | `keyword_engine.py` |
| **Thành viên 4** | Tìm kiếm Tavily, Fallback DDGS & Cache JSON | `config.py`, `search_engine.py`, `data/cache/` |
| **Thành viên 5** | Kiến trúc, ghép Pipeline & Giao diện Streamlit | `pipeline.py`, `app.py`, `requirements.txt` |
| **Thành viên 6 & 7** | Thu thập, phân loại 10 ảnh test & Kiểm thử hệ thống | `data/images/`, `data/logs/` |