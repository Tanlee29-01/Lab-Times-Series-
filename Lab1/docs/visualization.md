# ĐẶC TẢ KỸ THUẬT TRỰC QUAN HÓA CHUỖI THỜI GIAN (VISUALIZATION SPEC)

---

## 1. Purpose (Mục đích)

Chuẩn hóa module `Lab1/src/visualization.py` (BT5) cho tập dữ liệu `AirPassengers` (1949–1960, 144 tháng), làm nổi bật 3 đặc trưng chính: xu hướng tăng (trend), mùa vụ chu kỳ 12 tháng (seasonality) và phương sai phình dần theo thời gian. Luồng xử lý: `df` sạch -> sao chép nội bộ (không mutate) -> vẽ biểu đồ -> lưu PNG (`dpi=FIG_DPI`) -> đóng figure nếu `show=False`.

---

## 2. Input / Output Contract (Đặc tả Đầu vào & Đầu ra)

### 2.1 Đầu vào (Input)

- `df` (`pd.DataFrame`): Schema chuẩn gồm `DatetimeIndex` tần suất đầu tháng (`freq='MS'`) và cột mục tiêu `TARGET_COL = '#Passengers'` (cũng hỗ trợ fallback `DATE_COL = 'Month'` / `'Passengers'`), không bị mutate.
- `window` (`int`, mặc định `WINDOW=12`): Cửa sổ trượt theo tháng.
- `save_path` (`Path | None`, mặc định `None`): Đường dẫn xuất PNG.
- `show` (`bool`, mặc định `False`): Hiển thị nếu `True`; đóng figure nếu `False`.
- Hằng số cấu hình: `FIG_DPI = 150`, `DATE_COL`, `TARGET_COL`, `WINDOW` từ `src/config.py`.

### 2.2 Đầu ra (Output)

- `plot_line_and_rolling(df, window=WINDOW, save_path=None, show=False) -> None`: `Lab1/output/figures/04_line_rolling.png` (2 subplot dọc chia sẻ trục X).
- `plot_seasonal(df, save_path=None, show=False) -> None`: `Lab1/output/figures/05_seasonal_plot.png`.
- `plot_seasonality_heatmap(df, save_path=None, show=False) -> None`: `Lab1/output/figures/06_seasonality_heatmap.png`.

---

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

- Không mutate `df` gốc (`assert df.equals(snap)`).
- Xuất đủ 3 file PNG đúng tên tại `Lab1/output/figures/` với `dpi=FIG_DPI` (150).
- Đóng figure sạch (`plt.close`) khi `show=False`.
- `Lab1/src/visualization.py` tuân thủ `AGENTS.md` (`<= 200` dòng/file, docstring `Args:` / `Returns:`).

---

## 4. How to do (Quy trình Hiện thực Chi Tiết)

1. Import `DATE_COL`, `FIG_DPI`, `TARGET_COL`, `WINDOW` từ `src.config`.
2. Chuẩn hóa chuỗi trên bản sao `df.copy()` qua `_resolve_series` (ưu tiên `TARGET_COL` khi có nhiều cột).
3. Cài đặt 3 hàm vẽ, dùng 2 subplot dọc cho `04_line_rolling.png` để tách thang đo Rolling Std.
4. Xuất file qua `_finalize_plot` (`dpi=FIG_DPI`, `bbox_inches="tight"`, đóng figure khi `show=False`).

---

## 5. Smoke Test & Verification (Hướng Dẫn Kiểm Thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy từ thư mục gốc repo (trên nhánh `feat/phase2-visualization`):

```powershell
python -c "import sys, pandas as pd; sys.path.insert(0, 'Lab1'); from src.config import DATE_COL, TARGET_COL, FIG_DIR, WINDOW; from src.visualization import plot_line_and_rolling, plot_seasonal, plot_seasonality_heatmap; raw = pd.read_csv('Lab1/data/raw/AirPassengers.csv'); df = raw.copy(); df[DATE_COL] = pd.to_datetime(df[DATE_COL]); df[TARGET_COL] = pd.to_numeric(df[TARGET_COL], errors='coerce'); df = df.dropna().set_index(DATE_COL); snap = df.copy(); plot_line_and_rolling(df, window=WINDOW, save_path=FIG_DIR/'04_line_rolling.png'); plot_seasonal(df, save_path=FIG_DIR/'05_seasonal_plot.png'); plot_seasonality_heatmap(df, save_path=FIG_DIR/'06_seasonality_heatmap.png'); assert df.equals(snap); print('SMOKE_OK')"
 pytest -v 
```

### 5.2 Đầu ra mẫu của kiểm thử (Expected Test Output)

- Smoke test BT5: `SMOKE_OK` (kèm `assert df.equals(snap)`, metadata DPI 3 ảnh ~`150.01`).
- `python -m pytest -v`: `15 failed in 0.28s` — các lỗi `NotImplementedError: TODO:` nằm ở các file test chung của nhóm (`test_autocorrelation.py`, `test_data_loader.py`, `test_data_quality.py`, `test_decomposition.py`, `test_pipeline.py`); chưa có `test_visualization.py` riêng.

| Tiêu chí nghiệm thu | Kỳ vọng / Yêu cầu | Kết quả kiểm tra thực tế | Trạng thái | Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| Đồng bộ hằng số cấu hình | Dùng `DATE_COL`, `TARGET_COL`, `WINDOW`, `FIG_DPI` từ `Lab1/src/config.py` | Đã import và dùng đúng hằng số; `_resolve_series` ưu tiên `TARGET_COL` | PASSED | Giữ fallback tương thích ngược nếu cần |
| Chuẩn `AGENTS.md` | File `<= 200` dòng, docstring `Args:` / `Returns:` | Đếm được **170 dòng** (`<= 200`), đủ docstring | PASSED | Không đụng vào `config.py` (`ensure_directories`) |
| Không mutate `df` gốc | `assert df.equals(snap)` | Smoke test in `SMOKE_OK`, không báo lỗi | PASSED | Xử lý trên `df.copy()` |
| Biểu đồ `04_line_rolling.png` | Xuất tại `Lab1/output/figures/`, `dpi=150`, 2 subplot dọc | Đã xuất lại sau review, DPI ~`150.01`, 2 subplot dọc chia sẻ trục X | PASSED | Đã xác nhận metadata DPI bằng script |
| Biểu đồ `05_seasonal_plot.png` | Xuất tại `Lab1/output/figures/`, `dpi=150` | Đã xuất lại qua smoke test, đủ 12 tháng & legend 1949–1960 | PASSED | — |
| Biểu đồ `06_seasonality_heatmap.png` | Xuất tại `Lab1/output/figures/`, `dpi=150` | Đã xuất lại qua smoke test, ma trận `Month x Year` rõ | PASSED | — |
| Tài liệu `docs/visualization.md` | Đóng khối lệnh ở 5.1, có đủ mục 5.2 + bảng đối chiếu | Đã chốt bản đầy đủ 5.1 & 5.2 | PASSED | Lưu file trước khi `git add` |
| Kiểm thử `python -m pytest -v` | Toàn bộ test repo pass | `15 failed in 0.28s` | FAILED (ngoài BT5) | Do `NotImplementedError: TODO:` ở các module/test khác; chưa có `test_visualization.py` |