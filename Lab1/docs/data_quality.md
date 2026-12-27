# ĐẶC TẢ KỸ THUẬT KIỂM TRA & XỬ LÝ CHẤT LƯỢNG DỮ LIỆU (DATA QUALITY SPEC)

---

## 1. Purpose (Mục đích)

Chuẩn hóa module `src/data_quality.py` (BT4) để kiểm tra và xử lý chất lượng dữ liệu chuỗi thời gian `AirPassengers` (1949–1960, 144 tháng) trước khi chuyển sang các bước trực quan hóa (BT5), phân rã (BT3), ACF/PACF (BT1) và White Noise (BT2) theo thứ tự CRISP-DM.

Luồng xử lý chính:

```text
df_raw (DatetimeIndex 'MS', 144 dòng)
   ├──► simulate_missing(seed=42) ──► isna().sum() (9 NaN = 5 lẻ + 4 liên tiếp)
   │       ├──► fill_missing_ffill()          ──► 02_missing_vs_ffill.png
   │       └──► fill_missing_interpolation()  ──► 02b_missing_vs_interpolation.png
   │                                          ──► save_clean_data() -> airpassengers_clean.csv
   └──► detect_outliers(df_interp) (Rolling + Z-score + IQR)
                                              ──► 03_outliers_detection.png
```

Nguyên tắc bắt buộc: không mutate `df` gốc (`df.copy()`), không `dropna()`, không điền `mean()` toàn cục, không xáo trộn trục thời gian (`no shuffle`), cố định `SEED = 42` để đảm bảo tái lập.

---

## 2. Input / Output Contract (Đặc tả Đầu vào & Đầu ra)

### 2.1 Đầu vào (Input)

- `df` (`pd.DataFrame`): Chuỗi `AirPassengers` có `DatetimeIndex` tần suất tháng (`'MS'`) và cột mục tiêu `#Passengers` (`TARGET_COL`), không bị mutate sau khi gọi hàm.
- Các hằng số tập trung nhập từ `src/config.py`:
  - `CLEAN_PATH` (`data/processed/airpassengers_clean.csv`), `FIG_DIR` (`output/figures/`), `RAW_PATH` (`data/raw/AirPassengers.csv`)
  - `TARGET_COL = "#Passengers"`, `SEED = 42`, `WINDOW = 12`, `Z_THRESHOLD = 3.0`, `FIG_DPI = 150`.

### 2.2 Đầu ra (Output)

| Hàm | Chữ ký & Kiểu trả về | Tác dụng phụ / Đầu ra tệp |
| --- | --- | --- |
| `simulate_missing` | `(df, seed=SEED) -> pd.DataFrame` | Bản sao `df` có 9 `NaN` giả lập (5 điểm lẻ + 1 đoạn 4 tháng liên tiếp) |
| `fill_missing_ffill` | `(df_missing) -> pd.DataFrame` | Bản sao sạch sau `ffill()` (fallback `bfill()` nếu khuyết biên đầu) |
| `fill_missing_interpolation` | `(df_missing) -> pd.DataFrame` | Bản sao sạch sau `interpolate(method="linear")` (fallback biên) |
| `detect_outliers` | `(df, window=WINDOW, z_threshold=Z_THRESHOLD) -> dict[str, pd.Series]` | Dict 3 khóa `'rolling'`, `'zscore'`, `'iqr'` ánh xạ sang `Series` boolean |
| `plot_missing_comparison` | `(df_raw, df_missing, df_filled, method_name, save_path=None, show=False) -> None` | Lưu `02_missing_vs_ffill.png` hoặc `02b_missing_vs_interpolation.png` (`dpi=FIG_DPI`) |
| `plot_outliers_detection` | `(df, outliers, window=WINDOW, save_path=None, show=False) -> None` | Lưu `03_outliers_detection.png` gồm 3 tầng (`dpi=FIG_DPI`) |
| `save_clean_data` | `(df_clean, path=CLEAN_PATH) -> Path` | Lưu `data/processed/airpassengers_clean.csv` giữ nguyên `DatetimeIndex` |

---

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

- Không mutate dữ liệu đầu vào (`df.equals(snapshot)`) ở mọi hàm xử lý, vẽ và lưu tệp.
- `simulate_missing(df, seed=SEED)` tái lập 100% theo `seed`, tạo khác biệt khi đổi `seed`, luôn có ít nhất 1 điểm `NaN` đơn lẻ (run = 1) và 1 đoạn liên tiếp (run ≥ 3).
- `fill_missing_ffill` và `fill_missing_interpolation` giữ đủ 144 dòng, giữ nguyên `DatetimeIndex`, `isna().sum() == 0`, không dùng `dropna()` hay điền `mean()` toàn cục; nội suy tuyến tính đạt `MAE` thấp hơn `ffill` trên chuỗi có xu hướng.
- `detect_outliers` trả về đủ 3 khóa `{'rolling', 'zscore', 'iqr'}`, mỗi giá trị là `pd.Series` dtype `bool` cùng index với `df`, không chứa `NaN`, và phương pháp `rolling` phát hiện được spike nhân tạo `+300`.
- Các hàm vẽ hỗ trợ `(save_path, show)`, tự tạo thư mục cha, lưu ở `dpi=FIG_DPI` (`150`), đóng figure bằng `plt.close(fig)` khi `show=False`.
- Cả `src/data_quality.py` và `tests/test_data_quality.py` tuân thủ `<= 200` dòng/file và mọi hàm đều có docstring `"""..."""` ghi rõ `Args` và `Returns`.
- Toàn bộ unit test trong `tests/test_data_quality.py` đạt `PASSED` khi chạy `pytest`.

