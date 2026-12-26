"""Khung unit test cho src/visualization.py (BT5: Line, Rolling, Seasonal & Heatmap)."""

from pathlib import Path


def test_plot_line_and_rolling_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_line_and_rolling lưu được ảnh 04_line_rolling.png hợp lệ (dpi=150).

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi plot_line_and_rolling() với WINDOW=12 và kiểm tra tệp PNG.")


def test_plot_seasonal_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_seasonal lưu được ảnh 05_seasonal_plot.png hợp lệ theo 12 tháng.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi plot_seasonal() vào tmp_path và kiểm tra tệp PNG.")


def test_plot_seasonality_heatmap_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_seasonality_heatmap lưu được ảnh 06_seasonality_heatmap.png hợp lệ.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi plot_seasonality_heatmap() vào tmp_path và kiểm tra tệp PNG.")


def test_visualization_does_not_mutate_input_df(tmp_path: Path) -> None:
    """Kiểm tra toàn bộ hàm vẽ trong visualization.py không làm thay đổi DataFrame đầu vào.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Snapshot df gốc, chạy 3 hàm vẽ và assert df.equals(snapshot).")
