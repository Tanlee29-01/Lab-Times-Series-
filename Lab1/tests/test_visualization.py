"""Unit test cho src/visualization.py (BT5: Line, Rolling, Seasonal & Heatmap)."""

from pathlib import Path

from src.config import RAW_PATH, WINDOW
from src.data_loader import load_airpassengers
from src.visualization import (
    plot_line_and_rolling,
    plot_seasonal,
    plot_seasonality_heatmap,
)


def test_plot_line_and_rolling_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_line_and_rolling lưu được ảnh 04_line_rolling.png hợp lệ (dpi=150).

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)
    out_file = tmp_path / "04_line_rolling.png"

    plot_line_and_rolling(df, window=WINDOW, save_path=out_file, show=False)

    assert out_file.exists() and out_file.stat().st_size > 0


def test_plot_seasonal_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_seasonal lưu được ảnh 05_seasonal_plot.png hợp lệ theo 12 tháng.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)
    out_file = tmp_path / "05_seasonal_plot.png"

    plot_seasonal(df, save_path=out_file, show=False)

    assert out_file.exists() and out_file.stat().st_size > 0


def test_plot_seasonality_heatmap_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_seasonality_heatmap lưu được ảnh 06_seasonality_heatmap.png hợp lệ.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)
    out_file = tmp_path / "06_seasonality_heatmap.png"

    plot_seasonality_heatmap(df, save_path=out_file, show=False)

    assert out_file.exists() and out_file.stat().st_size > 0


def test_visualization_does_not_mutate_input_df(tmp_path: Path) -> None:
    """Kiểm tra toàn bộ hàm vẽ trong visualization.py không làm thay đổi DataFrame đầu vào.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)
    snapshot = df.copy()

    plot_line_and_rolling(df, window=WINDOW, save_path=tmp_path / "04.png", show=False)
    plot_seasonal(df, save_path=tmp_path / "05.png", show=False)
    plot_seasonality_heatmap(df, save_path=tmp_path / "06.png", show=False)

    assert df.equals(snapshot), "Các hàm trong visualization.py không được mutate df gốc."
