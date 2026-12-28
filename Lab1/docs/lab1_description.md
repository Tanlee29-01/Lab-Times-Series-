# Lab 1: Phân tích Khám phá & Đánh giá Chất lượng Dữ liệu Chuỗi Thời gian (AirPassengers)

## 1. Define

### 1.1. Project Name
**Time Series Exploratory Data Analysis & Diagnostics Pipeline — AirPassengers (Lab 1 / Chương 2)**

### 1.2. Problem
Trước khi xây dựng các mô hình dự báo ở những chương sau (ARIMA, SARIMA, Machine Learning, Deep Learning), dữ liệu chuỗi thời gian cần được kiểm chứng chất lượng và giải mã cấu trúc phụ thuộc theo thời gian.

Nếu phân tích trực tiếp trên dữ liệu thô bị khuyết (`NaN`) hoặc chứa điểm ngoại lai (outliers), kết quả tính ACF/PACF sẽ bị đứt gãy độ trễ và thành phần phân rã (Trend, Seasonal, Residual) sẽ bị méo mó. Vì vậy, Lab 1 giải quyết bài toán kiểm tra và xử lý chất lượng dữ liệu trước, sau đó trực quan hóa, phân rã, phân tích tự tương quan và đối chiếu với nhiễu trắng (White Noise) để trả lời câu hỏi cốt lõi: **dữ liệu AirPassengers có đủ chất lượng và cấu trúc để tiến hành dự báo hay không?**

### 1.3. Target Users ( & Target Uses )
* **Sinh viên / Người học môn Phân tích chuỗi thời gian:** Nắm vững quy trình khai phá chuỗi thời gian chuẩn (tương tự CRISP-DM), hiểu bản chất dữ liệu thiếu, outliers, mùa vụ, xu hướng, ACF/PACF và White Noise.
* **Giảng viên / Người chấm bài:** Đánh giá đầy đủ 6 bài tập thực hành Chương 2 dựa trên mã nguồn tái lập, bộ biểu đồ trong `outputs/figures/` và báo cáo tổng hợp 7 mục.
* **Mục đích sử dụng (Target Uses):** Làm bước chuẩn hóa và đánh giá đầu vào (Data Readiness Assessment) trước khi chuyển sang giai đoạn mô hình hóa dự báo đơn biến.

### 1.4. Inputs / Outputs (I/O)

#### Inputs
| Nguồn đầu vào | Mô tả | Ghi chú kỹ thuật |
| --- | --- | --- |
| **AirPassengers Dataset** (`data/raw/AirPassengers.csv`) | Chuỗi thời gian đơn biến theo tháng giai đoạn 1949–1960 (144 quan sát) gồm cột thời gian `Month` và biến mục tiêu `#Passengers`. | Có thể tải từ URL (`raw.githubusercontent.com/jbrownlee/Datasets/master/AirPassengers.csv`) rồi lưu cục bộ tại `data/raw/`. |
| **Synthetic White Noise** | Chuỗi nhiễu trắng ngẫu nhiên sinh bằng NumPy gồm `1000` điểm ($\mathcal{N}(0, 1)$). | Cố định `seed=42` để đảm bảo kết quả tái lập. |
| **Synthetic Missing Data** | Bản sao của `df` được gán giả lập giá trị `NaN` (bao gồm cả điểm thiếu đơn lẻ và đoạn thiếu liên tiếp). | Không ghi đè lên dữ liệu gốc. |

#### Outputs
| Loại đầu ra | Đường dẫn | Nội dung chi tiết |
| --- | --- | --- |
| **Biểu đồ trực quan** | `outputs/figures/` | Toàn bộ hình ảnh phân tích từ Bài tập 1 đến Bài tập 5 (`01_...png` → `10_...png`), dùng để kiểm tra và nhúng trực tiếp vào báo cáo. |
| **Dữ liệu sạch** | `data/processed/airpassengers_clean.csv` | Chuỗi AirPassengers đã chuẩn hóa `datetime` index theo tháng và xử lý `NaN` (ưu tiên `linear interpolation` để bảo toàn xu hướng). |
| **Báo cáo tổng hợp** | `outputs/report.md` (hoặc `.pdf` / `.ipynb`) | Báo cáo 7 mục theo đúng yêu cầu Bài tập 6, tích hợp biểu đồ từ `outputs/figures/` cùng các số liệu ngắn gọn (`head`, `info`, `isna().sum()`, danh sách outlier, tỉ lệ lag vượt ngưỡng 95%). |

