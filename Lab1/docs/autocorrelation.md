# ĐẶC TẢ KỸ THUẬT PHÂN TÍCH ACF/PACF & KIỂM TRA WHITE NOISE (AUTOCORRELATION SPEC)

---

## 1. Purpose (Mục đích)

Module `Lab1/src/autocorrelation.py` tổng hợp hai bước chẩn đoán cấu trúc phụ thuộc theo thời gian:
- **[Phần BT1 — Lưu Nhựt Tân]**: Tính và vẽ biểu đồ ACF/PACF đến `LAGS = 40` cho chuỗi `AirPassengers` sạch (`08_acf_pacf_airpassengers.png`). *(Đang chờ hoàn thiện BT1.)*
- **[Phần BT2 — Phạm Ngọc Phước]**: Sinh chuỗi nhiễu trắng Gaussian White Noise $\mathcal{N}(0, 1)$ gồm `WN_SIZE = 1000` điểm cố định `SEED = 42`, tính tỉ lệ `% lag vượt 95% CI` trong `40` độ trễ đầu, vẽ biểu đồ kiểm tra White Noise (`09_acf_white_noise.png`) và so sánh trực quan cùng thang trục tung với `AirPassengers` (`10_acf_comparison.png`).

```text
SEED=42, WN_SIZE=1000 ──► generate_white_noise() ──► wn (np.ndarray, len=1000)
                                                          │
        ┌─────────────────────────────────────────────────┼──────────────────┐
        ▼                                                 ▼                  ▼
compute_white_noise_exceed_pct()             plot_white_noise_acf()   plot_acf_comparison(series, wn)
  -> % lags |ACF| > 1.96/sqrt(N)               -> 09_acf_white_noise    -> 10_acf_comparison (cùng trục Y)
```

---

## 2. Input / Output Contract (Đặc tả Đầu vào & Đầu ra)

### 2.1 Đầu vào (Input)

- **[BT1]** `series` (`pd.Series | np.ndarray`), `lags` (`int = LAGS = 40`), `save_path`, `show`. *(Chi tiết do BT1 bổ sung.)*
- **[BT2]**
  - `size: int = WN_SIZE` (`1000`), `seed: int = SEED` (`42`) cho `generate_white_noise()`.
  - `wn: np.ndarray` (chuỗi White Noise độ dài 1000, không NaN), `lags: int = LAGS` (`40`).
  - `series: pd.Series` (chuỗi `AirPassengers` sạch từ `airpassengers_clean.csv`, không mutate dữ liệu gốc).
  - `save_path: Path | None = None`, `show: bool = False` (lưu ở `FIG_DPI = 150` và đóng figure khi `show=False`).

### 2.2 Đầu ra (Output)

- **[BT1]** `compute_acf_pacf()` & `plot_acf_pacf()` → `Lab1/output/figures/08_acf_pacf_airpassengers.png`. *(BT1 bổ sung.)*
- **[BT2]**
  - `generate_white_noise(size=1000, seed=42)` → `np.ndarray` 1 chiều độ dài `1000`, tái lập hoàn toàn theo `seed`.
  - `compute_white_noise_exceed_pct(wn, lags=40)` → `float` tỉ lệ phần trăm (%) số lag từ `1..lags` có `|ACF| > 1.96 / sqrt(len(wn))`.
  - `plot_white_noise_acf(wn, lags=40, save_path, show)` → `None`; lưu biểu đồ sóng + ACF (`09_acf_white_noise.png`, `dpi=150`).
  - `plot_acf_comparison(series, wn, lags=40, save_path, show)` → `None`; lưu biểu đồ so sánh đặt cạnh nhau cùng thang trục tung `[-0.30, 1.08]` (`10_acf_comparison.png`, `dpi=150`).

---

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

- **[BT1]** *(BT1 bổ sung tiêu chí kiểm thử `compute_acf_pacf` & `plot_acf_pacf`.)*
- **[BT2]**
  1. `generate_white_noise(size=1000, seed=42)` trả về mảng 1 chiều `1000` phần tử và hai lần gọi với cùng `seed` cho kết quả bằng nhau tuyệt đối (`np.array_equal`).
  2. `compute_white_noise_exceed_pct(wn, lags=40)` trả về tỉ lệ nằm trong mức hợp lý của nhiễu trắng (`<= 10.0%`; thực tế với `seed=42` là `2.50%`, tức `1/40` lag tại `lag 20`).
  3. `plot_white_noise_acf()` và `plot_acf_comparison()` không làm thay đổi (`mutate`) `series` hay `wn` đầu vào, tạo đúng `09_acf_white_noise.png` và `10_acf_comparison.png` (> 0 byte) với `dpi=FIG_DPI` và cùng thang trục tung trên `10_acf_comparison.png`.
  4. Tuân thủ `AGENTS.md`: mỗi file `.py` `<= 200` dòng, mọi hàm có docstring `Args`/`Returns`, không thêm kiểm định ngoài đề (như Ljung-Box).

