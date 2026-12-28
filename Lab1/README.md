# TIME SERIES LAB - PHÂN TÍCH DỮ LIỆU CHUỖI THỜI GIAN VÀ DỰ BÁO
## BÀI THỰC HÀNH SỐ 1 (CHƯƠNG 2): KHÁM PHÁ ĐẶC TÍNH DỮ LIỆU & LÀM SẠCH CHẤT LƯỢNG TIME SERIES

## 1. CẤU TRÚC THƯ MỤC DỰ ÁN (PROJECT DIRECTORY TREE)

Cấu trúc thư mục được thiết kế và module hóa chuẩn mực theo quy chuẩn kỹ thuật (`AGENTS.md` & `docs/lab1_description.md`):

```text
Lab1/
├── AGENTS.md                            # Quy chuẩn & role viết code cho AI/team (<= 200 dòng/file, docstring I/O)
├── data/
│   ├── raw/
│   │   └── AirPassengers.csv            # Dữ liệu gốc AirPassengers (1949–1960, 144 tháng)
│   └── processed/
│       └── airpassengers_clean.csv      # Chuỗi sạch sau xử lý missing (BT4)
├── docs/
│   ├── lab1_description.md              # Tài liệu thiết kế tổng quan Lab 1
│   ├── data_loader.md                   # Đặc tả kỹ thuật module data_loader (BT1 bước 1)
│   ├── data_quality.md                  # Đặc tả kỹ thuật module data_quality (BT4)
│   ├── visualization.md                 # Đặc tả kỹ thuật module visualization (BT5)
│   ├── decomposition.md                 # Đặc tả kỹ thuật module decomposition (BT3)
│   └── autocorrelation.md               # Đặc tả kỹ thuật module autocorrelation (BT1, BT2)
├── notebooks/
│   ├── bt1_acf_pacf.ipynb               # BT1: Tải dữ liệu sơ bộ, tính & phân tích ACF/PACF (40 lags)
│   ├── bt2_white_noise.ipynb            # BT2: Sinh 1000 điểm White Noise, so sánh ACF & 5 dòng nhận xét
│   ├── bt3_decomposition.ipynb          # BT3: Classical / STL decomposition (period=12)
│   ├── bt4_data_quality.ipynb           # BT4: Giả lập NaN, ffill/interpolation, phát hiện outliers
│   └── bt5_visualization.ipynb          # BT5: Line, rolling (window=12), seasonal plot & heatmap
├── src/
│   ├── __init__.py
│   ├── config.py                        # Đường dẫn, hằng số (lags=40, window=12, period=12, seed=42)
│   ├── data_loader.py                   # Tải dữ liệu, kiểm tra sơ bộ (head, info, plot)
│   ├── data_quality.py                  # Missing values & Outliers (BT4)
│   ├── visualization.py                 # Line, rolling, seasonal plot, heatmap (BT5)
│   ├── decomposition.py                 # Classical / STL decomposition (BT3)
│   ├── autocorrelation.py               # ACF/PACF & White Noise comparison (BT1, BT2)
│   └── _acf_helpers.py                  # Helper nội bộ cho ACF/PACF & White Noise
├── output/
│   ├── figures/                         # Toàn bộ 11 biểu đồ đầu ra (dpi=150)
│   │   ├── 01_raw_overview.png
│   │   ├── 02_missing_vs_ffill.png
│   │   ├── 02b_missing_vs_interpolation.png
│   │   ├── 03_outliers_detection.png
│   │   ├── 04_line_rolling.png
│   │   ├── 05_seasonal_plot.png
│   │   ├── 06_seasonality_heatmap.png
│   │   ├── 07_decomposition.png
│   │   ├── 08_acf_pacf_airpassengers.png
│   │   ├── 09_acf_white_noise.png
│   │   └── 10_acf_comparison.png
│   └── report.md                        # Báo cáo tổng hợp 7 mục (BT6)
├── tests/
│   ├── conftest.py                      # Cấu hình Matplotlib backend headless ('Agg') cho pytest
│   ├── test_data_loader.py              # Unit test nạp CSV, DatetimeIndex 'MS', 144 dòng
│   ├── test_data_quality.py             # Unit test giả lập NaN, ffill/interpolation, outliers
│   ├── test_visualization.py            # Unit test xuất 3 biểu đồ BT5 (04..06) & không mutate df
│   ├── test_decomposition.py            # Unit test Classical Multiplicative (4 thành phần, period=12)
│   ├── test_autocorrelation.py          # Unit test ACF/PACF 40 lags & White Noise 1000 điểm (seed=42)
│   └── test_pipeline.py                 # Smoke test end-to-end (main.py -> CSV sạch & 11 PNG)
├── main.py                              # Entry point chạy toàn bộ pipeline CRISP-DM
├── pytest.ini                           # Cấu hình pythonpath = . và testpaths = tests
└── requirements.txt                     # Danh sách thư viện Python cần thiết
```