> *Ghi chú thiết kế:* Các kiểm tra nhanh như `head()`, `info()`, `isna().sum()`, giá trị Z-score/IQR của outlier được in ra stdout/notebook và trích dẫn trực tiếp trong `outputs/report.md`, không xuất file bảng rời nhằm tránh dư thừa cho tập dữ liệu nhỏ.

### 1.5. Technical Constraints
* **Ngôn ngữ & Thư viện:** Python 3.x với bộ thư viện khoa học dữ liệu tiêu chuẩn (`pandas`, `numpy`, `matplotlib`, `seaborn`, `statsmodels`) và `pytest` cho kiểm thử tự động.
* **Bảo toàn thứ tự thời gian:** Không xáo trộn dữ liệu (no shuffle). Cột `Month` phải chuyển sang `datetime64`, sắp xếp tăng dần và đặt làm `Index` với tần suất tháng đều nhau.
* **Tính tái lập (Reproducibility):** Cố định random seed (`np.random.seed(42)`) khi tạo dữ liệu `NaN` giả lập và chuỗi White Noise 1000 điểm.
* **Quy tắc tiền xử lý chuỗi thời gian:**
  * Không dùng `dropna()` hoặc điền trung bình toàn cục (`mean()`) vì làm đứt gãy trục thời gian hoặc san phẳng xu hướng.
  * Giữ nguyên dữ liệu gốc (`df`) và chỉ thao tác trên bản sao (`df.copy()`).
  * So sánh cả `Forward-fill (ffill)` và `Linear Interpolation`; cân nhắc dùng phương pháp cửa sổ trượt (`Rolling mean/variance`) bên cạnh `Z-score` / `IQR` để giảm nguy cơ gắn nhãn nhầm các tháng tăng trưởng cao ở cuối chuỗi là outlier.
* **Tham số đặc thù theo chu kỳ tháng:**
  * Chu kỳ mùa vụ `period = 12`, cửa sổ trượt `window = 12`, độ trễ kiểm tra ACF/PACF `lags = 40`.
  * Ưu tiên **Classical Decomposition** với `model='multiplicative'` (do biên độ mùa vụ phình to dần theo xu hướng), có thể tùy chọn đối chiếu **STL** trên chuỗi đã lấy `log`.
* **Phạm vi giới hạn:** Chỉ dừng ở kiểm tra chất lượng, khám phá và chẩn đoán cấu trúc chuỗi; chưa huấn luyện mô hình dự báo (ARIMA/SARIMA/ML/DL).
* **Quy chuẩn đầu ra:** Chỉ lưu biểu đồ vào `outputs/figures/`, dữ liệu sạch vào `data/processed/` và báo cáo vào `outputs/report.md`.

### 1.6. Evaluation Criteria
Bài làm được đánh giá đạt yêu cầu khi thỏa mãn toàn bộ tiêu chí theo từng bài tập và tiêu chí kỹ thuật chung:

