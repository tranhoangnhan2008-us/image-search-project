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
image-search-project/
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
```powershell
git clone https://github.com/tranhoangnhan2008-us/image-search-project.git
cd image-search-project
```

### Bước 2: Tạo và kích hoạt môi trường ảo Python (`.venv`)
Mở terminal (**PowerShell** hoặc **Command Prompt** trong VS Code) tại thư mục dự án:
```powershell
python -m venv .venv
.venv\Scripts\activate
```
*(Khi kích hoạt thành công, dấu nhắc dòng lệnh sẽ hiển thị tiền tố `(.venv)` ở đầu).*

### Bước 3: Cài đặt thư viện
```powershell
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
  ```powershell
  python preprocess.py
  python ocr_engine.py
  python keyword_engine.py
  python search_engine.py
  ```
* **Chạy giao diện ứng dụng cục bộ (Streamlit):**
  ```powershell
  streamlit run app.py
  ```
  Trình duyệt sẽ tự mở tại địa chỉ `http://localhost:8501`.

---

## 4. Cẩm nang Vibe Code & Thao tác GitHub cho Nhóm 7 Thành Viên

Để cả nhóm dùng AI sinh code song song mà khi ghép vào `pipeline.py` và `app.py` **không bị lệch tên hàm, sai kiểu dữ liệu hay xung đột file**, mỗi thành viên làm đúng 5 bước sau:

### Bước 4.1: Đồng bộ code mới nhất & Tạo nhánh làm việc riêng trên Git
**Tuyệt đối không code trực tiếp trên nhánh `main`.** Mỗi người làm việc trên một nhánh riêng theo đúng module được giao:

1. Mở terminal trong VS Code và kéo code mới nhất từ `main` về:
   ```powershell
   git switch main
   git pull origin main
   ```
2. Tạo nhánh mới cho phần việc của bạn (chọn đúng tên nhánh của mình):
   * Thành viên 1 (`preprocess.py`): `git switch -c feat/preprocess`
   * Thành viên 2 (`ocr_engine.py`): `git switch -c feat/ocr-engine`
   * Thành viên 3 (`keyword_engine.py`): `git switch -c feat/keyword-engine`
   * Thành viên 4 (`search_engine.py`): `git switch -c feat/search-engine`
   * Thành viên 5 (`pipeline.py`, `app.py`): `git switch -c feat/pipeline-ui`
   * Thành viên 6 & 7 (`data/images/`): `git switch -c data/test-images`

---

### Bước 4.2: Chuẩn bị bộ file đính kèm gửi cho AI trước khi Vibe Code
Trước khi yêu cầu AI (ChatGPT, Gemini, Claude...) viết code, bạn **bắt buộc phải đính kèm/dán nội dung** các file sau vào khung chat để AI hiểu đúng bối cảnh và chuẩn giao tiếp của nhóm:

| Đối tượng thành viên | Các file BẮT BUỘC gửi kèm cho AI | Mục đích |
| :--- | :--- | :--- |
| **Thành viên 1, 2, 3, 4** (Viết module độc lập) | 1. `PROJECT_SPEC.md`<br>2. `config.py`<br>3. `requirements.txt` | Khóa cứng tên hàm, tham số đầu vào, các `key` trong `dict` trả về và thư viện được phép dùng. |
| **Thành viên 5** (Ghép `pipeline.py` & `app.py`) | 1. `PROJECT_SPEC.md`<br>2. `config.py`<br>3. Toàn bộ code 4 file `preprocess.py`, `ocr_engine.py`, `keyword_engine.py`, `search_engine.py` | Đảm bảo `pipeline.py` và `app.py` gọi đúng tên hàm và đọc đúng cấu trúc dữ liệu từ 4 module đã hoàn thiện. |
| **Khi sửa lỗi (Fix bug)** | 1. `PROJECT_SPEC.md`<br>2. File code hiện tại của bạn<br>3. Toàn bộ thông báo lỗi (Traceback) trên Terminal | Giúp AI sửa lỗi mà không tự ý đổi tên hàm hoặc cấu trúc `dict` đã thống nhất. |

---

### Bước 4.3: Mẫu Prompt chuẩn gửi cho AI (Copy & Sửa tên file của bạn)

Hãy sao chép nguyên văn mẫu dưới đây, thay phần trong ngoặc `[...]` theo nhiệm vụ của bạn rồi gửi kèm các file ở Bước 4.2:

