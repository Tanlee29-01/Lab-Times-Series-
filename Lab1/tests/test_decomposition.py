"""Unit test cho src/decomposition.py (BT3: Classical Multiplicative & STL)."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import PERIOD, TARGET_COL
from src.decomposition import decompose_series, plot_decomposition


def _make_sample_df(n_months: int = 48) -> pd.DataFrame:
    """Tạo DataFrame chuỗi thời gian nhân mẫu theo tháng để kiểm thử đơn vị.

    Args:
        n_months (int): Số tháng cần sinh (mặc định 48 tháng = 4 chu kỳ năm).

    Returns:
        pd.DataFrame: DataFrame có DatetimeIndex ('MS') và cột TARGET_COL dương.
    """
    dates = pd.date_range("1949-01-01", periods=n_months, freq="MS")
    t = np.arange(n_months, dtype=float)
    trend = 100.0 + 2.5 * t
    seasonal = 1.0 + 0.2 * np.sin(2.0 * np.pi * t / PERIOD)
    noise = 1.0 + 0.01 * np.cos(2.0 * np.pi * t / 7.0)
    return pd.DataFrame({TARGET_COL: trend * seasonal * noise}, index=dates)


def test_decompose_series_has_four_components() -> None:
    """Kiểm tra kết quả phân rã có đủ 4 thành phần Observed, Trend, Seasonal, Residual.

    Args:
        None.

    Returns:
        None.
    """
    df = _make_sample_df()
    result = decompose_series(df, model="multiplicative", period=PERIOD)

    for attr in ("observed", "trend", "seasonal", "resid"):
        assert hasattr(result, attr), f"Thiếu thành phần '{attr}'."
        assert len(getattr(result, attr)) == len(df)


def test_decompose_multiplicative_reconstruction() -> None:
    """Kiểm tra phép nhân Trend * Seasonal * Residual tái tạo chính xác Observed.

    Args:
        None.

    Returns:
        None.
    """
    df = _make_sample_df()
    result = decompose_series(df, model="multiplicative", period=PERIOD)
    valid = result.trend.notna() & result.seasonal.notna() & result.resid.notna()

    reconstructed = result.trend[valid] * result.seasonal[valid] * result.resid[valid]
    assert np.allclose(reconstructed.values, result.observed[valid].values, rtol=1e-9, atol=1e-9)


def test_decompose_seasonal_period_12() -> None:
    """Kiểm tra thành phần Seasonal lặp lại đúng chu kỳ 12 tháng (period=12).

    Args:
        None.

    Returns:
        None.
    """
    df = _make_sample_df()
    result = decompose_series(df, model="multiplicative", period=PERIOD)

    year_1 = result.seasonal.iloc[:PERIOD].values
    year_2 = result.seasonal.iloc[PERIOD : 2 * PERIOD].values
    assert np.allclose(year_1, year_2, rtol=1e-12, atol=1e-12)


def test_plot_decomposition_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_decomposition xuất được tệp ảnh PNG 4 thành phần hợp lệ.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    df = _make_sample_df()
    result = decompose_series(df, model="multiplicative", period=PERIOD)
    out_file = tmp_path / "07_decomposition.png"

    plot_decomposition(result, save_path=out_file, show=False)

    assert out_file.exists(), "Không tạo được tệp PNG đầu ra."
    assert out_file.stat().st_size > 0, "Tệp PNG đầu ra bị rỗng."