---

## 2. YÊU CẦU MÔI TRƯỜNG & HƯỚNG DẪN CÀI ĐẶT

### 2.1. Yêu cầu hệ thống
- **Python:** Phiên bản `>= 3.9` (khuyến nghị Python `3.11`).
- Hệ điều hành: Windows, macOS, hoặc Linux.

### 2.2. Các bước cài đặt
Khởi chạy terminal tại thư mục gốc `Lab1/`:

```bash
# Di chuyển vào thư mục Lab1
cd Lab-Times-Series-/Lab1

# (Tùy chọn) Khởi tạo và kích hoạt môi trường ảo
py -3.11 -m venv .venv
# Trên Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Trên Windows CMD:
.venv\Scripts\activate.bat
# Trên Linux / macOS:
source .venv/bin/activate

# Cài đặt toàn bộ thư viện cần thiết (bao gồm pytest)
pip install -r requirements.txt
```

---

## 3. HƯỚNG DẪN CHẠY PIPELINE (`main.py`) & KIỂM THỬ (`tests/`)

Tất cả các lệnh bên dưới chạy từ thư mục **`Lab1/`** sau khi đã kích hoạt môi trường ảo (`.venv`).

### 3.1. Chạy toàn bộ pipeline (`main.py`)
Thực thi tuần tự toàn bộ quy trình CRISP-DM (`data_loader` → `data_quality` → `visualization` → `decomposition` → `autocorrelation`), in tóm tắt chỉ số chẩn đoán ra console và sinh đủ `data/processed/airpassengers_clean.csv` cùng 11 biểu đồ PNG tại `output/figures/`:

```bash
python main.py
```

### 3.2. Chạy bộ kiểm thử tự động (`tests/`)
Dự án đã cấu hình sẵn `pytest.ini` (`pythonpath = .`) và `tests/conftest.py` (backend headless `Agg` cho Matplotlib).

- **Chạy toàn bộ 6 tệp kiểm thử (23 unit test & smoke test):**
  ```bash
  pytest -v
  ```
  *(Hoặc dùng tường minh Python trong `.venv`: `python -m pytest -v`)*

- **Chạy riêng từng module kiểm thử:**
  ```bash
  pytest tests/test_data_loader.py -v        # BT1 (bước 1): nạp & chuẩn hóa dữ liệu
  pytest tests/test_data_quality.py -v       # BT4: missing values & outliers
  pytest tests/test_visualization.py -v      # BT5: line, rolling, seasonal & heatmap
  pytest tests/test_decomposition.py -v      # BT3: Classical Multiplicative & STL
  pytest tests/test_autocorrelation.py -v    # BT1 & BT2: ACF/PACF & White Noise
  pytest tests/test_pipeline.py -v           # End-to-end smoke test (main.py -> CSV + 11 PNG)
  ```

### 3.3. Kiểm tra tính tái lập end-to-end (Reproducibility Check)
Chạy liền mạch pipeline và toàn bộ bộ test để xác nhận mọi đầu ra đều tái lập sạch:

- **Windows PowerShell:**
  ```powershell
  python main.py; if ($?) { pytest -v }
  ```
- **CMD / Bash:**
  ```bash
  python main.py && pytest -v
  ```

---

## 4. BẢNG PHÂN CÔNG CÔNG VIỆC (GIAI ĐOẠN 1 & GIAI ĐOẠN 2)

### 4.1. Giai đoạn 1: Notebooks & Kiểm duyệt

