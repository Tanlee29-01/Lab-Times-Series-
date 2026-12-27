# ĐẶC TẢ KỸ THUẬT PHÂN TÍCH ACF/PACF & KIỂM TRA WHITE NOISE (AUTOCORRELATION SPEC)

---

## 1. Purpose (Mục đích)

Module `Lab1/src/autocorrelation.py` tổng hợp hai bước chẩn đoán cấu trúc phụ thuộc theo thời gian:
- **[Phần BT1 — Lưu Nhựt Tân]**: Tính toán hàm tự tương quan (**ACF**) và hàm tự tương quan riêng phần (**PACF**, phương pháp `ywm`) đến `LAGS = 40` cho chuỗi `AirPassengers` sạch (`airpassengers_clean.csv`), đồng thời trực quan hóa biểu đồ 2 tầng kèm ngưỡng tin cậy 95% (`08_acf_pacf_airpassengers.png`) để nhận diện mức độ tự tương quan, xu hướng (Trend), chu kỳ mùa vụ 12 tháng (`lag 12, 24, 36`) và các độ trễ trọng yếu (`lag 1, lag 12/13`).
- **[Phần BT2 — Phạm Ngọc Phước]**: Sinh chuỗi nhiễu trắng Gaussian White Noise $\mathcal{N}(0, 1)$ gồm `WN_SIZE = 1000` điểm cố định `SEED = 42`, tính tỉ lệ `% lag vượt 95% CI` trong `40` độ trễ đầu, vẽ biểu đồ kiểm tra White Noise (`09_acf_white_noise.png`) và so sánh trực quan cùng thang trục tung với `AirPassengers` (`10_acf_comparison.png`).

```text
df_clean['#Passengers'] (144 tháng, 0 NaN)
        ├──► compute_acf_pacf(lags=40)     ──► (acf_vals, pacf_vals) [len=41]
        └──► plot_acf_pacf(lags=40)        ──► 08_acf_pacf_airpassengers.png (ACF + PACF, 95% CI)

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

- **[BT1]**
  - `series: pd.Series | np.ndarray`: Chuỗi thời gian đầu vào (chuỗi `AirPassengers` sạch từ `CLEAN_PATH`, không chứa `NaN`, không bị mutate).
  - `lags: int = LAGS` (`40`): Số độ trễ tối đa cần tính/vẽ (`1 <= lags < len(series) // 2` để đảm bảo tính được `PACF`).
  - `save_path: Path | None = None`, `show: bool = False`: Đường dẫn lưu tệp PNG (`dpi = FIG_DPI = 150`) và cờ hiển thị/đóng figure.
- **[BT2]**
  - `size: int = WN_SIZE` (`1000`), `seed: int = SEED` (`42`) cho `generate_white_noise()`.
  - `wn: np.ndarray` (chuỗi White Noise độ dài 1000, không NaN), `lags: int = LAGS` (`40`).
  - `series: pd.Series` (chuỗi `AirPassengers` sạch từ `airpassengers_clean.csv`, không mutate dữ liệu gốc).
  - `save_path: Path | None = None`, `show: bool = False` (lưu ở `FIG_DPI = 150` và đóng figure khi `show=False`).

### 2.2 Đầu ra (Output)

- **[BT1]**
  - `compute_acf_pacf(series, lags=40)` → `tuple[np.ndarray, np.ndarray]`: Cặp mảng 1 chiều `(acf_vals, pacf_vals)` cùng độ dài `lags + 1` (`41`, gồm `lag 0` đến `lag 40`), với `acf_vals[0] == 1.0` và `pacf_vals[0] == 1.0`.
  - `plot_acf_pacf(series, lags=40, save_path, show)` → `None`: Vẽ biểu đồ 2 tầng ACF (dải Bartlett 95% CI + ngưỡng WN `±1.96/sqrt(N)`, nổi bật `lag 1, 12, 24, 36`) và PACF (`method='ywm'`, nổi bật các lag vượt 95% CI); lưu tại `Lab1/output/figures/08_acf_pacf_airpassengers.png` (`dpi=150`) nếu có `save_path`.
- **[BT2]**
  - `generate_white_noise(size=1000, seed=42)` → `np.ndarray` 1 chiều độ dài `1000`, tái lập hoàn toàn theo `seed`.
  - `compute_white_noise_exceed_pct(wn, lags=40)` → `float` tỉ lệ phần trăm (%) số lag từ `1..lags` có `|ACF| > 1.96 / sqrt(len(wn))`.
  - `plot_white_noise_acf(wn, lags=40, save_path, show)` → `None`; lưu biểu đồ sóng + ACF (`09_acf_white_noise.png`, `dpi=150`).
  - `plot_acf_comparison(series, wn, lags=40, save_path, show)` → `None`; lưu biểu đồ so sánh đặt cạnh nhau cùng thang trục tung `[-0.30, 1.08]` (`10_acf_comparison.png`, `dpi=150`).

