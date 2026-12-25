"""Khung module phân rã chuỗi thời gian Classical Multiplicative & STL (BT3)."""

from pathlib import Path
from typing import Any

import pandas as pd

from src.config import PERIOD


def decompose_series(
    df: pd.DataFrame,
    model: str = "multiplicative",
    period: int = PERIOD,
) -> Any:
    """Phân rã chuỗi thời gian bằng Classical Decomposition (mặc định multiplicative).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        model (str): Mô hình phân rã ('multiplicative' hoặc 'additive').
        period (int): Chu kỳ mùa vụ theo tháng (mặc định PERIOD=12).

    Returns:
        Any: Đối tượng DecomposeResult chứa 4 thành phần observed, trend, seasonal, resid.
    """
    raise NotImplementedError("TODO: Gọi statsmodels seasonal_decompose trên df.copy().")


def decompose_stl_log(df: pd.DataFrame, period: int = PERIOD) -> Any:
    """Phân rã đối chiếu bằng STL trên chuỗi đã biến đổi log (tùy chọn bổ trợ BT3).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        period (int): Chu kỳ mùa vụ theo tháng (mặc định PERIOD=12).

    Returns:
        Any: Đối tượng kết quả STL chứa observed, trend, seasonal, resid trên thang log.
    """
    raise NotImplementedError("TODO: Áp dụng np.log và chạy statsmodels STL.")


def summarize_residual(result: Any) -> dict[str, float]:
    """Tính các thống kê mô tả cơ bản của thành phần Residual sau phân rã.

    Args:
        result (Any): Kết quả trả về từ decompose_series() hoặc decompose_stl_log().

    Returns:
        dict[str, float]: Từ điển gồm các chỉ số như mean, std, min, max của residual.
    """
    raise NotImplementedError("TODO: Tính thống kê cơ bản trên result.resid.dropna().")


def plot_decomposition(
    result: Any,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ 4 thành phần Observed, Trend, Seasonal, Residual (07_decomposition.png).

    Args:
        result (Any): Kết quả phân rã từ decompose_series().
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ 4 subplot phân rã và lưu 07_decomposition.png.")
