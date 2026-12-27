"""Các hàm phụ trợ nội bộ cho module phân tích tự tương quan và White Noise."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
from statsmodels.tsa.stattools import acf, pacf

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


def calc_acf_pacf_arrays(
    values: np.ndarray,
    lags: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Tính cặp mảng ACF và PACF (method='ywm') đến độ trễ lags trên mảng 1 chiều.

    Args:
        values (np.ndarray): Mảng 1 chiều kiểu float không chứa NaN.
        lags (int): Số độ trễ tối đa cần tính (1 <= lags < len(values) // 2).

    Returns:
        tuple[np.ndarray, np.ndarray]: Cặp mảng (acf_vals, pacf_vals) dài lags + 1.
    """
    if lags < 1 or lags >= len(values) // 2:
        raise ValueError("Tham số lags phải >= 1 và nhỏ hơn một nửa độ dài chuỗi.")
    acf_vals = np.asarray(acf(values, nlags=lags, fft=False), dtype=float)
    pacf_vals = np.asarray(pacf(values, nlags=lags, method="ywm"), dtype=float)
    return acf_vals, pacf_vals


def draw_bt1_acf_pacf(
    values: np.ndarray,
    lags: int,
    save_path: Path | None,
    show: bool,
) -> None:
    """Vẽ biểu đồ 2 tầng ACF và PACF cho BT1 kèm ngưỡng tin cậy 95% và chú thích lag nổi bật.

    Args:
        values (np.ndarray): Mảng 1 chiều chuỗi AirPassengers sạch không chứa NaN.
        lags (int): Số độ trễ hiển thị (mặc định 40).
        save_path (Path | None): Đường dẫn tệp PNG đầu ra; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ 08_acf_pacf_airpassengers.png vào save_path (nếu có).
    """
    acf_vals, pacf_vals = calc_acf_pacf_arrays(values, lags)
    ci = float(1.96 / np.sqrt(len(values)))
    acf_ex = [k for k in range(1, lags + 1) if abs(acf_vals[k]) > ci]
    pacf_ex = [k for k in range(1, lags + 1) if abs(pacf_vals[k]) > ci]
    fig, (ax_a, ax_p) = plt.subplots(2, 1, figsize=(13.0, 8.8))

    plot_acf(values, lags=lags, alpha=0.05, bartlett_confint=True, ax=ax_a, title=f"Hàm Tự tương quan (ACF) — AirPassengers ({lags} lags, 95% CI)")
    ax_a.axhline(ci, color="#2c3e50", ls="--", lw=1.0, alpha=0.75, label=f"Ngưỡng 95% CI giả thuyết WN (±{ci:.4f})")
    ax_a.axhline(-ci, color="#2c3e50", ls="--", lw=1.0, alpha=0.75)
    peaks = [k for k in (1, 12, 24, 36) if k <= lags]
    if peaks:
        ax_a.scatter(peaks, [acf_vals[k] for k in peaks], color="#d95f02", s=58, zorder=6, edgecolor="black", label="Lag nổi bật (Lag 1 & đỉnh mùa vụ 12, 24, 36)")
        for k in peaks:
            dx, dy = (2.2, 0.08) if k == 1 else (0.0, 0.14)
            ax_a.annotate(f"Lag {k}\n({acf_vals[k]:+.2f})", xy=(k, acf_vals[k]), xytext=(k + dx, acf_vals[k] + dy), ha="center", fontsize=8.6, fontweight="bold", color="#a63603", arrowprops={"arrowstyle": "->", "color": "#d95f02", "lw": 0.95})
    ax_a.set(xlim=(-1, lags + 1.5), ylim=(-0.32, 1.18), xlabel="Độ trễ (Lag — tháng)", ylabel="Hệ số ACF")
    ax_a.set_xticks(range(0, lags + 1, 2))
    ax_a.legend(loc="upper right", frameon=True, fontsize=9)
    ax_a.grid(True, ls=":", alpha=0.55)
    ax_a.text(0.53, 0.96, f"Vượt 95% CI (WN null): {len(acf_ex)}/{lags} ({len(acf_ex) / lags * 100:.0f}%)\nACF(1)={acf_vals[1]:+.4f} | ACF({lags})={acf_vals[lags]:+.4f}", transform=ax_a.transAxes, ha="center", va="top", fontsize=8.6, bbox={"boxstyle": "round,pad=0.36", "facecolor": "white", "alpha": 0.92, "edgecolor": "#cccccc"})

    plot_pacf(values, lags=lags, alpha=0.05, method="ywm", ax=ax_p, title=f"Hàm Tự tương quan riêng phần (PACF, method='ywm') — AirPassengers ({lags} lags, 95% CI)")
    ax_p.axhline(ci, color="#2c3e50", ls="--", lw=1.0, alpha=0.75, label=f"Ngưỡng 95% CI (±{ci:.4f})")
    ax_p.axhline(-ci, color="#2c3e50", ls="--", lw=1.0, alpha=0.75)
    if pacf_ex:
        ax_p.scatter(pacf_ex, [pacf_vals[k] for k in pacf_ex], color="#d62728", s=58, zorder=6, edgecolor="black", label=f"PACF vượt 95% CI: {len(pacf_ex)}/{lags} lags ({pacf_ex})")
        top_p = sorted(pacf_ex, key=lambda k: abs(pacf_vals[k]), reverse=True)[:6]
        for idx, k in enumerate(sorted(top_p)):
            val = pacf_vals[k]
            dx = 2.6 if k == 1 else (3.0 if k == 13 else (-1.4 if idx % 2 == 0 else 1.8))
            dy = 0.06 if k == 1 else (-0.08 if k == 13 else (0.20 if val > 0 else -0.22))
            ax_p.annotate(f"Lag {k} ({val:+.2f})", xy=(k, val), xytext=(k + dx, val + dy), ha="center", fontsize=8.5, fontweight="bold", color="#922b21", arrowprops={"arrowstyle": "->", "color": "#d62728", "lw": 0.95})
    ax_p.set(xlim=(-1, lags + 1.5), ylim=(-0.72, 1.18), xlabel="Độ trễ (Lag — tháng)", ylabel="Hệ số PACF")
    ax_p.set_xticks(range(0, lags + 1, 2))
    ax_p.legend(loc="upper right", frameon=True, fontsize=9)
    ax_p.grid(True, ls=":", alpha=0.55)
    fig.suptitle(f"Phân tích ACF & PACF của chuỗi AirPassengers ({lags} lags, độ tin cậy 95%)", fontsize=13.5, fontweight="bold", y=0.995)
    finalize_figure(fig, save_path, show)