---

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

- **[BT1]**
  1. `compute_acf_pacf(series, lags=40)` trả về đúng 2 mảng `np.ndarray` 1 chiều có chiều dài `41` (`lags + 1`), không chứa `NaN`, thỏa `acf_vals[0] == 1.0` và `pacf_vals[0] == 1.0`, mọi hệ số nằm trong `[-1.0, 1.0]` (với `method="ywm"`).
  2. Trên chuỗi `AirPassengers` sạch (`144` tháng), `ACF(1) > 0.90`, `ACF(12) > 0.70`, `PACF(1) > 0.90` và `|PACF(13)| > 0.40`, phản ánh rõ tự tương quan mạnh và chu kỳ mùa vụ 12 tháng.
  3. `plot_acf_pacf(series, lags=40, save_path=..., show=False)` không mutate `series`, tự tạo thư mục cha, lưu ảnh `08_acf_pacf_airpassengers.png` (> 0 byte) với `dpi=FIG_DPI` và đóng figure khi `show=False`.
  4. Tuân thủ `AGENTS.md`: `src/autocorrelation.py`, `src/_acf_helpers.py` và `tests/test_autocorrelation.py` đều `<= 200` dòng; mọi `def` đều có docstring `Args`/`Returns`.
- **[BT2]**
  1. `generate_white_noise(size=1000, seed=42)` trả về mảng 1 chiều `1000` phần tử và hai lần gọi với cùng `seed` cho kết quả bằng nhau tuyệt đối (`np.array_equal`).
  2. `compute_white_noise_exceed_pct(wn, lags=40)` trả về tỉ lệ nằm trong mức hợp lý của nhiễu trắng (`<= 10.0%`; thực tế với `seed=42` là `2.50%`, tức `1/40` lag tại `lag 20`).
  3. `plot_white_noise_acf()` và `plot_acf_comparison()` không làm thay đổi (`mutate`) `series` hay `wn` đầu vào, tạo đúng `09_acf_white_noise.png` và `10_acf_comparison.png` (> 0 byte) với `dpi=FIG_DPI` và cùng thang trục tung trên `10_acf_comparison.png`.
  4. Tuân thủ `AGENTS.md`: mỗi file `.py` `<= 200` dòng, mọi hàm có docstring `Args`/`Returns`, không thêm kiểm định ngoài đề (như Ljung-Box).

---

## 4. How to do (Quy trình Hiện thực Chi Tiết)

1. **[BT1] Tính toán ACF/PACF (`compute_acf_pacf`)**: Trích xuất mảng float 1 chiều an toàn bằng `extract_values(series)`, kiểm tra điều kiện hợp lệ `1 <= lags < len(values) // 2` (yêu cầu của PACF), sau đó gọi `statsmodels.tsa.stattools.acf(values, nlags=lags, fft=False)` và `pacf(values, nlags=lags, method="ywm")` để trả về cặp `(acf_vals, pacf_vals)`.
2. **[BT1] Vẽ biểu đồ `08_acf_pacf_airpassengers.png` (`plot_acf_pacf`)**: Ủy thác helper vẽ 2 tầng trong `src/_acf_helpers.py` để giữ `src/autocorrelation.py <= 200` dòng:
   - Panel trên (ACF): `plot_acf(..., lags=lags, alpha=0.05, bartlett_confint=True)` kèm 2 đường nét đứt `±1.96/sqrt(N)` (ngưỡng 95% CI nhiễu trắng), tô nổi bật và chú thích `Lag 1` cùng các đỉnh mùa vụ `12, 24, 36`, kèm hộp thống kê số lag vượt ngưỡng.
   - Panel dưới (PACF): `plot_pacf(..., lags=lags, alpha=0.05, method="ywm")` kèm 2 đường nét đứt `±1.96/sqrt(N)`, tô đỏ và chú thích tự động các lag có `|PACF| > 1.96/sqrt(N)` (chỉ hiện legend khi có lag vượt ngưỡng).
   - Hoàn tất bằng `finalize_figure(fig, save_path, show)` (`dpi=FIG_DPI=150`, `plt.close(fig)` khi `show=False`).
