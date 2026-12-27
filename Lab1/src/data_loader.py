"""Module nạp dữ liệu và khám phá sơ bộ AirPassengers (BT1 - bước 1)."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from src.config import DATE_COL, FIG_DPI, RAW_PATH, TARGET_COL


def load_airpassengers(path: Path = RAW_PATH) -> pd.DataFrame:
    """Nạp dữ liệu AirPassengers từ CSV, ép kiểu Month sang DatetimeIndex tần suất tháng (MS).

    Args:
        path (Path): Đường dẫn tệp CSV đầu vào (mặc định RAW_PATH từ src/config.py).

    Returns:
        pd.DataFrame: Bản sao DataFrame có DatetimeIndex tăng dần ('MS') và cột '#Passengers'.
    """
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp dữ liệu tại: {csv_path}")

    df = pd.read_csv(csv_path)
    if DATE_COL not in df.columns or TARGET_COL not in df.columns:
        raise ValueError(f"Tệp CSV bắt buộc chứa hai cột '{DATE_COL}' và '{TARGET_COL}'.")

    try:
        df[DATE_COL] = pd.to_datetime(df[DATE_COL], format="%Y-%m")
    except ValueError:
        df[DATE_COL] = pd.to_datetime(df[DATE_COL])

    df = df.sort_values(DATE_COL).set_index(DATE_COL)[[TARGET_COL]].asfreq("MS")
    df.index.name = DATE_COL
    return df.copy()


def inspect_raw_data(df: pd.DataFrame) -> None:
    """In thông tin khám phá sơ bộ của chuỗi gốc (head, info, khoảng thời gian) ra stdout.

    Args:
        df (pd.DataFrame): DataFrame AirPassengers đã chuẩn hóa DatetimeIndex.

    Returns:
        None: Chỉ in kết quả chẩn đoán ra màn hình console.
    """
    data = df.copy()
    print("=== KHÁM PHÁ SƠ BỘ CHUỖI AIRPASSENGERS (DATA LOADER) ===")
    print(
        f"Kích thước: {data.shape} | Khoảng thời gian: "
        f"{data.index.min():%Y-%m-%d} -> {data.index.max():%Y-%m-%d} | Freq: {data.index.freqstr}"
    )
    print("\n5 dòng đầu (head):")
    print(data.head())
    print("\nThông tin cấu trúc (info):")
    data.info()
    print("\nKiểm tra giá trị thiếu (isna().sum()):")
    print(data.isna().sum())
    print("\nThống kê mô tả cơ bản (describe):")
    print(data.describe().T)


def plot_raw_overview(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ đường tổng quan chuỗi AirPassengers gốc (01_raw_overview.png).

    Args:
        df (pd.DataFrame): DataFrame AirPassengers cần trực quan hóa (không bị thay đổi).
        save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show (bool): Hiển thị biểu đồ nếu True; đóng figure sau khi vẽ nếu False.

    Returns:
        None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    series = df.copy()[TARGET_COL]
    mean_val = float(series.mean())
    std_val = float(series.std(ddof=1))
    min_date, min_val = series.idxmin(), float(series.min())
    max_date, max_val = series.idxmax(), float(series.max())

    fig, ax = plt.subplots(figsize=(13, 5.4))
    ax.plot(series.index, series.values, color="#1f5a99", lw=2.0, label=f"Số hành khách ({TARGET_COL})")
    ax.fill_between(series.index, series.values, color="#1f5a99", alpha=0.08)
    ax.axhline(mean_val, color="#7f8c8d", ls="--", lw=1.3, label=f"Trung bình toàn chuỗi ({mean_val:.2f})")
    ax.scatter([min_date], [min_val], color="#e67e22", s=65, zorder=5, edgecolor="black", label=f"Min: {min_val:.0f} ({min_date:%Y-%m})")
    ax.scatter([max_date], [max_val], color="#c0392b", s=65, zorder=5, edgecolor="black", label=f"Max: {max_val:.0f} ({max_date:%Y-%m})")

    ax.annotate(
        f"Min: {min_val:.0f}\n({min_date:%Y-%m})",
        xy=(min_date, min_val),
        xytext=(min_date + pd.DateOffset(months=8), min_val - 22),
        arrowprops={"arrowstyle": "->", "color": "#d35400", "lw": 1.1},
        fontsize=9,
        fontweight="bold",
        color="#a04000",
    )
    ax.annotate(
        f"Max: {max_val:.0f}\n({max_date:%Y-%m})",
        xy=(max_date, max_val),
        xytext=(max_date - pd.DateOffset(months=22), max_val - 40),
        arrowprops={"arrowstyle": "->", "color": "#c0392b", "lw": 1.1},
        fontsize=9,
        fontweight="bold",
        color="#922b21",
    )

    ax.set_title("Tổng quan chuỗi thời gian AirPassengers (Dữ liệu gốc, 1949–1960)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Thời gian (Năm)")
    ax.set_ylabel("Số hành khách (#Passengers — nghìn lượt)")
    ax.set_ylim(50, 680)
    ax.legend(loc="upper left", frameon=True)
    ax.grid(True, ls=":", alpha=0.55)
    ax.text(
        0.985,
        0.05,
        f"Số quan sát: {len(series)} tháng (Freq: {series.index.freqstr})\n"
        f"Missing: {int(series.isna().sum())} | Mean = {mean_val:.2f} | Std = {std_val:.2f}",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=9,
        bbox={"boxstyle": "round,pad=0.4", "facecolor": "white", "alpha": 0.92, "edgecolor": "#cccccc"},
    )

    fig.tight_layout()
    if save_path is not None:
        out_path = Path(save_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=FIG_DPI, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close(fig)
