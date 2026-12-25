"""Khung unit test cho src/decomposition.py (BT3: Classical Multiplicative & STL)."""

from pathlib import Path


def test_decompose_series_has_four_components() -> None:
    """Kiểm tra kết quả phân rã có đủ 4 thành phần Observed, Trend, Seasonal, Residual.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi decompose_series() và kiểm tra 4 thuộc tính kết quả.")


def test_decompose_multiplicative_reconstruction() -> None:
    """Kiểm tra phép nhân Trend * Seasonal * Residual tái tạo chính xác Observed.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Kiểm tra np.allclose(trend * seasonal * resid, observed).")


def test_decompose_seasonal_period_12() -> None:
    """Kiểm tra thành phần Seasonal lặp lại đúng chu kỳ 12 tháng (period=12).

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: So sánh 12 tháng năm 1 và năm 2 của thành phần seasonal.")


def test_plot_decomposition_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_decomposition xuất được tệp ảnh PNG 4 thành phần hợp lệ.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi plot_decomposition() vào tmp_path và kiểm tra PNG.")