---

## 4. How to do (Quy trình Hiện thực Chi tiết)

1. **Helper nội bộ**: `_finalize_fig` căn chỉnh `tight_layout()`, lưu PNG (`dpi=FIG_DPI`, `bbox_inches="tight"`) và đóng figure khi `show=False`; `_longest_nan_block` xác định đoạn `NaN` liên tiếp dài nhất để zoom tự động trên biểu đồ 02/02b.
2. **Giả lập missing (`simulate_missing`)**: dùng `np.random.default_rng(seed)` chọn ngẫu nhiên 1 đoạn 4 tháng liên tiếp (tránh hai biên) và 5 điểm đơn lẻ không kề nhau trên bản sao `df.copy()`.
3. **Bù khuyết (`fill_missing_ffill`, `fill_missing_interpolation`)**: thao tác trên bản sao, ép kiểu `float`, gọi `.ffill().bfill()` hoặc `.interpolate(method="linear").bfill().ffill()`.
4. **Phát hiện outliers (`detect_outliers`)**:
   - **Rolling mean/variance**: `rolling(window=12, center=True, min_periods=3)`, cờ `|x - roll_mean| > 2.5 * sqrt(roll_var)`.
   - **Global Z-score**: `|(x - mean) / std| > z_threshold` (`3.0`).
   - **Global IQR**: ngoài khoảng `[Q1 - 1.5 * IQR, Q3 + 1.5 * IQR]`.
5. **Trực quan hóa & lưu trữ**: vẽ 2 tầng (toàn chuỗi + phóng to đoạn thiếu liên tiếp kèm `MAE`/`RMSE`) cho `02`/`02b`; vẽ 3 tầng đối chiếu `rolling`/`zscore`/`iqr` cho `03`; xuất `df_interp` ra `data/processed/airpassengers_clean.csv`.

---

## 5. Smoke Test & Verification (Hướng Dẫn Kiểm Thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy từ thư mục `Lab1`:

```bash
python -m pytest tests/test_data_quality.py -v
```

Kiểm tra nhanh tạo CSV sạch và 3 biểu đồ PNG bằng `.venv`:

```bash
.venv\Scripts\python.exe -c "import pandas as pd; from src.config import RAW_PATH, CLEAN_PATH, FIG_DIR, DATE_COL, SEED, WINDOW, Z_THRESHOLD; from src.data_quality import simulate_missing, fill_missing_ffill, fill_missing_interpolation, detect_outliers, plot_missing_comparison, plot_outliers_detection, save_clean_data; df=pd.read_csv(RAW_PATH); df[DATE_COL]=pd.to_datetime(df[DATE_COL], format='%Y-%m'); df=df.sort_values(DATE_COL).set_index(DATE_COL).asfreq('MS'); m=simulate_missing(df, seed=SEED); f=fill_missing_ffill(m); i=fill_missing_interpolation(m); o=detect_outliers(i, window=WINDOW, z_threshold=Z_THRESHOLD); plot_missing_comparison(df, m, f, 'Forward-fill', save_path=FIG_DIR/'02_missing_vs_ffill.png'); plot_missing_comparison(df, m, i, 'Linear Interpolation', save_path=FIG_DIR/'02b_missing_vs_interpolation.png'); plot_outliers_detection(i, o, window=WINDOW, save_path=FIG_DIR/'03_outliers_detection.png'); save_clean_data(i, path=CLEAN_PATH)"
```

### 5.2 Đầu ra mẫu của kiểm thử (Expected Test Output)

Kết quả thực tế đã kiểm chứng (`src/data_quality.py`: 200 dòng, `tests/test_data_quality.py`: 171 dòng):

- `python -m pytest tests/test_data_quality.py -v` → **4 passed** (`test_simulate_missing_no_mutate_and_reproducible`, `test_fill_missing_ffill_and_interpolation`, `test_detect_outliers_methods_and_no_mutate`, `test_plots_and_save_clean_data`).
- Số liệu trên `AirPassengers.csv` (`SEED = 42`, `WINDOW = 12`, `Z_THRESHOLD = 3.0`):

| Hạng mục kiểm tra | Kết quả |
| --- | --- |
| Dữ liệu gốc `df_raw` | `(144, 1)`, `isna().sum() = 0` |
| Dữ liệu giả lập `df_missing` | `9 NaN` (`6.25%`): 5 lẻ (`1951-02`, `1956-12`, `1958-01`, `1959-04`, `1959-10`) + đoạn 4 tháng (`1952-07` → `1952-10`) |
| `fill_missing_ffill` | `NaN` còn lại = `0`, `MAE = 20.22`, `RMSE = 25.89` |
| `fill_missing_interpolation` | `NaN` còn lại = `0`, `MAE = 16.89`, `RMSE = 19.66` |
| `detect_outliers(df_interp)` | `rolling`: 0, `zscore`: 0, `iqr`: 0 (trên chuỗi sạch không chèn spike) |
| Tệp đầu ra | `data/processed/airpassengers_clean.csv`, `02_missing_vs_ffill.png`, `02b_missing_vs_interpolation.png`, `03_outliers_detection.png` |
