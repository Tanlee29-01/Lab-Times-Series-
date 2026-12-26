"""Unit test cho src/visualization.py (BT5: Line, Rolling, Seasonal & Heatmap)."""

from pathlib import Path
import sys

import pandas as pd
from PIL import Image
import pytest

LAB1_DIR = Path(__file__).resolve().parents[1]
if str(LAB1_DIR) not in sys.path:
    sys.path.insert(0, str(LAB1_DIR))

from src.config import DATE_COL, FIG_DPI, TARGET_COL, WINDOW  # noqa: E402
from src.visualization import (  # noqa: E402
    plot_line_and_rolling,
    plot_seasonal,
    plot_seasonality_heatmap,
)


@pytest.fixture()
def sample_df() -> pd.DataFrame:
    """Tạo DataFrame chuỗi thời gian mẫu theo tháng để kiểm thử trực quan hóa.

    Args:
        Không có tham số đầu vào.

    Returns:
        pd.DataFrame: Bảng dữ liệu mẫu 24 tháng với cột DATE_COL và TARGET_COL.
    """
    idx = pd.date_range("1949-01-01", periods=24, freq="MS")
    values = [110 + i * 5 + (i % 12) * 3 for i in range(len(idx))]
    return pd.DataFrame({DATE_COL: idx, TARGET_COL: values})


def _assert_valid_png(path: Path, expected_dpi: float = FIG_DPI) -> None:
    """Kiểm tra tệp PNG tồn tại, không rỗng và có metadata DPI khớp cấu hình.

    Args:
        path (Path): Đường dẫn tệp PNG cần kiểm tra.
        expected_dpi (float): Giá trị DPI kỳ vọng (mặc định FIG_DPI).

    Returns:
        None.
    """
    assert path.exists() and path.is_file()
    assert path.stat().st_size > 0
    with Image.open(path) as img:
        assert img.format == "PNG"
        dpi = img.info.get("dpi")
        assert dpi is not None
        assert abs(dpi[0] - expected_dpi) < 1.0


def test_plot_line_and_rolling_saves_png(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    """Kiểm tra hàm plot_line_and_rolling lưu được ảnh 04_line_rolling.png hợp lệ (dpi=150).

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.
        sample_df (pd.DataFrame): DataFrame chuỗi thời gian mẫu đầu vào.

    Returns:
        None.
    """
    out_path = tmp_path / "04_line_rolling.png"
    plot_line_and_rolling(sample_df, window=WINDOW, save_path=out_path, show=False)
    _assert_valid_png(out_path)


def test_plot_seasonal_saves_png(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    """Kiểm tra hàm plot_seasonal lưu được ảnh 05_seasonal_plot.png hợp lệ theo 12 tháng.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.
        sample_df (pd.DataFrame): DataFrame chuỗi thời gian mẫu đầu vào.

    Returns:
        None.
    """
    out_path = tmp_path / "05_seasonal_plot.png"
    plot_seasonal(sample_df, save_path=out_path, show=False)
    _assert_valid_png(out_path)


def test_plot_seasonality_heatmap_saves_png(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    """Kiểm tra hàm plot_seasonality_heatmap lưu được ảnh 06_seasonality_heatmap.png hợp lệ.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.
        sample_df (pd.DataFrame): DataFrame chuỗi thời gian mẫu đầu vào.

    Returns:
        None.
    """
    out_path = tmp_path / "06_seasonality_heatmap.png"
    plot_seasonality_heatmap(sample_df, save_path=out_path, show=False)
    _assert_valid_png(out_path)


def test_visualization_does_not_mutate_input_df(tmp_path: Path, sample_df: pd.DataFrame) -> None:
    """Kiểm tra toàn bộ hàm vẽ trong visualization.py không làm thay đổi DataFrame đầu vào.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.
        sample_df (pd.DataFrame): DataFrame chuỗi thời gian mẫu đầu vào.

    Returns:
        None.
    """
    snapshot = sample_df.copy(deep=True)

    plot_line_and_rolling(sample_df, window=WINDOW, save_path=tmp_path / "04.png", show=False)
    plot_seasonal(sample_df, save_path=tmp_path / "05.png", show=False)
    plot_seasonality_heatmap(sample_df, save_path=tmp_path / "06.png", show=False)

    assert sample_df.equals(snapshot)