| Hạng mục | Ánh xạ | Tiêu chí đạt |
| --- | --- | --- |
| **Chất lượng dữ liệu** | Bài tập 4 | Tạo được `NaN` giả lập (điểm lẻ & liên tiếp); kiểm tra bằng `isna().sum()`; xử lý bằng cả 2 cách (`ffill` và `interpolation`); phát hiện outliers bằng `Rolling mean/variance`, `Z-score` và `IQR` (kèm biểu đồ `03_outliers_detection.png`); có 2 biểu đồ so sánh trước–sau xử lý missing (`02_missing_vs_ffill.png` và `02b_missing_vs_interpolation.png`) lưu tại `output/figures/`. |
| **Trực quan hóa chuỗi** | Bài tập 5 | Có đủ 4 nhóm biểu đồ: line chart toàn bộ chuỗi, rolling mean & rolling std (`window=12`), seasonal plot theo tháng, heatmap seasonality (`month × year`); có kết luận về xu hướng, mùa vụ nổi bật và bất thường. |
| **Phân rã chuỗi** | Bài tập 3 | Sử dụng đúng dữ liệu tháng (`period=12`) với Classical Decomposition (hoặc STL); vẽ đủ 4 thành phần (`Observed`, `Trend`, `Seasonal`, `Residual`); mô tả rõ xu hướng tăng/giảm, mùa vụ mạnh/yếu và mức độ giống White Noise của Residual. |
| **Phân tích ACF/PACF** | Bài tập 1 | Có bước xem trước dữ liệu (`head`, `info`, `plot`); tính và vẽ ACF/PACF đến `40 lags`; trả lời rõ 3 ý: mức độ tự tương quan, biểu hiện xu hướng/mùa vụ và các lag quan trọng nhất. |
| **Kiểm tra White Noise** | Bài tập 2 | Sinh đúng `1000` điểm White Noise bằng NumPy; vẽ ACF và kiểm tra các lag so với ngưỡng tin cậy `95%`; so sánh trực quan ACF White Noise vs. ACF AirPassengers; viết đủ **5 dòng** mô tả sự khác biệt. |
| **Báo cáo tổng hợp** | Bài tập 6 | `outputs/report.md` (hoặc `.pdf`/`.ipynb`) đủ **7 mục**: (1) Mô tả dataset, (2) Kiểm tra ACF/PACF, (3) Kiểm tra white noise, (4) Phân rã chuỗi, (5) Vấn đề chất lượng dữ liệu, (6) Ý nghĩa trực quan hóa, (7) Kết luận dữ liệu có phù hợp để dự báo không. |
| **Kỹ thuật & Tái lập** | Toàn bộ | Pipeline chạy xuyên suốt không lỗi từ `data/raw/` đến `outputs/figures/` và `data/processed/airpassengers_clean.csv`; mã nguồn tách module rõ ràng, biểu đồ có đầy đủ tiêu đề, nhãn trục, chú giải và dễ đọc; toàn bộ bộ test trong `tests/` chạy pass (`pytest`). |

---

## 2. Design

### 2.1. System Architecture
Hệ thống được thiết kế theo kiến trúc pipeline tuyến tính gồm 5 tầng độc lập, bám sát quy trình khai phá chuỗi thời gian chuẩn ở Chương 1 (thực hiện tiền xử lý trước phân tích khám phá sâu):

```text
+-------------------------------------------------------------------+
| 1. DATA LAYER                                                     |
|    Raw CSV / URL (AirPassengers)  +  NumPy Synthetic Generators   |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| 2. PREPROCESSING & QUALITY CONTROL LAYER (BT4)                    |
|    Parse datetime -> Set Monthly Index -> NaN Simulation          |
|    isna().sum() -> Compare ffill vs Interpolation                 |
|    Outlier Detection (Rolling mean/var, Z-score / IQR)            |
+----------------+----------------------------------+---------------+
                 |                                  |
                 v                                  v
   [data/processed/airpassengers_clean.csv]   (Console diagnostics)
                 |
                 v
+-------------------------------------------------------------------+
| 3. ANALYSIS & DIAGNOSTICS LAYER (BT3, BT1, BT2)                   |
|    - Decomposition: Classical Multiplicative (or STL), period=12  |
|    - Autocorrelation: ACF / PACF (lags=40)                        |
|    - White Noise Check: 1000-pt N(0,1) ACF vs AirPassengers ACF   |
+---------------------------------+---------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| 4. VISUALIZATION LAYER (BT1-BT5)                                  |
|    Matplotlib / Seaborn / Statsmodels -> PNG figures (dpi=150)    |
+---------------------------------+---------------------------------+
                                  |
                                  v
                 [outputs/figures/*.png]
                                  |
                                  v
+-------------------------------------------------------------------+
| 5. REPORTING LAYER (BT6)                                          |
|    outputs/report.md (7 mục + hình minh họa + nhận xét inline)    |
+-------------------------------------------------------------------+
```

