"""Module phân tích ACF/PACF (BT1 bước 2-3) và kiểm tra White Noise (BT2)."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src._acf_helpers import (
    calc_acf_and_exceed,
    calc_acf_pacf_arrays,
    draw_acf_panel,
    draw_bt1_acf_pacf,
    extract_values,
    finalize_figure,
)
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
    return calc_acf_pacf_arrays(extract_values(series), lags)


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
    draw_bt1_acf_pacf(extract_values(series), lags, save_path, show)


def generate_white_noise(size: int = WN_SIZE, seed: int = SEED) -> np.ndarray:
    """Sinh chuỗi nhiễu trắng White Noise phân phối chuẩn N(0, 1) tái lập theo seed.

    Args:
        size (int): Số điểm cần sinh (mặc định WN_SIZE=1000).
        seed (int): Hạt giống ngẫu nhiên cố định (mặc định SEED=42).

    Returns:
        np.ndarray: Mảng 1 chiều chứa chuỗi White Noise độ dài size.
    """
    if size <= 0:
        raise ValueError("Tham số size phải lớn hơn 0.")
    np.random.seed(seed)
    return np.random.normal(loc=0.0, scale=1.0, size=size)


def compute_white_noise_exceed_pct(wn: np.ndarray, lags: int = LAGS) -> float:
    """Tính tỉ lệ phần trăm các lag (1..lags) của White Noise vượt ngưỡng tin cậy 95%.

    Args:
        wn (np.ndarray): Chuỗi White Noise đầu vào.
        lags (int): Số độ trễ cần kiểm tra (mặc định LAGS=40).

    Returns:
        float: Tỉ lệ phần trăm (%) số lag có |ACF| > 1.96 / sqrt(len(wn)).
    """
    _, _, exceed_lags = calc_acf_and_exceed(extract_values(wn), lags)
    return float(len(exceed_lags) / lags * 100.0)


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
    values = extract_values(wn)
    fig, (ax_wave, ax_acf) = plt.subplots(2, 1, figsize=(12, 7.6))
    ax_wave.plot(values, color="#1f77b4", lw=0.85, label="White Noise N(0, 1)")
    ax_wave.axhline(0.0, color="#d62728", ls="--", lw=1.1, label="Mean lý thuyết (0)")
    ax_wave.axhline(1.96, color="#7f7f7f", ls=":", lw=1.0, label="Ngưỡng ±1.96σ")
    ax_wave.axhline(-1.96, color="#7f7f7f", ls=":", lw=1.0)
    ax_wave.set(title=f"Chuỗi Gaussian White Noise N(0, 1) — {len(values)} điểm", xlabel="Chỉ số quan sát (t)", ylabel="Giá trị")
    ax_wave.grid(True, alpha=0.3)
    ax_wave.legend(loc="upper right", frameon=True, ncol=3)

    ci_preview = 1.96 / np.sqrt(len(values))
    acf_vals, _, exceed_lags = draw_acf_panel(
        ax_acf, values, lags, f"ACF của White Noise (lags={lags}, 95% CI = ±{ci_preview:.4f})",
        f"Ngưỡng 95% CI (±{ci_preview:.4f})", highlight_exceed=True,
    )
    for k in exceed_lags:
        offset_y = -0.11 if acf_vals[k] < 0 else 0.08
        ax_acf.annotate(
            f"Lag {k}: {acf_vals[k]:.4f}", xy=(k, acf_vals[k]),
            xytext=(min(k + 1.5, lags - 6), acf_vals[k] + offset_y),
            arrowprops={"arrowstyle": "->", "color": "#d62728", "lw": 1.0},
            fontsize=9, color="#d62728", fontweight="bold",
        )
    ax_acf.set_ylim(-0.28, 1.08)
    ax_acf.grid(True, alpha=0.3)
    finalize_figure(fig, save_path, show)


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
    ap_vals, wn_vals = extract_values(series), extract_values(wn)
    fig, (ax_wn, ax_ap) = plt.subplots(1, 2, figsize=(14, 5.6), sharey=True)
    wn_ci, ap_ci = 1.96 / np.sqrt(len(wn_vals)), 1.96 / np.sqrt(len(ap_vals))
    wn_acf, _, wn_ex = draw_acf_panel(
        ax_wn, wn_vals, lags, f"ACF White Noise N(0,1) (n={len(wn_vals)})",
        f"95% CI (±{wn_ci:.4f})", highlight_exceed=True,
    )
    ap_acf, _, ap_ex = draw_acf_panel(
        ax_ap, ap_vals, lags, f"ACF AirPassengers (n={len(ap_vals)}, 1949–1960)",
        f"95% CI WN (±{ap_ci:.4f})", highlight_exceed=False,
    )
    max_lag = int(np.argmax(np.abs(wn_acf[1:])) + 1)
    box = {"boxstyle": "round,pad=0.35", "facecolor": "white", "alpha": 0.92, "edgecolor": "#cccccc"}
    ax_wn.text(0.03, 0.82, f"Vượt 95% CI: {len(wn_ex)}/{lags} ({len(wn_ex) / lags * 100:.2f}%)\nMax |ACF| (lag ≥ 1): {abs(wn_acf[max_lag]):.4f} (lag {max_lag})", transform=ax_wn.transAxes, fontsize=9, bbox=box)
    for pk in (12, 24, 36):
        if pk <= lags:
            ax_ap.scatter([pk], [ap_acf[pk]], color="#ff7f0e", s=45, zorder=5)
            ax_ap.annotate(f"Lag {pk}\n({ap_acf[pk]:.2f})", xy=(pk, ap_acf[pk]), xytext=(pk - 2.2, ap_acf[pk] + 0.08), fontsize=8.5, color="#b25000", fontweight="bold")
    ax_ap.text(0.03, 0.05, f"Vượt 95% CI (WN): {len(ap_ex)}/{lags} ({len(ap_ex) / lags * 100:.2f}%)\nACF(1)={ap_acf[1]:.4f} | ACF({lags})={ap_acf[lags]:.4f}", transform=ax_ap.transAxes, fontsize=9, bbox=box)
    for ax in (ax_wn, ax_ap):
        ax.set_ylim(-0.30, 1.08)
        ax.grid(True, alpha=0.3)
    ax_ap.tick_params(labelleft=True)
    fig.suptitle(f"So sánh trực quan ACF: White Noise vs. AirPassengers (Cùng thang trục tung, lags={lags})", fontsize=13, fontweight="bold", y=1.02)
    finalize_figure(fig, save_path, show)
