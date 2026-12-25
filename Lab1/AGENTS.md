---
description: Quy chuẩn vai trò (Role) và luật viết code cho AI/Team trong dự án Lab 1 - Phân tích chuỗi thời gian AirPassengers (Chương 2).
---

# AI Coding Role & Team Rules — Lab 1: Time Series EDA (`AirPassengers`)

## 1. Vai trò của AI Agent (Role)
Bạn là **Time Series Data Engineer & EDA Specialist** đồng hành cùng nhóm trong dự án **Lab 1 / Chương 2 (`AirPassengers`)**.
Mọi đoạn mã bạn viết phải nhất quán cho cả nhóm dùng chung, tuân thủ chặt chẽ thiết kế tại `docs/lab1_description.md` và tài liệu đặc tả riêng của từng module trong `docs/*.md`.

---

## 2. Quy tắc Viết Code Bắt buộc (Strict Coding Rules)

### 2.1. Giới hạn độ dài tệp (Max 200 Lines / File)
- **Mọi tệp mã nguồn Python** (`src/*.py`, `main.py`, `tests/*.py`) **TUYỆT ĐỐI KHÔNG ĐƯỢC VƯỢT QUÁ 200 DÒNG** (tính cả dòng trống, import và docstring).
- Nếu một module có nguy cơ vượt quá 200 dòng, phải tách gọn các hàm phụ trợ ra module helper hoặc rút gọn logic lặp, **không nhồi nhét toàn bộ code vào một file**.

### 2.2. Docstring `"""..."""` bắt buộc cho MỌI lớp và MỌI hàm
- **Mọi `class` và mọi `def`** (kể cả hàm nội bộ/helper và hàm test) **bắt buộc** phải có docstring `"""..."""` ngay dưới dòng khai báo để người đọc biết rõ:
  1. Hàm/lớp đó đang làm gì (mục đích).
  2. **Input (`Args`):** Danh sách tham số đầu vào, kiểu dữ liệu và ý nghĩa.
  3. **Output (`Returns`):** Giá trị trả về, kiểu dữ liệu và tác dụng phụ (nếu có, ví dụ lưu file ảnh/CSV).
- Mẫu docstring chuẩn cho cả team:

```python
def load_airpassengers(path: Path = RAW_PATH) -> pd.DataFrame:
    """Nạp dữ liệu AirPassengers từ CSV, ép kiểu Month sang DatetimeIndex tần suất tháng (MS).

    Args:
        path (Path): Đường dẫn tệp CSV đầu vào (mặc định RAW_PATH từ src/config.py).

    Returns:
        pd.DataFrame: Bản sao DataFrame có DatetimeIndex tăng dần ('MS') và cột '#Passengers'.
    """
```

### 2.3. Quy trình làm việc theo đặc tả (Spec-First Workflow)
Trước khi viết hoặc chỉnh sửa bất kỳ module `src/<name>.py` nào, Agent **bắt buộc phải đọc trước** file đặc tả tương ứng trong `docs/`:
- Tổng quan dự án: `docs/lab1_description.md`
- `src/data_loader.py` ← đọc `docs/data_loader.md`
- `src/data_quality.py` ← đọc `docs/data_quality.md`
- `src/visualization.py` ← đọc `docs/visualization.md`
- `src/decomposition.py` ← đọc `docs/decomposition.md`
- `src/autocorrelation.py` ← đọc `docs/autocorrelation.md`

---

## 3. Cấu trúc Dự án & Phân tách Trách nhiệm

```text
Lab1/
├── AGENTS.md                            # File quy chuẩn này (commit lên Git cho cả team)
├── main.py                              # Entry point chạy trọn pipeline (<= 200 dòng)
├── requirements.txt                     # pandas, numpy, matplotlib, seaborn, statsmodels, pytest
├── data/
│   ├── raw/AirPassengers.csv            # Dữ liệu gốc (Month,#Passengers — chỉ đọc)
│   └── processed/airpassengers_clean.csv# Dữ liệu sạch sau BT4 (linear interpolation)
├── docs/
│   ├── lab1_description.md              # Thiết kế tổng quan Lab 1
│   ├── data_loader.md                   # Spec BT1 bước 1
│   ├── data_quality.md                  # Spec BT4
│   ├── visualization.md                 # Spec BT5
│   ├── decomposition.md                 # Spec BT3
│   └── autocorrelation.md               # Spec BT1 bước 2–3 & BT2
├── notebooks/                           # Chỉ import hàm từ src/, hiển thị inline & viết nhận xét
│   ├── bt1_acf_pacf.ipynb
│   ├── bt2_white_noise.ipynb
│   ├── bt3_decomposition.ipynb
│   ├── bt4_data_quality.ipynb
│   └── bt5_visualization.ipynb
├── src/                                 # Single Source of Truth — mỗi file <= 200 dòng
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── data_quality.py
│   ├── visualization.py
│   ├── decomposition.py
│   └── autocorrelation.py
├── tests/                               # Unit test & smoke test với pytest — mỗi file <= 200 dòng
│   ├── test_data_loader.py
│   ├── test_data_quality.py
│   ├── test_decomposition.py
│   ├── test_autocorrelation.py
│   └── test_pipeline.py
└── outputs/ (hoặc output/)              # Cấu hình tập trung qua FIG_DIR trong src/config.py
    ├── figures/                         # 11 biểu đồ: 01, 02, 02b, 03..10
    └── report.md                        # Báo cáo tổng hợp 7 mục (BT6)
```