### 2.2. Modules

| Module | Vai trò & Chức năng chính | Ánh xạ bài tập | Đầu ra chính |
| --- | --- | --- | --- |
| `src/config.py` | Lưu hằng số và đường dẫn tập trung (`DATA_URL`, `RAW_PATH`, `CLEAN_PATH`, `FIG_DIR`, `SEED=42`, `LAGS=40`, `WINDOW=12`, `PERIOD=12`, `WN_SIZE=1000`, `Z_THRESHOLD=3.0`). | Dùng chung | Cấu hình toàn cục |
| `src/data_loader.py` | Tải dữ liệu (local hoặc URL), chuyển `Month` sang `datetime64`, sắp xếp tăng dần, đặt làm Index, in `head()`, `info()` và vẽ biểu đồ tổng quan thô. | BT1 (bước 1) | `DataFrame` gốc, `01_raw_overview.png` |
| `src/data_quality.py` | Giả lập `NaN`, kiểm tra `isna().sum()`, xử lý bằng `ffill` và `interpolate(method='linear')`, phát hiện outliers bằng Rolling mean/variance + Z-score + IQR (bảng đối chiếu + biểu đồ 3 tầng), vẽ 2 biểu đồ trước–sau xử lý missing (`NaN` vs `ffill`, `NaN` vs `Interpolation`) và lưu dữ liệu sạch. | BT4 | `airpassengers_clean.csv`, `02_missing_vs_ffill.png`, `02b_missing_vs_interpolation.png`, `03_outliers_detection.png` |
| `src/visualization.py` | Vẽ line chart toàn chuỗi, rolling mean/std (`window=12`), seasonal plot theo tháng qua các năm và heatmap seasonality (`month × year`). | BT5 | `04_line_rolling.png`, `05_seasonal_plot.png`, `06_seasonality_heatmap.png` |
| `src/decomposition.py` | Phân rã chuỗi bằng `seasonal_decompose(..., model='multiplicative', period=12)` (tùy chọn hàm phụ chạy STL trên `log`), vẽ 4 thành phần và xuất nhận xét cơ bản cho Residual. | BT3 | `07_decomposition.png` |
| `src/autocorrelation.py` | Tính & vẽ ACF/PACF đến `40 lags`; sinh 1000 điểm White Noise bằng NumPy, vẽ ACF với dải tin cậy 95%, đếm tỉ lệ lag vượt ngưỡng (in stdout) và vẽ biểu đồ so sánh cạnh nhau với AirPassengers. | BT1 (bước 2–3), BT2 | `08_acf_pacf_airpassengers.png`, `09_acf_white_noise.png`, `10_acf_comparison.png` |
| `main.py` | Điều phối chạy lần lượt các module theo đúng thứ tự CRISP-DM và in tóm tắt các chỉ số chính để đưa vào báo cáo. | Toàn bộ | Chuỗi artifact hoàn chỉnh |

### 2.3. Folder Structure

