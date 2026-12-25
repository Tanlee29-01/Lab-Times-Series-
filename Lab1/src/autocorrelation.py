"""Khung module phân tích ACF/PACF (BT1 bước 2-3) và kiểm tra White Noise (BT2)."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import LAGS, SEED, WN_SIZE


def compute_acf_pacf(
    series: pd.Series | np.ndarray,
    lags: int = LAGS,
) -> tuple[np.ndarray, np.ndarray]:
    """Tính giá trị ACF và PACF của chuỗi đến độ trễ lags (mặc định 40 lags).

    Args:
        series (pd.Series | np.ndarray): Chuỗi thời gian đầu vào không chứa NaN.
        lags (int): Số độ trễ tối đa cần tính (mặc định LAGS=40).

    Returns:
        tuple[np.ndarray, np.ndarray]: Cặp mảng (acf_vals, pacf_vals) dài lags + 1.
    """
    raise NotImplementedError("TODO: Tính acf và pacf bằng statsmodels.tsa.stattools.")


def plot_acf_pacf(
    series: pd.Series,
    lags: int = LAGS,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ ACF và PACF cho chuỗi AirPassengers (08_acf_pacf_airpassengers.png).

    Args:
        series (pd.Series): Chuỗi AirPassengers sạch.
        lags (int): Số độ trễ hiển thị (mặc định LAGS=40).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ ACF và PACF đến 40 lags.")


def generate_white_noise(size: int = WN_SIZE, seed: int = SEED) -> np.ndarray:
    """Sinh chuỗi nhiễu trắng White Noise phân phối chuẩn N(0, 1) tái lập theo seed.

    Args:
        size (int): Số điểm cần sinh (mặc định WN_SIZE=1000).
        seed (int): Hạt giống ngẫu nhiên cố định (mặc định SEED=42).

    Returns:
        np.ndarray: Mảng 1 chiều chứa chuỗi White Noise độ dài size.
    """
    raise NotImplementedError("TODO: Sinh mảng N(0, 1) bằng NumPy với seed cố định.")


def compute_white_noise_exceed_pct(
    wn: np.ndarray,
    lags: int = LAGS,
) -> float:
    """Tính tỉ lệ phần trăm các lag (1..lags) của White Noise vượt ngưỡng tin cậy 95%.

    Args:
        wn (np.ndarray): Chuỗi White Noise đầu vào.
        lags (int): Số độ trễ cần kiểm tra (mặc định LAGS=40).

    Returns:
        float: Tỉ lệ phần trăm (%) số lag có |ACF| > 1.96 / sqrt(len(wn)).
    """
    raise NotImplementedError("TODO: Tính phần trăm lag vượt dải tin cậy 95%.")


def plot_white_noise_acf(
    wn: np.ndarray,
    lags: int = LAGS,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ ACF của White Noise kèm dải tin cậy 95% (09_acf_white_noise.png).

    Args:
        wn (np.ndarray): Chuỗi White Noise 1000 điểm.
        lags (int): Số độ trễ hiển thị (mặc định LAGS=40).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ ACF White Noise và lưu 09_acf_white_noise.png.")


def plot_acf_comparison(
    series: pd.Series,
    wn: np.ndarray,
    lags: int = LAGS,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ so sánh trực quan ACF AirPassengers và ACF White Noise (10_acf_comparison.png).

    Args:
        series (pd.Series): Chuỗi AirPassengers sạch.
        wn (np.ndarray): Chuỗi White Noise 1000 điểm.
        lags (int): Số độ trễ so sánh (mặc định LAGS=40).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ so sánh vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ 2 biểu đồ ACF đặt cạnh nhau cùng thang trục tung.")
