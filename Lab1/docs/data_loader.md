# ĐẶC TẢ KỸ THUẬT NẠP & KHÁM PHÁ SƠ BỘ DỮ LIỆU (DATA LOADER SPEC)

---

## 1. Purpose (Mục đích)

Chuẩn hóa module `Lab1/src/data_loader.py` (BT1 — bước 1) làm điểm nạp dữ liệu gốc duy nhất cho toàn bộ pipeline Lab 1 (`AirPassengers`, giai đoạn `1949-01` → `1960-12`, 144 quan sát theo tháng). Module thực hiện:
- Đọc dữ liệu từ tệp CSV gốc (`RAW_PATH`) mà không ghi đè hay xáo trộn thứ tự thời gian (`no shuffle`).
- Ép kiểu cột `Month` sang `datetime64` (`format="%Y-%m"`, tương thích cả định dạng `YYYY-MM-DD`), sắp xếp tăng dần và đặt làm `DatetimeIndex` tần suất đầu tháng (`'MS'`).
- In log kiểm tra sơ bộ (`head()`, `info()`, khoảng thời gian, `isna().sum()`, thống kê mô tả cơ bản) ra `stdout` và vẽ biểu đồ tổng quan thô `01_raw_overview.png` (`dpi=FIG_DPI`).

```text
data/raw/AirPassengers.csv (Month, #Passengers)
        │
        ▼ load_airpassengers(path=RAW_PATH)
df_raw (DatetimeIndex 'MS', 144 dòng, 0 NaN, bản sao độc lập)
        ├──► inspect_raw_data(df_raw)   ──► stdout: head(), info(), range, isna(), describe()
        └──► plot_raw_overview(df_raw)  ──► output/figures/01_raw_overview.png (dpi=150)
```

---

## 2. Input / Output Contract (Đặc tả Đầu vào & Đầu ra)

### 2.1 Đầu vào (Input)

- `path: Path = RAW_PATH`: Đường dẫn tệp CSV đầu vào (mặc định `Lab1/data/raw/AirPassengers.csv` nhập từ `src/config.py`), gồm 2 cột `Month` (`DATE_COL`, định dạng `YYYY-MM` hoặc `YYYY-MM-DD`) và `#Passengers` (`TARGET_COL`, giá trị số hành khách).
- `df: pd.DataFrame`: DataFrame `AirPassengers` đã chuẩn hóa `DatetimeIndex` (`'MS'`) và có cột `#Passengers` (`TARGET_COL`); không bị thay đổi (`mutate`) khi gọi `inspect_raw_data()` hoặc `plot_raw_overview()`.
- `save_path: Path | None = None`, `show: bool = False`: Tham số xuất biểu đồ (`dpi = FIG_DPI = 150`, tự tạo thư mục cha, đóng figure bằng `plt.close(fig)` khi `show=False`).

### 2.2 Đầu ra (Output)

| Hàm | Chữ ký & Kiểu trả về | Tác dụng phụ / Đầu ra tệp |
| --- | --- | --- |
| `load_airpassengers` | `(path: Path = RAW_PATH) -> pd.DataFrame` | Trả về bản sao `DataFrame` gồm 144 dòng, `DatetimeIndex` tăng dần tần suất `'MS'` (`1949-01-01` → `1960-12-01`), 1 cột `#Passengers` (`0 NaN`) |
| `inspect_raw_data` | `(df: pd.DataFrame) -> None` | In `head()`, `info()`, khoảng thời gian, `isna().sum()` và thống kê cơ bản (`min`, `max`, `mean`, `std`) ra `stdout` |
| `plot_raw_overview` | `(df: pd.DataFrame, save_path: Path | None = None, show: bool = False) -> None` | Vẽ biểu đồ đường tổng quan chuỗi gốc kèm đường Mean & điểm Min/Max; lưu `Lab1/output/figures/01_raw_overview.png` (`dpi=150`) nếu có `save_path` |

---

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