```text
lab1-time-series-eda/
├── AGENTS.md                            # Quy chuẩn & role viết code cho AI/team (<= 200 dòng/file, docstring I/O)
├── data/
│   ├── raw/
│   │   └── AirPassengers.csv       # Dữ liệu gốc AirPassengers (1949–1960)
│   └── processed/
│       └── airpassengers_clean.csv      # Chuỗi sạch sau xử lý missing (BT4)
|
│── docs/ 
│   ├── lab1_description.md              # Tài liệu mô tả tổng quan Lab 1
│   ├── data_loader.md                   # Đặc tả kỹ thuật module data_loader (BT1 bước 1)
│   ├── data_quality.md                  # Đặc tả kỹ thuật module data_quality (BT4)
│   ├── visualization.md                 # Đặc tả kỹ thuật module visualization (BT5)
│   ├── decomposition.md                 # Đặc tả kỹ thuật module decomposition (BT3)
│   └── autocorrelation.md               # Đặc tả kỹ thuật module autocorrelation (BT1, BT2)
│
├── notebooks/                           
│   ├── bt1_acf_pacf.ipynb               # BT1: Tải dữ liệu sơ bộ, tính & phân tích ACF/PACF (40 lags)
│   ├── bt2_white_noise.ipynb            # BT2: Sinh 1000 điểm White Noise, so sánh ACF & 5 dòng nhận xét
│   ├── bt3_decomposition.ipynb          # BT3: Classical / STL decomposition (period=12)
│   ├── bt4_data_quality.ipynb           # BT4: Giả lập NaN, ffill/interpolation, phát hiện outliers
│   └── bt5_visualization.ipynb          # BT5: Line, rolling (window=12), seasonal plot & heatmap
│
├── src/
│   ├── __init__.py
│   ├── config.py                        # Đường dẫn, tham số (lags=40, window=12, period=12, seed=42)
│   ├── data_loader.py                   # Tải dữ liệu, kiểm tra sơ bộ (head, info, plot)
│   ├── data_quality.py                  # Missing values & Outliers (BT4)
│   ├── visualization.py                 # Line, rolling, seasonal plot, heatmap (BT5)
│   ├── decomposition.py                 # Classical / STL decomposition (BT3)
│   ├── autocorrelation.py               # ACF/PACF & White Noise comparison (BT1, BT2)
│   └── _acf_helpers.py                  # Helper nội bộ cho ACF/PACF & White Noise (giữ <= 200 dòng)
├── output/
│   ├── figures/                         # Toàn bộ biểu đồ đầu ra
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
│   ├── test_data_loader.py              # Kiểm tra nạp CSV, DatetimeIndex tăng dần, freq='MS', đủ 144 dòng
│   ├── test_data_quality.py             # Kiểm tra không mutate df gốc, NaN giả lập, ffill/interpolation, outliers
│   ├── test_visualization.py            # Kiểm tra xuất đủ 3 biểu đồ BT5 (04..06) ở dpi=150 và không mutate df gốc
│   ├── test_decomposition.py            # Kiểm tra đủ 4 thành phần (Observed, Trend, Seasonal, Residual), period=12
│   ├── test_autocorrelation.py          # Kiểm tra ACF/PACF đủ 40 lags, White Noise 1000 điểm tái lập với seed=42
│   └── test_pipeline.py                 # Smoke test: chạy pipeline tạo đủ airpassengers_clean.csv & 11 biểu đồ
├── main.py                              # Entry point chạy toàn bộ pipeline
├── pytest.ini                           # Cấu hình pythonpath = . và testpaths = tests
└── requirements.txt                     # Danh sách thư viện Python cần thiết
```

### 2.4. Data Flow
Luồng dữ liệu tuân theo trình tự chuẩn Chương 1 (**tiền xử lý trước khi phân tích cấu trúc**) để tránh sai số dây chuyền:

