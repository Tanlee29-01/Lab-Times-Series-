"""Các hàm phụ trợ nội bộ cho module phân tích tự tương quan và White Noise."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.tsa.stattools import acf

from src.config import FIG_DPI, TARGET_COL


def extract_values(series: pd.Series | pd.DataFrame | np.ndarray) -> np.ndarray:
    """Trích xuất mảng 1 chiều kiểu float trên bản sao dữ liệu mà không làm đổi đầu vào.

    Args:
        series (pd.Series | pd.DataFrame | np.ndarray): Chuỗi hoặc mảng đầu vào không NaN.

    Returns:
        np.ndarray: Mảng float 1 chiều đã kiểm tra không rỗng và không chứa NaN.
    """
    if isinstance(series, pd.DataFrame):
        col = TARGET_COL if TARGET_COL in series.columns else series.columns[0]
        arr = series.copy()[col].to_numpy(dtype=float)
    elif isinstance(series, pd.Series):
        arr = series.copy().to_numpy(dtype=float)
    else:
        arr = np.asarray(series, dtype=float).copy().ravel()
    if arr.size == 0 or np.isnan(arr).any():
        raise ValueError("Chuỗi đầu vào phải không rỗng và không chứa giá trị NaN.")
    return arr


def calc_acf_and_exceed(
    values: np.ndarray,
    lags: int,
) -> tuple[np.ndarray, float, list[int]]:
    """Tính ACF, ngưỡng tin cậy 95% của nhiễu trắng và danh sách các lag vượt ngưỡng.

    Args:
        values (np.ndarray): Mảng 1 chiều kiểu float không chứa NaN.
        lags (int): Số độ trễ tối đa cần kiểm tra (1 <= lags < len(values)).

    Returns:
        tuple[np.ndarray, float, list[int]]: (acf_vals, ci_bound, exceed_lags).
    """
    if lags < 1 or len(values) <= lags:
        raise ValueError("Tham số lags phải >= 1 và nhỏ hơn độ dài chuỗi.")
    acf_vals = acf(values, nlags=lags, fft=False)
    ci_bound = float(1.96 / np.sqrt(len(values)))
    exceed_lags = [k for k in range(1, lags + 1) if abs(acf_vals[k]) > ci_bound]
    return acf_vals, ci_bound, exceed_lags


def draw_acf_panel(
    ax: plt.Axes,
    values: np.ndarray,
    lags: int,
    title: str,
    ci_label: str,
    highlight_exceed: bool = False,
) -> tuple[np.ndarray, float, list[int]]:
    """Vẽ subplot ACF kèm đường ngưỡng tin cậy 95% và đánh dấu lag vượt ngưỡng nếu cần.

    Args:
        ax (plt.Axes): Trục Matplotlib đích cần vẽ.
        values (np.ndarray): Mảng 1 chiều dữ liệu chuỗi thời gian.
        lags (int): Số độ trễ hiển thị trên trục hoành.
        title (str): Tiêu đề của subplot.
        ci_label (str): Nhãn chú giải cho ngưỡng tin cậy 95%.
        highlight_exceed (bool): Tô đỏ các lag vượt ngưỡng nếu True.

    Returns:
        tuple[np.ndarray, float, list[int]]: (acf_vals, ci_bound, exceed_lags).
    """
    acf_vals, ci_bound, exceed_lags = calc_acf_and_exceed(values, lags)
    plot_acf(values, lags=lags, alpha=0.05, bartlett_confint=False, ax=ax, title=title)
    ax.axhline(ci_bound, color="#1f77b4", linestyle="--", lw=0.95, alpha=0.8, label=ci_label)
    ax.axhline(-ci_bound, color="#1f77b4", linestyle="--", lw=0.95, alpha=0.8)
    if highlight_exceed and exceed_lags:
        pct = len(exceed_lags) / lags * 100.0
        ax.scatter(
            exceed_lags,
            [acf_vals[k] for k in exceed_lags],
            color="#d62728",
            s=52,
            zorder=5,
            label=f"Vượt 95% CI: {len(exceed_lags)}/{lags} ({pct:.2f}%)",
        )
    ax.set_xlabel("Độ trễ (Lag)")
    ax.set_ylabel("Hệ số tự tương quan (ACF)")
    ax.legend(loc="upper right", frameon=True, fontsize=9)
    return acf_vals, ci_bound, exceed_lags


def finalize_figure(fig: plt.Figure, save_path: Path | None, show: bool) -> None:
    """Căn chỉnh bố cục, lưu ảnh đúng FIG_DPI (nếu có) và đóng figure khi show=False.

    Args:
        fig (plt.Figure): Đối tượng biểu đồ cần lưu/hiển thị.
        save_path (Path | None): Đường dẫn tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu ảnh ra đĩa (nếu save_path khác None) và giải phóng figure.
    """
    fig.tight_layout()
    if save_path is not None:
        out_path = Path(save_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=FIG_DPI, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close(fig)
