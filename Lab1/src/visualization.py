"""Khung module trực quan hóa chuỗi thời gian: Line, Rolling, Seasonal & Heatmap (BT5)."""

from pathlib import Path

import pandas as pd

from src.config import WINDOW


def plot_line_and_rolling(
    df: pd.DataFrame,
    window: int = WINDOW,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ line chart toàn bộ chuỗi kèm Rolling Mean và Rolling Std (04_line_rolling.png).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        window (int): Kích thước cửa sổ trượt theo tháng (mặc định WINDOW=12).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ line chart + rolling mean/std 04_line_rolling.png.")


def plot_seasonal(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ mùa vụ theo 12 tháng qua từng năm (05_seasonal_plot.png).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ seasonal plot theo tháng qua các năm.")


def plot_seasonality_heatmap(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ heatmap seasonality theo ma trận tháng x năm (06_seasonality_heatmap.png).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Tạo bảng pivot month x year và vẽ heatmap.")