```text
[AirPassengers.csv]
        │
        ▼ (1. Load & Validate — data_loader.py)
  df_raw (DatetimeIndex, monthly) ──► outputs/figures/01_raw_overview.png
        │                         ──► stdout: head(), info()
        ▼ (2. Quality Check & Cleaning — data_quality.py | BT4)
  df_missing (NaN giả lập) ──► stdout: isna().sum()
        │
        ├──► df_ffill  ──► output/figures/02_missing_vs_ffill.png
        ├──► df_interp ──► output/figures/02b_missing_vs_interpolation.png
        │
        └──► df_clean (linear interpolation + xử lý outliers)
                  │
                  ├──► Outlier scan (Rolling mean/var, Z-score, IQR)
                  │       ──► stdout/table: bảng đối chiếu outlier rows/indices
                  │       ──► output/figures/03_outliers_detection.png
                  │
                  └──► save: data/processed/airpassengers_clean.csv
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
(3. Visualize | BT5) (4. Decompose | BT3) (5. ACF/PACF | BT1)
 visualization.py     decomposition.py     autocorrelation.py
  • 04_line_rolling    • 07_decomposition   • 08_acf_pacf_airpassengers
  • 05_seasonal_plot   (Obs, Trend, Seas,   (lags = 40)
  • 06_heatmap          Residual)               │
        │                   │                   │  + [NumPy White Noise (1000 pts)]
        │                   │                   ▼
        │                   │             (6. White Noise | BT2)
        │                   │              • 09_acf_white_noise (95% CI)
        │                   │              • 10_acf_comparison
        │                   │              • stdout: % lags > 95% CI
        └───────────────────┼───────────────────┘
                            ▼
              (7. Reporting | BT6)
      outputs/figures/*.png + console metrics
                            │
                            ▼
                   outputs/report.md
      (7 mục: Dataset, ACF/PACF, White Noise,
       Decomposition, Quality, Viz, Conclusion)
```

| Bước | Input | Xử lý chính | Output |
| --- | --- | --- | --- |
| **1. Nạp & Khám phá thô** | `data/raw/AirPassengers.csv` | Parse `Month`, đặt Index, kiểm tra schema | `df_raw`, `01_raw_overview.png` |
| **2. Tiền xử lý (BT4)** | `df_raw` | Tạo `NaN`, đếm missing, so sánh `ffill` vs `interpolation`, quét outliers (bảng + biểu đồ 3 tầng) | `airpassengers_clean.csv`, `02_missing_vs_ffill.png`, `02b_missing_vs_interpolation.png`, `03_outliers_detection.png` |
| **3. Trực quan hóa (BT5)** | `airpassengers_clean.csv` | Line chart, rolling mean/std (`12`), seasonal plot, heatmap | `04_...png`, `05_...png`, `06_...png` |
| **4. Phân rã (BT3)** | `airpassengers_clean.csv` | Classical Multiplicative (`period=12`) hoặc STL + log | `07_decomposition.png`, `resid` |
| **5. Tự tương quan (BT1)** | `airpassengers_clean.csv` | Tính ACF/PACF đến `40 lags`, tìm lag nổi bật | `08_acf_pacf_airpassengers.png` |
| **6. White Noise (BT2)** | `white_noise` (1000 pts) + `df_clean` | Vẽ ACF với dải 95%, so sánh trực quan và đối chiếu | `09_...png`, `10_...png` |
| **7. Tổng hợp báo cáo (BT6)** | `outputs/figures/*.png` + log chỉ số | Viết phân tích, 5 dòng so sánh White Noise & kết luận tính sẵn sàng dự báo | `outputs/report.md` |

---

## 3. Hướng dẫn Chạy Pipeline & Kiểm thử (Execution & Testing)

Tất cả các lệnh bên dưới chạy từ thư mục gốc **`Lab1/`** sau khi đã kích hoạt môi trường ảo (`.venv`).

### 3.1. Cài đặt thư viện phụ thuộc
```bash
pip install -r requirements.txt
```

### 3.2. Chạy toàn bộ pipeline (`main.py`)
Thực thi tuần tự toàn bộ quy trình CRISP-DM (`data_loader` → `data_quality` → `visualization` → `decomposition` → `autocorrelation`), in tóm tắt chỉ số chẩn đoán ra console và sinh đủ `data/processed/airpassengers_clean.csv` cùng 11 biểu đồ PNG tại `output/figures/`:

```bash
python main.py
```

### 3.3. Chạy bộ kiểm thử tự động (`tests/`)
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

### 3.4. Kiểm tra tính tái lập end-to-end (Reproducibility Check)
Chạy liền mạch pipeline và toàn bộ bộ test để xác nhận mọi đầu ra đều tái lập sạch:

- **Windows PowerShell:**
  ```powershell
  python main.py; if ($?) { pytest -v }
  ```
- **CMD / Bash:**
  ```bash
  python main.py && pytest -v
  ```