3. **[BT2] Sinh White Noise**: Trong `generate_white_noise()`, kiểm tra `size > 0`, cố định `np.random.seed(seed)` rồi gọi `np.random.normal(0.0, 1.0, size=size)`.
4. **[BT2] Tính ACF & ngưỡng 95% CI**: Dùng `statsmodels.tsa.stattools.acf(values, nlags=lags, fft=False)`, tính `ci_bound = 1.96 / np.sqrt(len(values))`, đếm số lag trong `1..lags` có `abs(acf_vals[k]) > ci_bound` và trả về tỉ lệ `%`.
5. **[BT2] Vẽ biểu đồ `09_acf_white_noise.png`**: Tạo 2 subplot dọc (trên: chuỗi sóng White Noise kèm `Mean=0` và `±1.96σ`; dưới: ACF 40 lags, dải 95% CI `bartlett_confint=False`, đánh dấu đỏ các lag vượt ngưỡng).
6. **[BT2] Vẽ biểu đồ `10_acf_comparison.png`**: Tạo `1 × 2` subplot với `sharey=True` và khóa chung `ylim=(-0.30, 1.08)` (hiện đủ nhãn trục tung cả hai bên), đánh dấu các đỉnh mùa vụ `lag 12, 24, 36` trên `AirPassengers` và hộp tóm tắt tỉ lệ vượt 95% CI trên mỗi panel.

---

## 5. Smoke Test & Verification (Hướng Dẫn Kiểm Thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy toàn bộ unit test của cả BT1 và BT2 trong `tests/test_autocorrelation.py` từ thư mục `Lab1/`:

```bash
pytest tests/test_autocorrelation.py -v
```

Chạy smoke test xuất biểu đồ BT1 (`08_acf_pacf_airpassengers.png`) và BT2 (`09_acf_white_noise.png`, `10_acf_comparison.png`) từ dữ liệu sạch `airpassengers_clean.csv`:

```bash
python -c "from src.config import CLEAN_PATH, FIG_DIR, LAGS, TARGET_COL, ensure_directories; from src.data_loader import load_airpassengers; from src.autocorrelation import compute_acf_pacf, plot_acf_pacf, generate_white_noise, compute_white_noise_exceed_pct, plot_white_noise_acf, plot_acf_comparison; ensure_directories(); series = load_airpassengers(CLEAN_PATH)[TARGET_COL]; acf_v, pacf_v = compute_acf_pacf(series, lags=LAGS); print(f'ACF(1)={acf_v[1]:.4f}, ACF(12)={acf_v[12]:.4f}, PACF(1)={pacf_v[1]:.4f}, PACF(13)={pacf_v[13]:.4f}'); plot_acf_pacf(series, lags=LAGS, save_path=FIG_DIR / '08_acf_pacf_airpassengers.png'); wn = generate_white_noise(); print(f'WN exceed 95% CI: {compute_white_noise_exceed_pct(wn, lags=LAGS):.2f}%'); plot_white_noise_acf(wn, save_path=FIG_DIR / '09_acf_white_noise.png'); plot_acf_comparison(series, wn, save_path=FIG_DIR / '10_acf_comparison.png')"
```

### 5.2 Đầu ra mẫu của kiểm thử (Expected Test Output)

| Test case / Chỉ số (BT1 & BT2) | Giá trị kỳ vọng (`airpassengers_clean.csv`, `SEED=42`, `LAGS=40`) |
| --- | --- |
| `test_compute_acf_pacf_length_and_values` (BT1) | PASSED (`len == 41`, `acf[0]==pacf[0]==1.0`, `ACF(1)=0.9492`, `ACF(12)=0.7606`, `PACF(13)=-0.5275`) |
| `test_plot_acf_pacf_saves_png_and_no_mutate` (BT1) | PASSED (`08_acf_pacf_airpassengers.png` > 0 byte, không mutate `series`) |
| `test_generate_white_noise_size_and_reproducibility` (BT2) | PASSED (`len == 1000`, `np.array_equal(wn1, wn2)`) |
| `test_white_noise_acf_within_95_confidence_interval` (BT2) | PASSED (`exceed_pct == 2.50%`, `<= 10.0%`) |
| `test_white_noise_plots_save_png_and_no_mutate` (BT2) | PASSED (`09_acf_white_noise.png`, `10_acf_comparison.png` > 0 byte) |
| `compute_white_noise_exceed_pct(wn, lags=40)` | `2.50%` (`1/40` lag vượt ngưỡng $\pm 0.06198$ tại `lag 20`) |
| `AirPassengers` sạch (`n=144`, ngưỡng WN $\pm 0.16333$) | `40/40` lags (`100.00%`) ACF vượt ngưỡng WN (`14/40` vượt Bartlett CI); `5/40` lags PACF vượt 95% CI (`[1, 2, 9, 11, 13]`) |
