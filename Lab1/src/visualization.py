"""Module trực quan hóa chuỗi thời gian: Line, Rolling, Seasonal & Heatmap (BT5)."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.config import DATE_COL, FIG_DPI, TARGET_COL, WINDOW


def _resolve_series(df: pd.DataFrame) -> pd.Series:
    """Trích chuỗi giá trị theo thời gian từ df sạch mà không làm đổi df gốc.

    Args:
        df: DataFrame chuỗi thời gian sạch (DatetimeIndex hoặc cột ngày/giá trị).

    Returns:
        Chuỗi số đã sắp xếp theo thời gian trên bản sao (không mutate df).
    """
    data = df.copy()
    value_candidates = [TARGET_COL, "Passengers"]
    date_candidates = [DATE_COL, "Month"]

    if isinstance(data.index, pd.DatetimeIndex):
        value_col = next((c for c in value_candidates if c in data.columns), None)
        if value_col is not None:
            series = data[value_col]
        elif data.shape[1] == 1:
            series = data.iloc[:, 0]
        else:
            raise KeyError(
                f"Không tìm thấy cột {TARGET_COL!r} (hoặc fallback 'Passengers') trong df."
            )
        idx = data.index
    else:
        date_col = next((c for c in date_candidates if c in data.columns), None)
        if date_col is None:
            date_col = data.columns[0]
        value_col = next((c for c in value_candidates if c in data.columns), None)
        if value_col is None:
            if data.shape[1] >= 2:
                value_col = data.columns[1]
            else:
                raise KeyError(
                    f"Không tìm thấy cột {TARGET_COL!r} (hoặc fallback 'Passengers') trong df."
                )
        idx = pd.to_datetime(data[date_col])
        series = data[value_col]

    out = pd.Series(pd.to_numeric(series, errors="coerce").to_numpy(), index=idx)
    return out.sort_index()


def _finalize_plot(fig: plt.Figure, save_path: Path | None, show: bool) -> None:
    """Căn chỉnh bố cục, lưu ảnh đúng FIG_DPI (nếu có) và đóng figure khi show=False.

    Args:
        fig: Đối tượng biểu đồ cần xuất.
        save_path: Đường dẫn tệp PNG đầu ra; bỏ qua nếu là None.
        show: Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None.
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
    """Vẽ line chart chuỗi gốc + Rolling Mean và subplot Rolling Std (04_line_rolling.png).

    Args:
        df: DataFrame chuỗi thời gian sạch (không bị thay đổi).
        window: Kích thước cửa sổ trượt theo tháng (mặc định WINDOW=12).
        save_path: Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show: Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None.
    """
    series = _resolve_series(df)
    rolling_mean = series.rolling(window=window).mean()
    rolling_std = series.rolling(window=window).std()

    fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=(12, 7), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})
    ax_top.plot(series.index, series.values, label=TARGET_COL, linewidth=1.8)
    ax_top.plot(rolling_mean.index, rolling_mean.values, label=f"Rolling Mean ({window})", linewidth=2)
    ax_top.set_title("AirPassengers: Line Plot with Rolling Mean & Std")
    ax_top.set_ylabel(TARGET_COL)
    ax_top.legend()
    ax_top.grid(True, alpha=0.3)

    ax_bot.plot(rolling_std.index, rolling_std.values, label=f"Rolling Std ({window})", linestyle="--", color="tab:orange")
    ax_bot.set_xlabel("Date")
    ax_bot.set_ylabel("Rolling Std")
    ax_bot.legend()
    ax_bot.grid(True, alpha=0.3)
    _finalize_plot(fig, save_path, show)


def plot_seasonal(
    df: pd.DataFrame,
    save_path: Path | None = None,
    show: bool = False,
) -> None:
    """Vẽ biểu đồ mùa vụ theo 12 tháng qua từng năm (05_seasonal_plot.png).

    Args:
        df: DataFrame chuỗi thời gian sạch (không bị thay đổi).
        save_path: Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show: Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None.
    """
    series = _resolve_series(df)
    frame = pd.DataFrame({"year": series.index.year, "month": series.index.month, "value": series.values})

    fig, ax = plt.subplots(figsize=(12, 6))
    for year, grp in frame.groupby("year"):
        grp_sorted = grp.sort_values("month")
        ax.plot(grp_sorted["month"], grp_sorted["value"], marker="o", markersize=3, label=str(year))

    ax.set_title("Seasonal Plot by Year (AirPassengers)")
    ax.set_xlabel("Month")
    ax.set_ylabel(TARGET_COL)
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

    Args:
        df: DataFrame chuỗi thời gian sạch (không bị thay đổi).
        save_path: Đường dẫn lưu tệp PNG; bỏ qua nếu là None.
        show: Hiển thị biểu đồ nếu True; đóng figure nếu False.

    Returns:
        None.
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