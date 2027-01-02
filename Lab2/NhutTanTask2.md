# Tóm tắt Lab 2 — Lưu Nhựt Tân (STT 5)

- **Nhiệm vụ:** Bài 5 (Phần 2) — Forecast trên tập test, đánh giá MAE / RMSE / MAPE và trả lời 9 câu hỏi Bài 5.
- **Nhánh Git:** `feat/lab2-bai5-forecast-tan`
- **File chính:** `Lab2/bai5_forecast_eval.ipynb` (dữ liệu `Lab2/data/raw/a10.csv` lấy từ nhánh của Trang).

## Nội dung đã hoàn thành (8 cells — đồng bộ phong cách các file Lab 2)
1. **Nạp dữ liệu & chia tập:** Sửa từ `AirPassengers.csv` sang đúng `a10.csv` (204 tháng, 07/1991 – 06/2008), chia Train 80% (163 tháng) / Test 20% (41 tháng) không shuffle khớp STT 4 (Vũ Đức Vinh).
2. **Bước 4 — Forecast & Biểu đồ:** Tái lập `ARIMA(1, 1, 1)` (AIC = 582.467, BIC = 591.730, hội tụ tốt), dự báo 41 tháng kèm 95% CI, xuất Top 5 tháng sai lệch lớn nhất và vẽ đồ thị Train / Test / Forecast đánh dấu điểm lệch lớn nhất.
3. **Bước 5 — Đánh giá:** Tính bảng 3 chỉ số bắt buộc **MAE, RMSE, MAPE (%)** và tỷ lệ `RMSE / MAE`.
4. **9 câu hỏi Bài 5:** Trả lời gọn, đầy đủ 9 câu theo đúng khung mẫu gốc (dựa trên số liệu Phần 1 của STT 4 và kết quả Forecast Phần 2).

## Việc cần làm tiếp
- Mở `Lab2/bai5_forecast_eval.ipynb`, chọn kernel `Lab1/.venv` và bấm **Run All** để xuất output & biểu đồ.
- Kiểm tra lại kết quả chạy, commit/mở PR gửi Leader và cập nhật trạng thái STT 5 trên Google Sheet.
