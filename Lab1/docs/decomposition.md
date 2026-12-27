# ĐẶC TẢ KỸ THUẬT PHÂN RÃ CHUỖI THỜI GIAN (DECOMPOSITION SPEC)

## 1. Purpose (Mục đích)

Module `src/decomposition.py` đóng gói toàn bộ logic của **BT3 (Phân rã chuỗi thời gian)** từ `notebooks/bt3_decomposition.ipynb` vào pipeline `Lab 1 / AirPassengers` (theo thứ tự CRISP-DM: sau BT4 tiền xử lý dữ liệu và BT5 trực quan hóa).

Mục tiêu:
- Tách chuỗi hành khách theo tháng (`#Passengers`, chu kỳ `period=12`) thành 4 thành phần: **Observed**, **Trend**, **Seasonal**, **Residual**.
- Ưu tiên **Classical Multiplicative Decomposition** (`Y = T × S × R`) vì biên độ dao động mùa vụ tăng tỷ lệ thuận theo xu hướng (năm 1949 biên độ = 44 nghìn, năm 1960 = 232 nghìn).
- Cung cấp tùy chọn đối chiếu bằng **STL trên thang log** (`np.log(Y)`).
- Xuất biểu đồ 4 thành phần tại `output/figures/07_decomposition.png` (`dpi=FIG_DPI=150`) và trả về thống kê mô tả cơ bản của phần dư.

```text
airpassengers_clean.csv (DatetimeIndex 'MS', 144 tháng, cột '#Passengers')
        │
        ▼
decompose_series(df, model="multiplicative", period=12)
        │
        ├──► decompose_stl_log(df, period=12)   [tùy chọn đối chiếu]
        ├──► summarize_residual(result)         [mean, std, min, max, count]
        └──► plot_decomposition(result, save_path=FIG_DIR/"07_decomposition.png")
```

## 2. Input / Output Contract (Đặc tả Đầu vào & Đầu ra)

### 2.1 Đầu vào (Input)

| Tham số / Tệp | Kiểu dữ liệu | Mô tả |
| :--- | :--- | :--- |
| `df` | `pd.DataFrame` | Dữ liệu sạch sau BT4 có `DatetimeIndex` tần suất `'MS'` (tăng dần) và cột `TARGET_COL = "#Passengers"`; hàm luôn thao tác trên `df.copy()`. |
| `model` | `str` | Mô hình phân rã cổ điển: `"multiplicative"` (mặc định) hoặc `"additive"`. |
| `period` | `int` | Chu kỳ mùa vụ theo tháng, mặc định `PERIOD = 12` từ `src/config.py`. |
| `save_path` | `Path \| None` | Đường dẫn xuất ảnh PNG; bỏ qua lưu tệp nếu là `None`. |
| `show` | `bool` | `True` để hiển thị trực tiếp, `False` để gọi `plt.close(fig)` sau khi lưu. |

### 2.2 Đầu ra (Output)

- **`decompose_series(df, model, period)`** → `DecomposeResult` chứa 4 chuỗi `observed`, `trend`, `seasonal`, `resid`.
- **`decompose_stl_log(df, period)`** → `DecomposeResult` (STL) trên `np.log(df[TARGET_COL])` với 4 thành phần tương ứng trên thang log.
- **`summarize_residual(result)`** → `dict[str, float]` gồm `mean`, `std`, `min`, `max`, `count` tính trên `result.resid.dropna()`.
- **`plot_decomposition(result, save_path, show)`** → `None`; lưu biểu đồ 4 subplot tại `save_path` với `dpi=FIG_DPI` (`150`) và `bbox_inches="tight"`.

## 3. Success Criteria (Tiêu chí Nghiệm thu & Kiểm thử Tự động)

