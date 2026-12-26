"""Unit test cho src/data_quality.py (BT4: missing values & outliers)."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import DATE_COL, RAW_PATH, SEED, TARGET_COL, WINDOW, Z_THRESHOLD
from src.data_quality import (
    detect_outliers,
    fill_missing_ffill,
    fill_missing_interpolation,
    plot_missing_comparison,
    plot_outliers_detection,
    save_clean_data,
    simulate_missing,
)


def _load_raw_fixture() -> pd.DataFrame:
    """Nạp dữ liệu gốc AirPassengers độc lập phục vụ unit test BT4.

    Args:
        None.

    Returns:
        pd.DataFrame: DataFrame có DatetimeIndex tần suất 'MS' (144 dòng).
    """
    df = pd.read_csv(RAW_PATH)
    df[DATE_COL] = pd.to_datetime(df[DATE_COL], format="%Y-%m")
    return df.sort_values(DATE_COL).set_index(DATE_COL).asfreq("MS")


def _nan_run_lengths(mask: pd.Series) -> list[int]:
    """Tính độ dài từng đoạn NaN liên tiếp trong chuỗi boolean.

    Args:
        mask (pd.Series): Chuỗi boolean đánh dấu vị trí NaN.

    Returns:
        list[int]: Danh sách độ dài các đoạn True liên tiếp.
    """
    runs: list[int] = []
    cur = 0
    for val in mask.to_numpy(dtype=bool):
        if val:
            cur += 1
        elif cur > 0:
            runs.append(cur)
            cur = 0
    if cur > 0:
        runs.append(cur)
    return runs


def test_simulate_missing_no_mutate_and_reproducible() -> None:
    """Kiểm tra giả lập NaN không mutate df gốc, có cả điểm lẻ & đoạn liên tiếp, tái lập theo SEED.

    Args:
        None.

    Returns:
        None.
    """
    df_raw = _load_raw_fixture()
    snapshot = df_raw.copy()

    miss_a = simulate_missing(df_raw, seed=SEED)
    miss_b = simulate_missing(df_raw, seed=SEED)
    miss_other = simulate_missing(df_raw, seed=SEED + 1)

    assert df_raw.equals(snapshot), "simulate_missing không được mutate df gốc."
    assert miss_a.equals(miss_b), "Cùng SEED phải sinh đúng cùng mặt nạ NaN."
    assert not miss_a[TARGET_COL].isna().equals(miss_other[TARGET_COL].isna())
    assert len(miss_a) == len(df_raw) == 144

    runs = _nan_run_lengths(miss_a[TARGET_COL].isna())
    assert any(r == 1 for r in runs), "Phải có ít nhất 1 điểm NaN đơn lẻ."
    assert any(r >= 3 for r in runs), "Phải có ít nhất 1 đoạn NaN liên tiếp."


def test_fill_missing_ffill_and_interpolation() -> None:
    """Kiểm tra ffill và linear interpolation giữ đủ 144 dòng, hết NaN và không dùng dropna/mean.

    Args:
        None.

    Returns:
        None.
    """
    df_raw = _load_raw_fixture()
    df_missing = simulate_missing(df_raw, seed=SEED)
    snap_missing = df_missing.copy()
    nan_idx = df_missing.index[df_missing[TARGET_COL].isna()]
    global_mean = float(df_missing[TARGET_COL].mean())

    df_ffill = fill_missing_ffill(df_missing)
    df_interp = fill_missing_interpolation(df_missing)

    assert df_missing.equals(snap_missing), "Không được mutate df_missing."
    for filled in (df_ffill, df_interp):
        assert len(filled) == 144
        assert filled.index.equals(df_raw.index)
        assert int(filled[TARGET_COL].isna().sum()) == 0
        assert not np.allclose(filled.loc[nan_idx, TARGET_COL], global_mean)

    err_ffill = float((df_ffill.loc[nan_idx, TARGET_COL] - df_raw.loc[nan_idx, TARGET_COL]).abs().mean())
    err_interp = float((df_interp.loc[nan_idx, TARGET_COL] - df_raw.loc[nan_idx, TARGET_COL]).abs().mean())
    assert err_interp < err_ffill, "Linear interpolation phải có MAE tốt hơn ffill trên chuỗi có trend."


def test_detect_outliers_methods_and_no_mutate() -> None:
    """Kiểm tra detect_outliers kết hợp đủ Rolling, Z-score, IQR và không mutate df gốc.

    Args:
        None.

    Returns:
        None.
    """
    df_raw = _load_raw_fixture()
    df_spike = df_raw.copy()
    df_spike[TARGET_COL] = df_spike[TARGET_COL].astype(float)
    spike_dt = df_spike.index[60]
    df_spike.loc[spike_dt, TARGET_COL] += 300.0
    snapshot = df_spike.copy()

    result = detect_outliers(df_spike, window=WINDOW, z_threshold=Z_THRESHOLD)

    assert df_spike.equals(snapshot), "detect_outliers không được mutate df gốc."
    assert set(result.keys()) == {"rolling", "zscore", "iqr"}
    for name, mask in result.items():
        assert isinstance(mask, pd.Series), f"{name} phải trả về pd.Series."
        assert mask.dtype == bool, f"{name} phải có dtype bool."
        assert mask.index.equals(df_spike.index)
        assert not mask.isna().any()

    assert bool(result["rolling"].loc[spike_dt]), "Rolling phải phát hiện spike nhân tạo +300."


def test_plots_and_save_clean_data(tmp_path: Path) -> None:
    """Kiểm tra xuất biểu đồ 02/02b/03 và lưu tệp CSV sạch mà không mutate df gốc.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp.

    Returns:
        None.
    """
    df_raw = _load_raw_fixture()
    df_missing = simulate_missing(df_raw, seed=SEED)
    df_interp = fill_missing_interpolation(df_missing)
    outliers = detect_outliers(df_interp, window=WINDOW, z_threshold=Z_THRESHOLD)
    snap = df_interp.copy()

    p02 = tmp_path / "02_missing_vs_ffill.png"
    p02b = tmp_path / "02b_missing_vs_interpolation.png"
    p03 = tmp_path / "03_outliers_detection.png"
    csv_out = tmp_path / "airpassengers_clean.csv"

    plot_missing_comparison(df_raw, df_missing, fill_missing_ffill(df_missing), "Forward-fill", save_path=p02)
    plot_missing_comparison(df_raw, df_missing, df_interp, "Linear Interpolation", save_path=p02b)
    plot_outliers_detection(df_interp, outliers, window=WINDOW, save_path=p03)
    saved = save_clean_data(df_interp, path=csv_out)

    assert df_interp.equals(snap), "Các hàm vẽ và lưu không được mutate df."
    for img in (p02, p02b, p03):
        assert img.exists() and img.stat().st_size > 0
    assert saved == csv_out and csv_out.exists()
    reloaded = pd.read_csv(csv_out, index_col=0, parse_dates=True)
    assert len(reloaded) == 144 and int(reloaded[TARGET_COL].isna().sum()) == 0