| STT | Thành viên phụ trách | Đầu mục / File phụ trách | Nhiệm vụ chính & Đầu ra (Output) | Đóng góp |
| :---: | --- | --- | --- | :---: |
| 1 | **Lê Minh Tân (Leader)** | Setup nền tảng & Quy ước nhóm | Chốt `docs/lab1_description.md`, `requirements.txt`, `.gitignore`, nạp `AirPassengers.csv`, thống nhất cấu trúc & quy ước nhóm. | 100% |
| 2 | **Bùi Thị Minh Trang** | `notebooks/bt4_data_quality.ipynb` (BT4) | Giả lập `NaN` (`seed=42`), kiểm tra `isna().sum()`, so sánh `ffill` & `linear interpolation`, phát hiện outliers (`Rolling`, `Z-score`, `IQR`), xuất `airpassengers_clean.csv` & biểu đồ `02`, `02b`, `03`. | 100% |
| 3 | **Lê Thị Kim Chi** | `notebooks/bt5_visualization.ipynb` (BT5) | Vẽ 4 nhóm biểu đồ (`line`, `rolling window=12`, `seasonal plot`, `heatmap`), xuất `04`, `05`, `06` (`dpi=150`) & nhận xét xu hướng/mùa vụ. | 100% |
| 4 | **Vũ Đức Vinh** | `notebooks/bt3_decomposition.ipynb` (BT3) | Phân rã `Classical Multiplicative` (`period=12`) & đối chiếu STL trên log, xuất `07_decomposition.png` & nhận xét 3 ý (Trend, Seasonal, Residual). | 100% |
| 5 | **Lưu Nhựt Tân** | `notebooks/bt1_acf_pacf.ipynb` (BT1) | Tải & xem trước dữ liệu (`head`, `info`, plot thô), tính & vẽ ACF/PACF đến `40 lags`, xuất `01`, `08` & trả lời 3 ý kết luận. | 100% |
| 6 | **Phạm Ngọc Phước** | `notebooks/bt2_white_noise.ipynb` (BT2) | Sinh `1000` điểm White Noise $\mathcal{N}(0, 1)$ (`seed=42`), kiểm tra ACF với `95% CI`, xuất `09`, `10` (cùng thang trục Y) & viết 5 dòng so sánh. | 100% |
| 7 | **Lê Quốc Thái** | Khung báo cáo BT6 (`output/report.md`) | Dựng khung báo cáo đủ 7 mục theo yêu cầu BT6, viết hoàn chỉnh Mục 1 (Mô tả dataset) và chuẩn bị vị trí nhúng biểu đồ/số liệu stdout. | 100% |
| 8 | **Lê Minh Tân (Leader)** | `[GATE CHECK]` Kiểm duyệt GĐ 1 | Review toàn bộ 5 notebooks (BT1→BT5) & khung `report.md`, kiểm tra quy chuẩn kỹ thuật trước khi mở khóa Giai đoạn 2. | 100% |

### 4.2. Giai đoạn 2: Đặc tả (`docs/`), Pipeline (`src/` + `main.py`), Kiểm thử (`tests/`) & Báo cáo cuối

| STT | Thành viên phụ trách | Đầu mục / File phụ trách | Nhiệm vụ chính & Đầu ra (Output) | Đóng góp |
| :---: | --- | --- | --- | :---: |
| 9 | **Bùi Thị Minh Trang** | `docs/data_quality.md`, `src/data_quality.py`, `tests/test_data_quality.py` (BT4) | Hoàn thiện đặc tả, 7 hàm xử lý missing/outliers, 4 unit test pass `pytest -v`, xuất `airpassengers_clean.csv` & biểu đồ `02`, `02b`, `03`. | 100% |
| 10 | **Lê Thị Kim Chi** | `docs/visualization.md`, `src/visualization.py` (BT5) | Hoàn thiện đặc tả và 3 hàm trực quan hóa (`plot_line_and_rolling`, `plot_seasonal`, `plot_seasonality_heatmap`), xuất `04`, `05`, `06`. | 100% |
| 11 | **Vũ Đức Vinh** | `docs/decomposition.md`, `src/decomposition.py`, `tests/test_decomposition.py` (BT3) | Hoàn thiện đặc tả, 4 hàm phân rã (`decompose_series`, `decompose_stl_log`, `summarize_residual`, `plot_decomposition`), 4 unit test pass `pytest -v` & `07_decomposition.png`. | 100% |
| 12 | **Lưu Nhựt Tân** | `docs/data_loader.md`, `src/data_loader.py`, `tests/test_data_loader.py` & phần BT1 `autocorrelation` (BT1) | Hoàn thiện đặc tả & module `data_loader` (5 unit test), phần BT1 trong `autocorrelation` (`compute_acf_pacf`, `plot_acf_pacf`, 2 unit test) & biểu đồ `01`, `08`. | 100% |
| 13 | **Phạm Ngọc Phước** | `src/config.py`, `src/__init__.py` & phần BT2 `autocorrelation` (BT2) | Hoàn thiện `ensure_directories()` & hằng số tập trung `src/config.py`, phần BT2 trong `docs/src/tests` `autocorrelation` (3 unit test) & biểu đồ `09`, `10`. | 100% |
| 14 | **Lê Minh Tân (Leader)** | `main.py`, `tests/test_pipeline.py`, `tests/test_visualization.py`, `pytest.ini` & Review PR | Viết `main.py` điều phối pipeline CRISP-DM, hoàn thiện smoke test & cấu hình `pytest`, review PR theo `AGENTS.md`, kiểm chứng `python main.py && pytest -v` (23/23 PASSED). | 100% |
| 15 | **Lê Quốc Thái** | Hoàn thiện báo cáo tổng hợp `output/report.md` (BT6) | Nhúng đủ 11 biểu đồ PNG (`01`, `02`, `02b`, `03`→`10`) và số liệu `stdout` chính xác vào `output/report.md` đủ 7 mục, rà soát thống nhất nội dung nộp bài. | 100% |
