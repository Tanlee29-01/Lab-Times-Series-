"""Unit test cho src/data_loader.py (BT1 bước 1: nạp & chuẩn hóa AirPassengers)."""

from pathlib import Path

import pandas as pd

from src.config import DATE_COL, RAW_PATH, TARGET_COL
from src.data_loader import inspect_raw_data, load_airpassengers, plot_raw_overview


def test_load_airpassengers_shape_and_columns() -> None:
    """Kiểm tra nạp CSV AirPassengers trả về đủ 144 dòng, đúng cột '#Passengers' và không NaN.

    Args:
        None.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)

    assert isinstance(df, pd.DataFrame)
    assert df.shape == (144, 1)
    assert list(df.columns) == [TARGET_COL]
    assert int(df[TARGET_COL].isna().sum()) == 0
    assert int((df[TARGET_COL] <= 0).sum()) == 0


def test_load_airpassengers_datetime_index() -> None:
    """Kiểm tra trục thời gian là DatetimeIndex tăng dần, tần suất 'MS' (1949-01 đến 1960-12).

    Args:
        None.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)

    assert isinstance(df.index, pd.DatetimeIndex)
    assert df.index.name == DATE_COL
    assert df.index.is_monotonic_increasing
    assert df.index.freqstr == "MS"
    assert int(df.index.duplicated().sum()) == 0
    assert df.index.min() == pd.Timestamp("1949-01-01")
    assert df.index.max() == pd.Timestamp("1960-12-01")


def test_load_airpassengers_returns_independent_copy() -> None:
    """Kiểm tra việc thay đổi DataFrame trả về không làm ảnh hưởng lần nạp tiếp theo.

    Args:
        None.

    Returns:
        None.
    """
    df_first = load_airpassengers(RAW_PATH)
    original_first_val = float(df_first.iloc[0, 0])
    df_first.iloc[0, 0] = -9999

    df_second = load_airpassengers(RAW_PATH)

    assert float(df_second.iloc[0, 0]) == original_first_val
    assert not df_first.equals(df_second)


def test_plot_raw_overview_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_raw_overview lưu được ảnh PNG hợp lệ và không mutate df gốc.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)
    snapshot = df.copy()
    out_file = tmp_path / "01_raw_overview.png"

    plot_raw_overview(df, save_path=out_file, show=False)

    assert out_file.exists() and out_file.stat().st_size > 0
    assert df.equals(snapshot), "plot_raw_overview không được mutate DataFrame gốc."


def test_inspect_raw_data_prints_summary_and_no_mutate(capsys) -> None:
    """Kiểm tra inspect_raw_data in đủ thông tin kiểm tra sơ bộ mà không mutate df.

    Args:
        capsys: Fixture pytest dùng để thu nhận nội dung in ra stdout.

    Returns:
        None.
    """
    df = load_airpassengers(RAW_PATH)
    snapshot = df.copy()

    inspect_raw_data(df)
    captured = capsys.readouterr().out

    assert "1949-01-01" in captured and "1960-12-01" in captured
    assert TARGET_COL in captured
    assert df.equals(snapshot), "inspect_raw_data không được mutate DataFrame gốc."
