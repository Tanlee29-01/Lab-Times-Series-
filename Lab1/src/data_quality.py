"""Module kiểm tra & xử lý chất lượng dữ liệu: Missing values và Outliers (BT4)."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.config import CLEAN_PATH, FIG_DPI, SEED, TARGET_COL, WINDOW, Z_THRESHOLD


def _finalize_fig(fig: plt.Figure, save_path: Path | None, show: bool) -> None:
    """Lưu figure đúng FIG_DPI (nếu có) và đóng figure khi show=False.

    Args: fig (plt.Figure); save_path (Path | None); show (bool).
    Returns: None — ghi ảnh PNG ra đĩa nếu save_path khác None.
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


def _longest_nan_block(mask: pd.Series) -> tuple[int, int]:
    """Tìm cặp chỉ số (start, end) của đoạn NaN liên tiếp dài nhất.

    Args: mask (pd.Series) — chuỗi boolean đánh dấu vị trí NaN.
    Returns: tuple[int, int] — chỉ số bắt đầu và kết thúc (bao gồm).
    """
    idx = np.flatnonzero(mask.to_numpy(dtype=bool))
    if len(idx) == 0:
        return (0, 0)
    longest = max(np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1), key=len)
    return int(longest[0]), int(longest[-1])


def simulate_missing(df: pd.DataFrame, seed: int = SEED) -> pd.DataFrame:
    """Tạo bản sao DataFrame và gán NaN giả lập (5 điểm lẻ + 1 đoạn 4 tháng liên tiếp).

    Args: df (pd.DataFrame) gốc không bị mutate; seed (int, mặc định SEED=42).
    Returns: pd.DataFrame — bản sao chứa các vị trí NaN giả lập.
    """
    out = df.copy()
    out[TARGET_COL] = out[TARGET_COL].astype(float)
    n, rng = len(out), np.random.default_rng(seed)
    if n >= 15:
        b0 = int(rng.integers(n // 4, max(n // 4 + 1, (3 * n) // 4 - 4)))
        banned = set(range(max(0, b0 - 1), min(n, b0 + 5))) | {0, n - 1}
        singles: list[int] = []
        for pos in rng.permutation([i for i in range(n) if i not in banned]):
            if all(abs(int(pos) - s) > 1 for s in singles):
                singles.append(int(pos))
            if len(singles) == 5:
                break
        positions = sorted(set(range(b0, b0 + 4)) | set(singles))
    else:
        positions = [max(1, n // 3), min(n - 2, n // 3 + 1)] if n >= 4 else []
    out.iloc[positions, out.columns.get_loc(TARGET_COL)] = np.nan
    return out


def fill_missing_ffill(df_missing: pd.DataFrame) -> pd.DataFrame:
    """Điền NaN bằng Forward-fill (ffill), bảo toàn trục thời gian (không dropna/mean).

    Args: df_missing (pd.DataFrame) — DataFrame chứa giá trị NaN cần bù khuyết.
    Returns: pd.DataFrame — bản sao sạch sau khi áp dụng ffill (fallback bfill ở biên).
    """
    out = df_missing.copy()
    out[TARGET_COL] = out[TARGET_COL].astype(float).ffill().bfill()
    return out


def fill_missing_interpolation(df_missing: pd.DataFrame) -> pd.DataFrame:
    """Điền NaN bằng nội suy tuyến tính (linear interpolation) để giữ xu hướng.

    Args: df_missing (pd.DataFrame) — DataFrame chứa giá trị NaN cần nội suy.
    Returns: pd.DataFrame — bản sao sạch sau linear interpolation (fallback biên).
    """
    out = df_missing.copy()
    out[TARGET_COL] = out[TARGET_COL].astype(float).interpolate(method="linear").bfill().ffill()
    return out


def detect_outliers(
    df: pd.DataFrame, window: int = WINDOW, z_threshold: float = Z_THRESHOLD
) -> dict[str, pd.Series]:
    """Phát hiện ngoại lai kết hợp Rolling mean/variance, Z-score và IQR.

    Args: df (pd.DataFrame); window (int=WINDOW); z_threshold (float=Z_THRESHOLD).
    Returns: dict[str, pd.Series] — cờ bool cho 'rolling', 'zscore', 'iqr'.
    """
    s = df.copy()[TARGET_COL].astype(float)
    r_mean = s.rolling(window=window, center=True, min_periods=3).mean()
    r_std = np.sqrt(s.rolling(window=window, center=True, min_periods=3).var())
    m_roll = ((s - r_mean).abs() > 2.5 * r_std).fillna(False).astype(bool)
    std_v = float(s.std())
    z = (s - s.mean()) / std_v if std_v > 0 else pd.Series(0.0, index=s.index)
    m_z = (z.abs() > z_threshold).fillna(False).astype(bool)
    q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
    iqr = q3 - q1
    m_iqr = ((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).fillna(False).astype(bool)
    return {"rolling": m_roll, "zscore": m_z, "iqr": m_iqr}


def plot_missing_comparison(
    df_raw: pd.DataFrame, df_missing: pd.DataFrame, df_filled: pd.DataFrame,
    method_name: str, save_path: Path | None = None, show: bool = False,
) -> None:
    """Vẽ biểu đồ 2 tầng đối chứng trước và sau xử lý missing values (02 / 02b).

    Args: df_raw, df_missing, df_filled (pd.DataFrame); method_name (str); save_path; show.
    Returns: None — lưu biểu đồ PNG (nếu có save_path) với dpi=FIG_DPI.
    """
    raw_s, miss_s = df_raw[TARGET_COL].copy(), df_missing[TARGET_COL].copy()
    fill_s = df_filled[TARGET_COL].copy()
    nan_mask = miss_s.isna()
    nan_dt = miss_s.index[nan_mask]
    err = fill_s.loc[nan_dt] - raw_s.loc[nan_dt]
    mae = float(err.abs().mean()) if len(nan_dt) else 0.0
    rmse = float(np.sqrt((err**2).mean())) if len(nan_dt) else 0.0
    col = "#27ae60" if "interp" in method_name.lower() else "#e67e22"
    b0, b1 = _longest_nan_block(nan_mask)
    sl = slice(max(0, b0 - 6), min(len(miss_s), b1 + 7))

    fig, axes = plt.subplots(2, 1, figsize=(12, 7.6), gridspec_kw={"height_ratios": [1.2, 1]})
    for ax, idx, rs, ms, fs, st in [
        (axes[0], raw_s.index, raw_s, miss_s, fill_s, ("-", "--")),
        (axes[1], raw_s.index[sl], raw_s.iloc[sl], miss_s.iloc[sl], fill_s.iloc[sl], ("o-", "s--")),
    ]:
        ax.plot(idx, rs, color="#95a5a6", lw=1.2, ls=":", label="Gốc (Ground Truth)")
        ax.plot(idx, fs, st[1], color=col, lw=1.8, label=f"Sau xử lý: {method_name}")
        ax.plot(idx, ms, st[0], color="#2c3e50", lw=1.6, label="Trước xử lý: có NaN")
        ax.set_ylabel(TARGET_COL)
        ax.grid(True, alpha=0.3)
    axes[0].scatter(nan_dt, fill_s.loc[nan_dt], color=col, s=48, zorder=5, label=f"Đã điền ({len(nan_dt)})")
    axes[0].set_title(f"So sánh NaN vs {method_name} (MAE={mae:.2f}, RMSE={rmse:.2f})", fontweight="bold")
    if b1 >= b0 and nan_mask.iloc[b0]:
        axes[1].axvspan(miss_s.index[b0], miss_s.index[b1], color="#e74c3c", alpha=0.12, label="Đoạn thiếu liên tiếp")
    axes[1].set_title(f"Phóng to đoạn thiếu liên tiếp — {method_name}", fontweight="bold")
    axes[1].set_xlabel("Thời gian (Tháng)")
    for ax in axes:
        ax.legend(loc="upper left")
    _finalize_fig(fig, save_path, show)


def plot_outliers_detection(
    df: pd.DataFrame, outliers: dict[str, pd.Series], window: int = WINDOW,
    save_path: Path | None = None, show: bool = False,
) -> None:
    """Vẽ biểu đồ 3 tầng trực quan hóa phát hiện outliers (03_outliers_detection.png).

    Args: df (pd.DataFrame); outliers (dict[str, pd.Series]); window (int); save_path; show.
    Returns: None — lưu biểu đồ PNG (nếu có save_path) với dpi=FIG_DPI.
    """
    s = df.copy()[TARGET_COL].astype(float)
    r_mean = s.rolling(window=window, center=True, min_periods=3).mean()
    r_std = np.sqrt(s.rolling(window=window, center=True, min_periods=3).var())
    m_v, s_v = float(s.mean()), float(s.std())
    q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
    iqr_lo, iqr_hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    fig, axes = plt.subplots(3, 1, figsize=(12, 9.5), sharex=True)
    axes[0].plot(r_mean.index, r_mean, color="#2980b9", ls="--", lw=1.4, label=f"Rolling Mean ({window})")
    axes[0].fill_between(s.index, r_mean - 2.5 * r_std, r_mean + 2.5 * r_std, color="#3498db", alpha=0.18, label="Mean ± 2.5×Std")
    axes[1].axhline(m_v, color="#7f8c8d", ls="-.", lw=1.1, label=f"Mean ({m_v:.1f})")
    axes[1].axhline(m_v + Z_THRESHOLD * s_v, color="#e67e22", ls="--", lw=1.4, label=f"Z = +{Z_THRESHOLD:.0f}")
    axes[1].axhline(max(m_v - Z_THRESHOLD * s_v, 0.0), color="#e67e22", ls=":", lw=1.4, label=f"Z = -{Z_THRESHOLD:.0f}")
    axes[2].axhline(iqr_hi, color="#8e44ad", ls="--", lw=1.4, label=f"IQR Upper ({iqr_hi:.1f})")
    axes[2].axhline(max(iqr_lo, 0.0), color="#8e44ad", ls=":", lw=1.4, label=f"IQR Lower ({iqr_lo:.1f})")
    cfg = [
        ("rolling", "#e74c3c", "o", f"1. Rolling Mean/Var (window={window}, ±2.5×Std)"),
        ("zscore", "#e67e22", "X", f"2. Global Z-score (|Z| > {Z_THRESHOLD:.1f})"),
        ("iqr", "#9b59b6", "D", "3. Global IQR (1.5 × IQR)"),
    ]
    for ax, (key, color, marker, title) in zip(axes, cfg):
        mask = outliers[key].astype(bool)
        ax.plot(s.index, s, color="#34495e", lw=1.4, label=TARGET_COL)
        ax.scatter(s.index[mask], s[mask], color=color, s=75, marker=marker, zorder=5, edgecolor="black", label=f"Outliers ({int(mask.sum())})")
        ax.set_title(title, fontweight="bold")
        ax.set_ylabel(TARGET_COL)
        ax.legend(loc="upper left")
        ax.grid(True, alpha=0.3)
    axes[2].set_xlabel("Thời gian (Năm)")
    _finalize_fig(fig, save_path, show)


def save_clean_data(df_clean: pd.DataFrame, path: Path = CLEAN_PATH) -> Path:
    """Lưu chuỗi AirPassengers đã làm sạch ra tệp CSV tại data/processed/.

    Args: df_clean (pd.DataFrame) sạch; path (Path, mặc định CLEAN_PATH).
    Returns: Path — đường dẫn tệp CSV đã được ghi xuống đĩa.
    """
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df_clean.copy().to_csv(out_path, index=True)
    return out_path
