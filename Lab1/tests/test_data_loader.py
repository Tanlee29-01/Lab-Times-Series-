"""Khung unit test cho src/data_loader.py (BT1 bước 1: nạp & chuẩn hóa AirPassengers)."""

from pathlib import Path


def test_load_airpassengers_shape_and_columns() -> None:
    """Kiểm tra nạp CSV AirPassengers trả về đủ 144 dòng, đúng cột '#Passengers' và không NaN.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi load_airpassengers() và assert số dòng, cột, isna.")


def test_load_airpassengers_datetime_index() -> None:
    """Kiểm tra trục thời gian là DatetimeIndex tăng dần, tần suất 'MS' (1949-01 đến 1960-12).

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Assert DatetimeIndex tăng dần, freq='MS' và mốc đầu/cuối.")


def test_load_airpassengers_returns_independent_copy() -> None:
    """Kiểm tra việc thay đổi DataFrame trả về không làm ảnh hưởng lần nạp tiếp theo.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Mutate df lần 1 và kiểm tra lần nạp 2 giữ nguyên giá trị.")


def test_plot_raw_overview_saves_png(tmp_path: Path) -> None:
    """Kiểm tra hàm plot_raw_overview lưu được ảnh PNG hợp lệ và không mutate df gốc.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để lưu ảnh kiểm thử.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi plot_raw_overview() vào tmp_path và kiểm tra tệp PNG.")
