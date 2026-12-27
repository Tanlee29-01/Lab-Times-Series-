"""Unit test cho src/autocorrelation.py (BT1 ACF/PACF 40 lags & BT2 White Noise)."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.autocorrelation import (
    compute_white_noise_exceed_pct,
    generate_white_noise,
    plot_acf_comparison,
    plot_white_noise_acf,
)
from src.config import LAGS, SEED, TARGET_COL, WN_SIZE


def test_compute_acf_pacf_length_and_values() -> None:
    """Kiểm tra ACF/PACF tính đủ 40 lags (41 giá trị gồm lag 0) và phản ánh tự tương quan mạnh.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi compute_acf_pacf() với LAGS=40 và kiểm tra giá trị.")


def test_generate_white_noise_size_and_reproducibility() -> None:
    """Kiểm tra sinh đúng 1000 điểm White Noise N(0, 1) và tái lập hoàn toàn với seed=42.

    Args:
        None.

    Returns:
        None.
    """
    wn_first = generate_white_noise(size=WN_SIZE, seed=SEED)
    wn_second = generate_white_noise(size=WN_SIZE, seed=SEED)

    assert isinstance(wn_first, np.ndarray)
    assert wn_first.ndim == 1
    assert len(wn_first) == WN_SIZE
    assert np.array_equal(wn_first, wn_second), "White Noise phải tái lập tuyệt đối khi cố định seed=42."
    assert abs(float(wn_first.mean())) < 0.1
    assert 0.85 < float(wn_first.std(ddof=1)) < 1.15


def test_white_noise_acf_within_95_confidence_interval() -> None:
    """Kiểm tra phần lớn các lag (1..40) của White Noise nằm trong dải tin cậy 95%.

    Args:
        None.

    Returns:
        None.
    """
    wn = generate_white_noise(size=WN_SIZE, seed=SEED)
    exceed_pct = compute_white_noise_exceed_pct(wn, lags=LAGS)

    assert 0.0 <= exceed_pct <= 10.0, f"Tỉ lệ lag vượt 95% CI bất thường: {exceed_pct:.2f}%."
    assert abs(exceed_pct - 2.5) < 1e-9


def test_white_noise_plots_save_png_and_no_mutate(tmp_path: Path) -> None:
    """Kiểm tra plot_white_noise_acf và plot_acf_comparison lưu PNG hợp lệ và không mutate input.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    dates = pd.date_range("1949-01-01", periods=60, freq="MS")
    t = np.arange(60, dtype=float)
    series = pd.Series(100.0 + 2.0 * t + 15.0 * np.sin(2.0 * np.pi * t / 12.0), index=dates, name=TARGET_COL)
    series_snapshot = series.copy()

    wn = generate_white_noise(size=WN_SIZE, seed=SEED)
    wn_snapshot = wn.copy()

    fig09 = tmp_path / "09_acf_white_noise.png"
    fig10 = tmp_path / "10_acf_comparison.png"
    plot_white_noise_acf(wn, lags=LAGS, save_path=fig09, show=False)
    plot_acf_comparison(series, wn, lags=LAGS, save_path=fig10, show=False)

    assert fig09.exists() and fig09.stat().st_size > 0
    assert fig10.exists() and fig10.stat().st_size > 0
    assert series.equals(series_snapshot), "plot_acf_comparison không được mutate series gốc."
    assert np.array_equal(wn, wn_snapshot), "Các hàm vẽ không được mutate mảng White Noise."
