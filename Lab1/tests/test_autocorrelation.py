"""Khung unit test cho src/autocorrelation.py (BT1 ACF/PACF 40 lags & BT2 White Noise)."""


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
    raise NotImplementedError("TODO: Gọi generate_white_noise() hai lần với SEED=42 và kiểm tra.")


def test_white_noise_acf_within_95_confidence_interval() -> None:
    """Kiểm tra phần lớn các lag (1..40) của White Noise nằm trong dải tin cậy 95%.

    Args:
        None.

    Returns:
        None.
    """
    raise NotImplementedError("TODO: Gọi compute_white_noise_exceed_pct() và kiểm tra tỉ lệ nhỏ.")
