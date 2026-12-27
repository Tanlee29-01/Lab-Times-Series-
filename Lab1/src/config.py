"""Cấu hình đường dẫn và hằng số tập trung cho pipeline Lab 1 (AirPassengers)."""

from pathlib import Path

BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_URL: str = (
    "https://raw.githubusercontent.com/jbrownlee/Datasets/master/AirPassengers.csv"
)
RAW_PATH: Path = BASE_DIR / "data" / "raw" / "AirPassengers.csv"
CLEAN_PATH: Path = BASE_DIR / "data" / "processed" / "airpassengers_clean.csv"
FIG_DIR: Path = BASE_DIR / "output" / "figures"
REPORT_PATH: Path = BASE_DIR / "output" / "report.md"

DATE_COL: str = "Month"
TARGET_COL: str = "#Passengers"

SEED: int = 42
LAGS: int = 40
WINDOW: int = 12
PERIOD: int = 12
WN_SIZE: int = 1000
Z_THRESHOLD: float = 3.0
FIG_DPI: int = 150


def ensure_directories() -> None:
    """Đảm bảo các thư mục đầu ra (data/processed, output/figures) tồn tại trước khi chạy pipeline.

    Args:
        None.

    Returns:
        None: Tạo thư mục nếu chưa tồn tại (tác dụng phụ trên hệ thống tệp).
    """
    for directory in (RAW_PATH.parent, CLEAN_PATH.parent, FIG_DIR, REPORT_PATH.parent):
        directory.mkdir(parents=True, exist_ok=True)