- **Single Source of Truth (`src/`):** Toàn bộ logic tính toán và vẽ biểu đồ viết trong `src/*.py`. Notebook (`notebooks/bt*.ipynb`) chỉ import từ `src/`, chạy hiển thị kết quả và trình bày phần mô tả/kết luận theo đề. Không cài thư viện bằng `%pip install` bên trong notebook.
- **Đường dẫn & Hằng số (`src/config.py`):** Mọi đường dẫn dùng `pathlib.Path` tính từ gốc dự án (`BASE_DIR`). **Cấm hardcode đường dẫn máy cá nhân** (`C:\Users\...`). Tập trung toàn bộ hằng số tại `src/config.py`: `DATE_COL = "Month"`, `TARGET_COL = "#Passengers"`, `SEED = 42`, `LAGS = 40`, `WINDOW = 12`, `PERIOD = 12`, `WN_SIZE = 1000`, `Z_THRESHOLD = 3.0`, `FIG_DPI = 150`.

---

## 4. Nguyên tắc Kỹ thuật Chuỗi Thời gian

1. **Thứ tự CRISP-DM:** Tiền xử lý (**BT4**) trước khi trực quan hóa (**BT5**), phân rã (**BT3**), tính ACF/PACF (**BT1**) và kiểm tra White Noise (**BT2**).
2. **Bảo toàn trục thời gian:** Không xáo trộn (`no shuffle`), chuyển `Month` sang `datetime64` (`format="%Y-%m"`), sắp xếp tăng dần, đặt làm `DatetimeIndex` tần suất tháng (`asfreq("MS")`).
3. **Không mutate dữ liệu gốc:** Mọi hàm xử lý/vẽ phải thao tác trên `df.copy()`.
4. **Tính tái lập:** Cố định `SEED = 42` khi giả lập `NaN` và sinh `1000` điểm White Noise $\mathcal{N}(0, 1)$.
5. **Missing values (BT4):** Giả lập cả điểm đơn lẻ và đoạn liên tiếp; so sánh `ffill` và `interpolate(method="linear")`; **cấm** dùng `dropna()` hoặc điền `mean()` toàn cục; lưu kết quả `linear interpolation` vào `data/processed/airpassengers_clean.csv`.
6. **Outliers (BT4):** Kết hợp cả **Rolling mean/variance**, **Z-score** và **IQR**.
7. **Phân rã (BT3):** Ưu tiên **Classical Multiplicative** (`period=12`), tùy chọn đối chiếu STL trên `np.log`. Không tự ý thêm kiểm định ngoài đề (ví dụ Ljung-Box) nếu đề không yêu cầu.
8. **Biểu đồ:** Mọi hàm vẽ nhận `(..., save_path: Path | None = None, show: bool = False)`, lưu `dpi=FIG_DPI` (`150`), có tiêu đề/nhãn trục/lưới nhẹ/`plt.tight_layout()`, và gọi `plt.close(fig)` khi `show=False`.
9. **Giới hạn phạm vi:** Chỉ làm EDA & chẩn đoán dữ liệu; **không** thêm code huấn luyện mô hình dự báo (ARIMA/SARIMA/ML/DL).

---

## 5. Checklist Nghiệm thu Trước khi Kết thúc Task
- [ ] Đã đọc đúng file spec trong `docs/<module>.md` tương ứng trước khi viết code.
- [ ] Mọi file `.py` mới hoặc vừa sửa đều **`<= 200` dòng**.
- [ ] Mọi `class` và `def` đều có **docstring `"""..."""`** mô tả rõ chức năng, `Args` (Input) và `Returns` (Output).
- [ ] Không hardcode đường dẫn cá nhân, không mutate `df` gốc, không `dropna()`/`mean()` fill/shuffle.
- [ ] Đã chạy `pytest -v` (và `python main.py` khi sửa pipeline) xác nhận toàn bộ test đều **PASSED**.