```text
Tôi đang làm đồ án môn Nhập môn CNTT (Python trên Windows, dữ liệu tiếng Việt).
Tôi đã đính kèm 3 file quy chuẩn của dự án là: PROJECT_SPEC.md, config.py và requirements.txt.

Nhiệm vụ của tôi là viết hoàn chỉnh file: [ĐIỀN TÊN FILE CỦA BẠN, VD: ocr_engine.py] (thuộc Module [ĐIỀN SỐ MODULE, VD: 2]).

Yêu cầu bắt buộc:
1. Đọc kỹ phần đặc tả của module này trong PROJECT_SPEC.md và tuân thủ TUYỆT ĐỐI:
   - Đúng tên file, đúng tên hàm chính và danh sách tham số đầu vào.
   - Đúng cấu trúc dictionary (đủ tất cả các key và đúng kiểu dữ liệu) ở đầu ra.
   - Import đường dẫn và tham số từ config.py, không hardcode đường dẫn riêng.
2. Tuyệt đối KHÔNG gọi bất kỳ API Generative AI nào (ChatGPT, Gemini, Claude...) trong code; chỉ sử dụng các thư viện truyền thống đã liệt kê trong requirements.txt.
3. Xử lý lỗi đầy đủ bằng try...except: nếu có lỗi thì trả về "success": False và ghi rõ thông báo vào key "error", không để chương trình bị sập đột ngột.
4. Viết thêm khối kiểm thử độc lập `if __name__ == "__main__":` ở cuối file để tôi chạy trực tiếp lệnh `python [TÊN FILE]` trên Windows và in ra kết quả kiểm tra.
```

---

### Bước 4.4: Tự kiểm thử (Self-check) trên máy cá nhân trước khi đẩy lên GitHub
Sau khi dán code AI tạo vào file của bạn trong VS Code, hãy kiểm tra đủ 4 tiêu chí sau:
1. **Chạy độc lập không báo lỗi:** Bật `.venv` và chạy `python <ten_file_cua_ban>.py`.
2. **Kiểm tra đúng các `key` đầu ra:** Đối chiếu kết quả in ra màn hình với bảng cấu trúc `dict` trong `PROJECT_SPEC.md` (không thiếu key, không sai chính tả tên key).
3. **Không đụng vào file của người khác:** Chỉ sửa đúng file được phân công.
4. **Kiểm tra `git status`:** Đảm bảo không có file `.env` hay thư mục `.venv/` nằm trong danh sách chuẩn bị commit.

---

### Bước 4.5: Đẩy code lên GitHub & Tạo Pull Request (PR)

1. **Lưu và đẩy nhánh của bạn lên GitHub:**
   ```powershell
   git add <ten_file_cua_ban>.py
   git status
   git commit -m "feat: implement <ten_module> following PROJECT_SPEC"
   git push -u origin <ten-nhanh-cua-ban>
   ```
   *(Ví dụ: `git push -u origin feat/ocr-engine`)*

2. **Tạo Pull Request (PR) trên trang web GitHub:**
   * Truy cập repo trên GitHub, bạn sẽ thấy thanh thông báo màu vàng hiện nút **"Compare & pull request"** $\rightarrow$ bấm vào đó.
   * Kiểm tra kỹ phần so sánh nhánh ở trên cùng: **`base: main` $\leftarrow$ `compare: <ten-nhanh-cua-ban>`**.
   * Nhập tiêu đề rõ ràng (ví dụ: `Feat: Hoàn thiện module ocr_engine.py`) và mô tả ngắn kết quả đã chạy test.
   * Bấm **"Create pull request"**.

3. **Review & Merge vào `main`:**
   * Thành viên 5 (Tech Lead) hoặc nhóm trưởng kiểm tra code trên Pull Request (xem có vi phạm dùng GenAI hoặc sai chữ ký hàm so với `PROJECT_SPEC.md` không).
   * Nếu đạt yêu cầu $\rightarrow$ bấm **"Merge pull request"** $\rightarrow$ **"Confirm merge"** để gộp code vào nhánh `main`.
   * Sau khi merge xong, các thành viên khác chạy `git switch main` và `git pull origin main` để cập nhật code mới về máy.

---

## 5. Phân công phụ trách chính

| Thành viên | Mảng phụ trách chính | File / Thư mục chính | Nhánh Git đề xuất |
| :--- | :--- | :--- | :--- |
| **Thành viên 1** | Tiền xử lý ảnh đầu vào | `preprocess.py` | `feat/preprocess` |
| **Thành viên 2** | Nhận dạng ký tự tiếng Việt (OCR) | `ocr_engine.py` | `feat/ocr-engine` |
| **Thành viên 3** | Làm sạch text & Rút trích từ khóa | `keyword_engine.py` | `feat/keyword-engine` |
| **Thành viên 4** | Tìm kiếm Tavily, Fallback DDGS & Cache JSON | `config.py`, `search_engine.py`, `data/cache/` | `feat/search-engine` |
| **Thành viên 5** | Kiến trúc, ghép Pipeline & Giao diện Streamlit | `pipeline.py`, `app.py`, `requirements.txt` | `feat/pipeline-ui` |
| **Thành viên 6 & 7** | Thu thập, phân loại 10 ảnh test & Kiểm thử hệ thống | `data/images/`, `data/logs/` | `data/test-images` |