1. Kết quả từ `decompose_series()` có đủ 4 thuộc tính `observed`, `trend`, `seasonal`, `resid` với độ dài khớp đầu vào.
2. Phép nhân `trend * seasonal * resid` tái tạo chính xác `observed` trên các dòng hợp lệ (sai số số học thỏa `np.allclose`).
3. Thành phần `seasonal` lặp lại đúng chu kỳ 12 tháng (`period=12`): 12 giá trị năm đầu bằng 12 giá trị năm thứ hai.
4. `plot_decomposition()` tạo được tệp PNG hợp lệ (> 0 byte) tại `save_path` khi chạy `show=False`.
5. Tuân thủ `AGENTS.md`: mỗi tệp `.py` `<= 200` dòng, mọi hàm có docstring `Args`/`Returns`, không mutate `df`, không hardcode đường dẫn, không thêm kiểm định ngoài đề.

## 4. How to do (Quy trình Hiện thực Chi Tiết)

1. **Chuẩn hóa chuỗi đầu vào (`_extract_series`)**: Kiểm tra sự tồn tại của cột `TARGET_COL`, sao chép `df.copy()[TARGET_COL].astype(float)`, sắp xếp theo trục thời gian (`sort_index()`).
2. **Phân rã cổ điển (`decompose_series`)**: Kiểm tra `model` hợp lệ (`multiplicative`/`additive`); với `multiplicative` kiểm tra dữ liệu dương; gọi `statsmodels.tsa.seasonal.seasonal_decompose(series, model=model, period=period)`.
3. **Phân rã đối chiếu STL (`decompose_stl_log`)**: Kiểm tra dữ liệu dương hoàn toàn, lấy `np.log(series)` và gọi `statsmodels.tsa.seasonal.STL(..., period=period, robust=True).fit()`.
4. **Thống kê phần dư (`summarize_residual`)**: Loại bỏ các giá trị `NaN` ở biên do trượt trung tâm 2×12 (`result.resid.dropna()`) rồi tính `mean`, `std`, `min`, `max`, `count`.
5. **Vẽ biểu đồ (`plot_decomposition`)**: Tạo 4 subplot dùng chung trục X (Observed, Trend, Seasonal, Residual), đặt tiêu đề tiếng Việt, nhãn trục, lưới nhẹ, `plt.tight_layout()`, lưu `dpi=FIG_DPI` khi `save_path` khác `None`, và đóng figure khi `show=False`.

## 5. Smoke Test & Verification (Hướng Dẫn Kiểm Thử & Đầu Ra Mẫu)

### 5.1 Hướng dẫn kiểm thử nhanh (Smoke Test Instructions)

Chạy kiểm thử đơn vị từ thư mục `Lab1/`:

```bash
pytest tests/test_decomposition.py -v
```

Kiểm thử nhanh module với dữ liệu gốc/sạch:

```bash
python -c "from pathlib import Path; import pandas as pd; from src.config import CLEAN_PATH, FIG_DIR; from src.decomposition import decompose_series, summarize_residual, plot_decomposition; df=pd.read_csv(CLEAN_PATH, parse_dates=['Month'], index_col='Month').asfreq('MS'); res=decompose_series(df); print(summarize_residual(res)); plot_decomposition(res, save_path=FIG_DIR/'07_decomposition.png')"
```

### 5.2 Đầu ra mẫu của kiểm thử (Expected Test Output)

| Test case / Chỉ số | Giá trị kỳ vọng trên AirPassengers (1949–1960, `period=12`) |
| :--- | :--- |
| `test_decompose_series_has_four_components` | PASSED |
| `test_decompose_multiplicative_reconstruction` | PASSED (`trend * seasonal * resid ≈ observed`) |
| `test_decompose_seasonal_period_12` | PASSED (`seasonal[:12] ≈ seasonal[12:24]`) |
| `test_plot_decomposition_saves_png` | PASSED (`07_decomposition.png` tồn tại, > 0 byte) |
| `summarize_residual(res)` (multiplicative) | `count=132`, `mean≈0.9982`, `std≈0.0334`, `min≈0.8941`, `max≈1.0940` |
