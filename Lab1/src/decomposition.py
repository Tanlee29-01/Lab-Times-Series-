"""Module phân rã chuỗi thời gian Classical Multiplicative & STL (BT3)."""

from pathlib import Path
from typing import Any

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL, seasonal_decompose

from src.config import FIG_DPI, PERIOD, TARGET_COL


def _extract_series(df: pd.DataFrame, target_col: str = TARGET_COL) -> pd.Series:
    """Trích xuất chuỗi mục tiêu trên bản sao DataFrame và sắp xếp theo thời gian.

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian đầu vào (không bị thay đổi).
        target_col (str): Tên cột mục tiêu (mặc định TARGET_COL='#Passengers').

    Returns:
        pd.Series: Chuỗi float đã sắp xếp tăng dần theo index.
    """
    if target_col not in df.columns:
        raise KeyError(f"Không tìm thấy cột '{target_col}' trong DataFrame.")
    series = df.copy()[target_col].astype(float).sort_index()
    return series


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
    if model not in {"multiplicative", "additive"}:
        raise ValueError("Tham số 'model' chỉ hỗ trợ 'multiplicative' hoặc 'additive'.")
    series = _extract_series(df)
    if model == "multiplicative" and (series <= 0).any():
        raise ValueError("Mô hình multiplicative yêu cầu toàn bộ giá trị dương (> 0).")
    return seasonal_decompose(series, model=model, period=period)


def decompose_stl_log(df: pd.DataFrame, period: int = PERIOD) -> Any:
    """Phân rã đối chiếu bằng STL trên chuỗi đã biến đổi log (tùy chọn bổ trợ BT3).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        period (int): Chu kỳ mùa vụ theo tháng (mặc định PERIOD=12).

    Returns:
        Any: Đối tượng kết quả STL chứa observed, trend, seasonal, resid trên thang log.
    """
    series = _extract_series(df)
    if (series <= 0).any():
        raise ValueError("Biến đổi log yêu cầu toàn bộ giá trị dương (> 0).")
    log_series = np.log(series)
    return STL(log_series, period=period, seasonal=13, robust=True).fit()


def summarize_residual(result: Any) -> dict[str, float]:
    """Tính các thống kê mô tả cơ bản của thành phần Residual sau phân rã.

    Args:
        result (Any): Kết quả trả về từ decompose_series() hoặc decompose_stl_log().

    Returns:
        dict[str, float]: Từ điển gồm mean, std, min, max và count của residual hợp lệ.
    """
    resid_valid = pd.Series(result.resid).dropna()
    return {
        "count": float(len(resid_valid)),
        "mean": float(resid_valid.mean()),
        "std": float(resid_valid.std()),
        "min": float(resid_valid.min()),
        "max": float(resid_valid.max()),
    }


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
    y = result.observed
    trend = result.trend
    seasonal = result.seasonal
    resid_valid = pd.Series(result.resid).dropna()
    stats = summarize_residual(result)

    is_mult = abs(stats["mean"] - 1.0) < abs(stats["mean"])
    ref_line = 1.0 if is_mult else 0.0
    title_model = "Multiplicative" if is_mult else "Additive"

    fig, axes = plt.subplots(4, 1, figsize=(11.5, 8.6), sharex=True)
    fig.suptitle(
        f"Phân rã chuỗi thời gian AirPassengers (Classical {title_model}, period={PERIOD})",
        fontsize=13,
        fontweight="bold",
        y=0.985,
    )

    axes[0].plot(y.index, y.values, color="#1D4ED8", linewidth=1.7, label="Observed")
    axes[0].set_ylabel("Hành khách")
    axes[0].set_title("1. Observed — Chuỗi gốc", loc="left", fontsize=10, fontweight="bold")
    axes[0].grid(True, linestyle="--", alpha=0.45)
    axes[0].legend(loc="upper left", fontsize=8.5)

    axes[1].plot(trend.index, trend.values, color="#0F766E", linewidth=2.0, label="Trend")
    axes[1].set_ylabel("Trend")
    axes[1].set_title("2. Trend — Xu hướng dài hạn", loc="left", fontsize=10, fontweight="bold")
    axes[1].grid(True, linestyle="--", alpha=0.45)
    axes[1].legend(loc="upper left", fontsize=8.5)

    axes[2].plot(seasonal.index, seasonal.values, color="#D97706", linewidth=1.5, label="Seasonal")
    axes[2].axhline(ref_line, color="#64748B", linestyle=":", linewidth=1.0)
    axes[2].set_ylabel("Hệ số" if is_mult else "Seasonal")
    axes[2].set_title("3. Seasonal — Thành phần mùa vụ (12 tháng)", loc="left", fontsize=10, fontweight="bold")
    if is_mult:
        axes[2].set_ylim(0.72, 1.38)
    axes[2].grid(True, linestyle="--", alpha=0.45)
    axes[2].legend(loc="upper left", fontsize=8.5)

    axes[3].axhline(ref_line, color="#64748B", linestyle="--", linewidth=1.0, label=f"Mức chuẩn ({ref_line:.0f})")
    axes[3].vlines(resid_valid.index, ref_line, resid_valid.values, color="#DC2626", alpha=0.45, linewidth=0.9)
    axes[3].scatter(resid_valid.index, resid_valid.values, color="#B91C1C", s=16, zorder=3, label="Residual")
    axes[3].set_ylabel("Residual")
    axes[3].set_xlabel("Thời gian (Năm)")
    axes[3].set_title(
        f"4. Residual — Phần dư (mean={stats['mean']:.3f}, std={stats['std']:.3f})",
        loc="left",
        fontsize=10,
        fontweight="bold",
    )
    axes[3].grid(True, linestyle="--", alpha=0.45)
    axes[3].legend(loc="lower left", ncol=2, fontsize=8.5)

    if isinstance(y.index, pd.DatetimeIndex):
        axes[3].xaxis.set_major_locator(mdates.YearLocator(1))
        axes[3].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

    for ax in axes:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    plt.tight_layout(rect=[0, 0.01, 1, 0.955])

    if save_path is not None:
        out = Path(save_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out, dpi=FIG_DPI, bbox_inches="tight")

    if show:
        plt.show()
    else:
        plt.close(fig)