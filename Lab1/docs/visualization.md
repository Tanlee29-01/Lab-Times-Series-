# ĐẶC TẢ KỸ THUẬT TRỰC QUAN HÓA CHUỖI THỜI GIAN (VISUALIZATION SPEC)

---

## 1. Purpose (Mục đích)

Chuẩn hóa module `Lab1/src/visualization.py` (BT5) để trực quan hóa xu hướng, độ biến động trượt và tính mùa vụ của tập `AirPassengers` từ DataFrame đã làm sạch (`airpassengers_clean.csv`). Luồng xử lý: `df` sạch -> sao chép nội bộ (không mutate) -> vẽ biểu đồ -> lưu PNG với `dpi=FIG_DPI` và đóng figure khi `show=False`.

---

## 2. Input / Output Contract (Đặc tả Đầu vào & Đầu ra)

### 2.1 Đầu vào (Input)

- `df` (`pd.DataFrame`): Chuỗi thời gian sạch (hỗ trợ `DatetimeIndex` hoặc cột thời gian/giá trị), không bị mutate sau khi gọi hàm.
- Tham số chuẩn: `window=WINDOW` (12), `save_path: Path | None = None`, `show: bool = False`, `dpi=FIG_DPI`.

### 2.2 Đầu ra (Output)

- `plot_line_and_rolling(df, window=WINDOW, save_path=None, show=False)` -> `Lab1/output/figures/04_line_rolling.png`.
- `plot_seasonal(df, save_path=None, show=False)` -> `Lab1/output/figures/05_seasonal_plot.png`.
- `plot_seasonality_heatmap(df, save_path=None, show=False)` -> `Lab1/output/figures/06_seasonality_heatmap.png`.

---

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

- Không làm thay đổi cột, index hoặc giá trị của `df` truyền vào.
- Xuất đủ 3 file PNG tại đúng đường dẫn với `dpi=FIG_DPI`.
- Khi `show=False`, figure được đóng sạch (`plt.close`), không rò rỉ bộ nhớ.
- File `src/visualization.py` giữ gọn `<= 200` dòng theo `AGENTS.md`.

---

## 4. How to do (Quy trình Hiện thực Chi tiết)

1. Chuẩn hóa chuỗi đầu vào qua helper nội bộ trên bản sao `df.copy()`.
2. Vẽ 3 biểu đồ tương ứng bằng `matplotlib` và `seaborn`.
3. Gọi helper lưu file (tạo thư mục cha nếu cần, dùng `FIG_DPI`), hiển thị nếu `show=True`, đóng figure nếu `show=False`.
4. Kiểm định nhanh bằng cách so sánh snapshot/columns của `df` trước và sau khi gọi hàm.

---

## 5. Smoke Test & Verification (Hướng dẫn Kiểm thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy từ thư mục `Lab1` (hoặc thêm `Lab1` vào `PYTHONPATH`):

```bash
python -c "import pandas as pd; from pathlib import Path; from src.visualization import plot_line_and_rolling, plot_seasonal, plot_seasonality_heatmap; df = pd.read_csv('data/processed/airpassengers_clean.csv', index_col=0, parse_dates=True); snap = df.copy(); out = Path('output/figures'); plot_line_and_rolling(df, save_path=out/'04_line_rolling.png'); plot_seasonal(df, save_path=out/'05_seasonal_plot.png'); plot_seasonality_heatmap(df, save_path=out/'06_seasonality_heatmap.png'); assert df.equals(snap)"