1. `load_airpassengers()` nạp `RAW_PATH` trả về đúng `144` dòng, 1 cột duy nhất `'#Passengers'`, không chứa `NaN` (`isna().sum() == 0`) và không có giá trị `<= 0`.
2. Index của `DataFrame` là `pd.DatetimeIndex`, sắp xếp tăng dần (`is_monotonic_increasing == True`), tần suất `'MS'` (`freqstr == "MS"`), trải từ `1949-01-01` đến `1960-12-01` và không có mốc thời gian trùng lặp.
3. Mỗi lần gọi `load_airpassengers()` trả về một bản sao độc lập: sửa đổi (`mutate`) DataFrame lần 1 không làm ảnh hưởng kết quả của lần gọi thứ 2.
4. `inspect_raw_data(df)` in đầy đủ `head()`, `info()`, khoảng thời gian và `isna().sum()` ra `stdout` mà không thay đổi `df`.
5. `plot_raw_overview(df, save_path=..., show=False)` không mutate `df`, tự tạo thư mục cha nếu cần, lưu tệp PNG hợp lệ (> 0 byte) đúng `dpi=FIG_DPI` và đóng figure khi `show=False`.
6. Tuân thủ `AGENTS.md`: `src/data_loader.py` và `tests/test_data_loader.py` đều `<= 200` dòng, mọi `def` đều có docstring đầy đủ `Args`/`Returns`, không hardcode đường dẫn cá nhân và toàn bộ unit test trong `tests/test_data_loader.py` đều **PASSED**.

---

## 4. How to do (Quy trình Hiện thực Chi Tiết)

1. **Nạp & chuẩn hóa (`load_airpassengers`):**
   - Kiểm tra tồn tại tệp `Path(path)` và đọc bằng `pd.read_csv(csv_path)`.
   - Kiểm tra sự hiện diện của `DATE_COL` (`"Month"`) và `TARGET_COL` (`"#Passengers"`).
   - Chuyển `DATE_COL` sang `datetime64` bằng `pd.to_datetime(..., format="%Y-%m")` (fallback `pd.to_datetime(...)` nếu tệp có định dạng `YYYY-MM-DD` như `airpassengers_clean.csv`).
   - Sắp xếp tăng dần theo thời gian (không shuffle), đặt `DATE_COL` làm `DatetimeIndex`, chuẩn hóa tần suất `asfreq("MS")` và trả về bản sao `.copy()` chỉ giữ cột `[TARGET_COL]`.
2. **Kiểm tra sơ bộ (`inspect_raw_data`):**
   - Thao tác trên `data = df.copy()`; in kích thước (`shape`), khoảng thời gian (`min -> max`), tần suất (`freqstr`), `head()`, `info()`, `isna().sum()` và thống kê mô tả cơ bản (`describe()`).
3. **Trực quan hóa tổng quan (`plot_raw_overview`):**
   - Lấy bản sao `series = df.copy()[TARGET_COL]`, tính `mean`, `std`, điểm `Min` (`1949-11: 104`) và `Max` (`1960-07: 622`).
   - Vẽ biểu đồ đường kèm vùng nền nhẹ, đường Mean nét đứt, điểm nổi bật Min/Max với chú thích mũi tên rõ ràng và hộp tóm tắt chỉ số; đặt tiêu đề, nhãn trục, lưới nhẹ, legend.
   - Gọi `fig.tight_layout()`, lưu PNG bằng `fig.savefig(out_path, dpi=FIG_DPI, bbox_inches="tight")` khi `save_path` khác `None`, và gọi `plt.show()` nếu `show=True` ngược lại `plt.close(fig)`.

---

## 5. Smoke Test & Verification (Hướng Dẫn Kiểm Thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy toàn bộ unit test của `data_loader` từ thư mục `Lab1/`:

```bash
pytest tests/test_data_loader.py -v
```

Chạy smoke test nạp dữ liệu gốc, in kiểm tra sơ bộ và xuất `01_raw_overview.png`:

```bash
python -c "from src.config import FIG_DIR, ensure_directories; from src.data_loader import load_airpassengers, inspect_raw_data, plot_raw_overview; ensure_directories(); df = load_airpassengers(); inspect_raw_data(df); plot_raw_overview(df, save_path=FIG_DIR / '01_raw_overview.png', show=False)"
```

### 5.2 Đầu ra mẫu của kiểm thử (Expected Test Output)

| Test case / Chỉ số (BT1 — bước 1) | Giá trị kỳ vọng (`RAW_PATH`) |
| --- | --- |
| `test_load_airpassengers_shape_and_columns` | PASSED (`shape == (144, 1)`, cột `'#Passengers'`, `0 NaN`) |
| `test_load_airpassengers_datetime_index` | PASSED (`DatetimeIndex`, tăng dần, `freq='MS'`, `1949-01-01` → `1960-12-01`) |
| `test_load_airpassengers_returns_independent_copy` | PASSED (mutate bản 1 không đổi bản 2) |
| `test_plot_raw_overview_saves_png` | PASSED (`01_raw_overview.png` tồn tại, > 0 byte, `df` không bị mutate) |
| Thống kê chuỗi gốc (`AirPassengers.csv`) | `n=144`, `Min=104` (`1949-11`), `Max=622` (`1960-07`), `Mean=280.30`, `Std=119.97` |
