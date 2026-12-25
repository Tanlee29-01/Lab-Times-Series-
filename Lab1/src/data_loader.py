"""Khung module nạp dữ liệu và khám phá sơ bộ AirPassengers (BT1 - bước 1)."""

from pathlib import Path

import pandas as pd

from src.config import RAW_PATH


def load_airpassengers(path: Path = RAW_PATH) -> pd.DataFrame:
    """Nạp dữ liệu AirPassengers từ CSV, ép kiểu Month sang DatetimeIndex tần suất tháng (MS).

    Args:
        path (Path): Đường dẫn tệp CSV đầu vào (mặc định RAW_PATH từ src/config.py).

    Returns:
        pd.DataFrame: Bản sao DataFrame có DatetimeIndex tăng dần ('MS') và cột '#Passengers'.
    """
    raise NotImplementedError("TODO: Đọc CSV, parse Month ('%Y-%m'), sort và asfreq('MS').")


def inspect_raw_data(df: pd.DataFrame) -> None:
    """In thông tin khám phá sơ bộ của chuỗi gốc (head, info, khoảng thời gian) ra stdout.

    Args:
        df (pd.DataFrame): DataFrame AirPassengers đã chuẩn hóa DatetimeIndex.

    Returns:
        None: Chỉ in kết quả chẩn đoán ra màn hình console.
    """
    raise NotImplementedError("TODO: In head(), info() và thống kê cơ bản ra stdout.")


def plot_raw_overview(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ đường tổng quan chuỗi AirPassengers gốc (01_raw_overview.png).

    Args:
        df (pd.DataFrame): DataFrame AirPassengers cần trực quan hóa (không bị thay đổi).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure sau khi vẽ nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ và lưu biểu đồ tổng quan thô 01_raw_overview.png.")
