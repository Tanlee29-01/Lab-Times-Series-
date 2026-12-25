"""Khung unit test cho src/data_quality.py (BT4: missing values & outliers)."""


def test_simulate_missing_no_mutate_and_reproducible() -> None:
    """Kiểm tra giả lập NaN không mutate df gốc, có cả điểm lẻ & đoạn liên tiếp, tái lập theo SEED.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi simulate_missing() hai lần với SEED=42 và kiểm tra.")


def test_fill_missing_ffill_and_interpolation() -> None:
    """Kiểm tra ffill và linear interpolation giữ đủ 144 dòng, hết NaN và không dùng dropna/mean.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: So sánh fill_missing_ffill() và fill_missing_interpolation().")


def test_detect_outliers_methods_and_no_mutate() -> None:
    """Kiểm tra detect_outliers kết hợp đủ Rolling, Z-score, IQR và không mutate df gốc.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi detect_outliers() và kiểm tra đủ 3 phương pháp.")