---

## 4. How to do (Quy trình Hiện thực Chi Tiết)

1. **[BT2] Sinh White Noise**: Trong `generate_white_noise()`, kiểm tra `size > 0`, cố định `np.random.seed(seed)` rồi gọi `np.random.normal(0.0, 1.0, size=size)`.
2. **[BT2] Tính ACF & ngưỡng 95% CI**: Dùng `statsmodels.tsa.stattools.acf(values, nlags=lags, fft=False)`, tính `ci_bound = 1.96 / np.sqrt(len(values))`, đếm số lag trong `1..lags` có `abs(acf_vals[k]) > ci_bound` và trả về tỉ lệ `%`.
3. **[BT2] Vẽ biểu đồ `09_acf_white_noise.png`**: Tạo 2 subplot dọc (trên: chuỗi sóng White Noise kèm `Mean=0` và `±1.96σ`; dưới: ACF 40 lags, dải 95% CI `bartlett_confint=False`, đánh dấu đỏ các lag vượt ngưỡng).
4. **[BT2] Vẽ biểu đồ `10_acf_comparison.png`**: Tạo `1 × 2` subplot với `sharey=True` và khóa chung `ylim=(-0.30, 1.08)` (hiện đủ nhãn trục tung cả hai bên), đánh dấu các đỉnh mùa vụ `lag 12, 24, 36` trên `AirPassengers` và hộp tóm tắt tỉ lệ vượt 95% CI trên mỗi panel.
5. **[BT1]** *(Dành cho Lưu Nhựt Tân bổ sung bước hiện thực `compute_acf_pacf` và `plot_acf_pacf`.)*

---

## 5. Smoke Test & Verification (Hướng Dẫn Kiểm Thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy kiểm thử phần BT2 từ thư mục `Lab1/`:

```bash
pytest tests/test_autocorrelation.py -k "not compute_acf_pacf" -v
```

Chạy smoke test xuất 2 biểu đồ BT2 từ dữ liệu sạch `airpassengers_clean.csv`:

```bash
python -c "import pandas as pd; from src.config import CLEAN_PATH, FIG_DIR, LAGS, TARGET_COL, ensure_directories; from src.autocorrelation import generate_white_noise, compute_white_noise_exceed_pct, plot_white_noise_acf, plot_acf_comparison; ensure_directories(); df = pd.read_csv(CLEAN_PATH, parse_dates=['Month'], index_col='Month').asfreq('MS'); wn = generate_white_noise(); pct = compute_white_noise_exceed_pct(wn, lags=LAGS); print(f'Exceed 95% CI: {pct:.2f}%'); plot_white_noise_acf(wn, save_path=FIG_DIR / '09_acf_white_noise.png'); plot_acf_comparison(df[TARGET_COL], wn, save_path=FIG_DIR / '10_acf_comparison.png')"
```

### 5.2 Đầu ra mẫu của kiểm thử (Expected Test Output)

| Test case / Chỉ số (BT2) | Giá trị kỳ vọng (`SEED=42`, `LAGS=40`) |
| --- | --- |
| `test_generate_white_noise_size_and_reproducibility` | PASSED (`len == 1000`, `np.array_equal(wn1, wn2)`) |
| `test_white_noise_acf_within_95_confidence_interval` | PASSED (`exceed_pct == 2.50%`, `<= 10.0%`) |
| `test_white_noise_plots_save_png_and_no_mutate` | PASSED (`09_acf_white_noise.png`, `10_acf_comparison.png` > 0 byte) |
| `compute_white_noise_exceed_pct(wn, lags=40)` | `2.50%` (`1/40` lag vượt ngưỡng $\pm 0.06198$ tại `lag 20`) |
| `AirPassengers` vs ngưỡng WN ($\pm 0.16333$) | `40/40` lags (`100.00%`) vượt ngưỡng; `ACF(1)=0.9508`, `ACF(12)=0.7548` |
