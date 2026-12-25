"""Khung module kiểm tra & xử lý chất lượng dữ liệu: Missing values và Outliers (BT4)."""

from pathlib import Path

import pandas as pd

from src.config import CLEAN_PATH, SEED, WINDOW, Z_THRESHOLD


def simulate_missing(df: pd.DataFrame, seed: int = SEED) -> pd.DataFrame:
    """Tạo bản sao DataFrame và gán giả lập NaN gồm cả điểm đơn lẻ lẫn đoạn liên tiếp.

    Args:
        df (pd.DataFrame): DataFrame AirPassengers gốc (không bị thay đổi).
        seed (int): Hạt giống ngẫu nhiên đảm bảo tính tái lập (mặc định SEED=42).

    Returns:
        pd.DataFrame: Bản sao DataFrame chứa các vị trí NaN giả lập.
    """
    raise NotImplementedError("TODO: Sao chép df và gán NaN giả lập theo seed cố định.")


def fill_missing_ffill(df_missing: pd.DataFrame) -> pd.DataFrame:
    """Xử lý dữ liệu thiếu bằng phương pháp Forward-fill (ffill), bảo toàn trục thời gian.

    Args:
        df_missing (pd.DataFrame): DataFrame chứa giá trị NaN cần điền.

    Returns:
        pd.DataFrame: Bản sao DataFrame đã điền NaN bằng ffill (không dùng dropna/mean).
    """
    raise NotImplementedError("TODO: Điền NaN trên df_missing.copy() bằng ffill.")


def fill_missing_interpolation(df_missing: pd.DataFrame) -> pd.DataFrame:
    """Xử lý dữ liệu thiếu bằng nội suy tuyến tính (linear interpolation) để giữ xu hướng.

    Args:
        df_missing (pd.DataFrame): DataFrame chứa giá trị NaN cần nội suy.

    Returns:
        pd.DataFrame: Bản sao DataFrame sạch sau nội suy tuyến tính.
    """
    raise NotImplementedError("TODO: Nội suy tuyến tính trên df_missing.copy().")


def detect_outliers(
    df: pd.DataFrame,
    window: int = WINDOW,
    z_threshold: float = Z_THRESHOLD,
) -> dict[str, pd.Series]:
    """Phát hiện điểm ngoại lai kết hợp cả Rolling mean/variance, Z-score và IQR.

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch cần kiểm tra outliers.
        window (int): Kích thước cửa sổ trượt theo tháng (mặc định WINDOW=12).
        z_threshold (float): Ngưỡng |Z-score| xác định ngoại lai (mặc định Z_THRESHOLD=3.0).

    Returns:
        dict[str, pd.Series]: Từ điển ánh xạ tên phương pháp ('rolling', 'zscore', 'iqr')
            sang Series boolean đánh dấu vị trí outlier.
    """
    raise NotImplementedError("TODO: Tính cờ outlier theo Rolling, Z-score và IQR.")


def plot_missing_comparison(
    df_raw: pd.DataFrame,
    df_missing: pd.DataFrame,
    df_filled: pd.DataFrame,
    method_name: str,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ so sánh chuỗi trước và sau khi xử lý missing values (02 / 02b).

    Args:
        df_raw (pd.DataFrame): Chuỗi gốc trước khi tạo NaN để đối chiếu.
        df_missing (pd.DataFrame): Chuỗi có NaN giả lập.
        df_filled (pd.DataFrame): Chuỗi sau khi xử lý bằng ffill hoặc linear interpolation.
        method_name (str): Tên phương pháp hiển thị trên tiêu đề và chú giải.
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ biểu đồ đối chiếu missing trước và sau xử lý.")


def plot_outliers_detection(
    df: pd.DataFrame,
    outliers: dict[str, pd.Series],
    window: int = WINDOW,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ 3 tầng trực quan hóa kết quả phát hiện outliers (03_outliers_detection.png).

    Args:
        df (pd.DataFrame): DataFrame chuỗi thời gian sạch.
        outliers (dict[str, pd.Series]): Kết quả cờ outlier từ detect_outliers().
        window (int): Kích thước cửa sổ trượt dùng vẽ Rolling mean/std.
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    raise NotImplementedError("TODO: Vẽ biểu đồ phát hiện outliers 03_outliers_detection.png.")


def save_clean_data(df_clean: pd.DataFrame, path: Path = CLEAN_PATH) -> Path:
    """Lưu chuỗi AirPassengers đã làm sạch ra tệp CSV tại data/processed/.

    Args:
        df_clean (pd.DataFrame): DataFrame sạch sau linear interpolation.
        path (Path): Đường dẫn tệp CSV đích (mặc định CLEAN_PATH).

    Returns:
        Path: Đường dẫn tệp CSV đã được ghi xuống đĩa.
    """
    raise NotImplementedError("TODO: Tạo thư mục cha nếu cần và xuất df_clean ra CSV.")
