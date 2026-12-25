"""Module trực quan hóa chuỗi thời gian: Line, Rolling, Seasonal & Heatmap (BT5)."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import FIG_DPI, WINDOW


def _resolve_series(df: pd.DataFrame) -> pd.Series:
    """Trích chuỗi giá trị theo thời gian từ df sạch mà không làm đổi df gốc.

    - Input:
        + df (pd.DataFrame): DataFrame chuỗi thời gian sạch (DatetimeIndex hoặc cột ngày/giá trị).
    - Output:
        + pd.Series: Chuỗi số đã sắp xếp theo thời gian trên bản sao (không mutate df).
    """
    data = df.copy()
    if isinstance(data.index, pd.DatetimeIndex):
        series = data.iloc[:, 0] if data.shape[1] == 1 else data["Passengers"]
        idx = data.index
    else:
        date_col = "Month" if "Month" in data.columns else data.columns[0]
        value_col = "Passengers" if "Passengers" in data.columns else data.columns[1]
        idx = pd.to_datetime(data[date_col])
        series = data[value_col]
    out = pd.Series(pd.to_numeric(series, errors="coerce").to_numpy(), index=idx)
    return out.sort_index()


def _finalize_plot(fig: plt.Figure, save_path: Path | None, show: bool) -> None:
    """Căn chỉnh bố cục, lưu ảnh đúng FIG_DPI (nếu có) và đóng figure khi show=False.

    - Input:
        + fig (plt.Figure): Đối tượng biểu đồ cần xuất.
        + save_path (Path | None): Đường dẫn tệp PNG đầu ra; bỏ qua nếu là None.
        + show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.
    - Output:
        + None: Tự tạo thư mục cha nếu cần, lưu PNG với dpi=FIG_DPI và giải phóng bộ nhớ.
    """
    fig.tight_layout()
    if save_path is not None:
        out_path = Path(save_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=FIG_DPI, bbox_inches="tight")
    if show:
        plt.show()
    else:
        plt.close(fig)


def plot_line_and_rolling(
    df: pd.DataFrame,
    window: int = WINDOW,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ line chart toàn bộ chuỗi kèm Rolling Mean và Rolling Std (04_line_rolling.png).

    - Input:
        + df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        + window (int): Kích thước cửa sổ trượt theo tháng (mặc định WINDOW=12).
        + save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        + show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.
    - Output:
        + None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    series = _resolve_series(df)
    rolling_mean = series.rolling(window=window).mean()
    rolling_std = series.rolling(window=window).std()

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(series.index, series.values, label="Passengers", linewidth=1.8)
    ax.plot(rolling_mean.index, rolling_mean.values, label=f"Rolling Mean ({window})", linewidth=2)
    ax.plot(rolling_std.index, rolling_std.values, label=f"Rolling Std ({window})", linestyle="--")
    ax.set_title("AirPassengers: Line Plot with Rolling Mean & Std")
    ax.set_xlabel("Date")
    ax.set_ylabel("Passengers")
    ax.legend()
    ax.grid(True, alpha=0.3)
    _finalize_plot(fig, save_path, show)


def plot_seasonal(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ mùa vụ theo 12 tháng qua từng năm (05_seasonal_plot.png).

    - Input:
        + df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        + save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        + show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.
    - Output:
        + None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    series = _resolve_series(df)
    frame = pd.DataFrame({"year": series.index.year, "month": series.index.month, "value": series.values})

    fig, ax = plt.subplots(figsize=(12, 6))
    for year, grp in frame.groupby("year"):
        grp_sorted = grp.sort_values("month")
        ax.plot(grp_sorted["month"], grp_sorted["value"], marker="o", markersize=3, label=str(year))

    ax.set_title("Seasonal Plot by Year (AirPassengers)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Passengers")
    ax.set_xticks(range(1, 13))
    ax.legend(title="Year", bbox_to_anchor=(1.02, 1), loc="upper left")
    ax.grid(True, alpha=0.3)
    _finalize_plot(fig, save_path, show)


def plot_seasonality_heatmap(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ heatmap seasonality theo ma trận tháng x năm (06_seasonality_heatmap.png).

    - Input:
        + df (pd.DataFrame): DataFrame chuỗi thời gian sạch (không bị thay đổi).
        + save_path (Path | None): Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        + show (bool): Hiển thị biểu đồ nếu True; đóng figure nếu False.
    - Output:
        + None: Lưu biểu đồ vào save_path (nếu có) với dpi=FIG_DPI.
    """
    series = _resolve_series(df)
    frame = pd.DataFrame({"month": series.index.month, "year": series.index.year, "value": series.values})
    pivot = frame.pivot_table(index="month", columns="year", values="value", aggfunc="mean")

    fig, ax = plt.subplots(figsize=(12, 6))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlGnBu", linewidths=0.3, ax=ax)
    ax.set_title("Seasonality Heatmap (Month x Year)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Month")
    _finalize_plot(fig, save_path, show)