"""Entry point điều phối toàn bộ pipeline EDA & Diagnostics Lab 1 theo thứ tự CRISP-DM."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from src.autocorrelation import (
    compute_acf_pacf,
    compute_white_noise_exceed_pct,
    generate_white_noise,
    plot_acf_comparison,
    plot_acf_pacf,
    plot_white_noise_acf,
)
from src.config import (
    CLEAN_PATH,
    FIG_DIR,
    LAGS,
    PERIOD,
    RAW_PATH,
    SEED,
    TARGET_COL,
    WINDOW,
    WN_SIZE,
    Z_THRESHOLD,
    ensure_directories,
)
from src.data_loader import inspect_raw_data, load_airpassengers, plot_raw_overview
from src.data_quality import (
    detect_outliers,
    fill_missing_ffill,
    fill_missing_interpolation,
    plot_missing_comparison,
    plot_outliers_detection,
    save_clean_data,
    simulate_missing,
)
from src.decomposition import decompose_series, plot_decomposition, summarize_residual
from src.visualization import (
    plot_line_and_rolling,
    plot_seasonal,
    plot_seasonality_heatmap,
)

EXPECTED_FIGURES: tuple[str, ...] = (
    "01_raw_overview.png",
    "02_missing_vs_ffill.png",
    "02b_missing_vs_interpolation.png",
    "03_outliers_detection.png",
    "04_line_rolling.png",
    "05_seasonal_plot.png",
    "06_seasonality_heatmap.png",
    "07_decomposition.png",
    "08_acf_pacf_airpassengers.png",
    "09_acf_white_noise.png",
    "10_acf_comparison.png",
)


def run_pipeline(
    raw_path: Path = RAW_PATH,
    clean_path: Path = CLEAN_PATH,
    fig_dir: Path = FIG_DIR,
    show: bool = False,
) -> dict[str, object]:
    """Chạy trọn pipeline Lab 1 theo thứ tự CRISP-DM và in tóm tắt chỉ số chính ra stdout.

    Args:
        raw_path (Path): Đường dẫn tệp CSV gốc AirPassengers (mặc định RAW_PATH).
        clean_path (Path): Đường dẫn lưu CSV sạch sau BT4 (mặc định CLEAN_PATH).
        fig_dir (Path): Thư mục lưu toàn bộ 11 biểu đồ PNG (mặc định FIG_DIR).
        show (bool): Hiển thị biểu đồ tương tác nếu True; mặc định False (headless).

    Returns:
        dict[str, object]: Từ điển tóm tắt gồm đường dẫn CSV sạch, danh sách ảnh PNG,
            số lượng missing/outliers, thống kê residual và tỉ lệ lag White Noise vượt 95% CI.
    """
    ensure_directories()
    out_fig_dir = Path(fig_dir)
    out_fig_dir.mkdir(parents=True, exist_ok=True)

    # 1. Nạp & khám phá sơ bộ dữ liệu gốc (BT1 - bước 1)
    df_raw = load_airpassengers(raw_path)
    inspect_raw_data(df_raw)
    plot_raw_overview(df_raw, save_path=out_fig_dir / "01_raw_overview.png", show=show)

    # 2. Kiểm tra & xử lý chất lượng dữ liệu: Missing values & Outliers (BT4)
    df_missing = simulate_missing(df_raw, seed=SEED)
    missing_count = int(df_missing[TARGET_COL].isna().sum())
    print("\n=== BƯỚC 2: CHẤT LƯỢNG DỮ LIỆU (BT4) ===")
    print(f"Missing giả lập (seed={SEED}): isna().sum() = {missing_count}")

    df_ffill = fill_missing_ffill(df_missing)
    df_clean = fill_missing_interpolation(df_missing)
    plot_missing_comparison(
        df_raw, df_missing, df_ffill, "Forward-fill",
        save_path=out_fig_dir / "02_missing_vs_ffill.png", show=show,
    )
    plot_missing_comparison(
        df_raw, df_missing, df_clean, "Linear Interpolation",
        save_path=out_fig_dir / "02b_missing_vs_interpolation.png", show=show,
    )

    outliers = detect_outliers(df_clean, window=WINDOW, z_threshold=Z_THRESHOLD)
    outlier_counts = {name: int(mask.sum()) for name, mask in outliers.items()}
    print(f"Số outliers phát hiện theo phương pháp: {outlier_counts}")
    for name, mask in outliers.items():
        dates = [dt.strftime("%Y-%m") for dt in df_clean.index[mask]]
        print(f"  - {name}: {dates if dates else 'Không phát hiện'}")

    plot_outliers_detection(
        df_clean, outliers, window=WINDOW,
        save_path=out_fig_dir / "03_outliers_detection.png", show=show,
    )
    saved_csv = save_clean_data(df_clean, path=clean_path)

    # 3. Trực quan hóa chuỗi thời gian (BT5)
    plot_line_and_rolling(df_clean, window=WINDOW, save_path=out_fig_dir / "04_line_rolling.png", show=show)
    plot_seasonal(df_clean, save_path=out_fig_dir / "05_seasonal_plot.png", show=show)
    plot_seasonality_heatmap(df_clean, save_path=out_fig_dir / "06_seasonality_heatmap.png", show=show)

    # 4. Phân rã chuỗi thời gian Classical Multiplicative (BT3)
    decomp_result = decompose_series(df_clean, model="multiplicative", period=PERIOD)
    resid_stats = summarize_residual(decomp_result)
    print("\n=== BƯỚC 4: PHÂN RÃ CHUỖI THỜI GIAN (BT3) ===")
    print(
        f"Residual (multiplicative, period={PERIOD}): count={int(resid_stats['count'])}, "
        f"mean={resid_stats['mean']:.4f}, std={resid_stats['std']:.4f}, "
        f"min={resid_stats['min']:.4f}, max={resid_stats['max']:.4f}"
    )
    plot_decomposition(decomp_result, save_path=out_fig_dir / "07_decomposition.png", show=show)

    # 5. Tự tương quan ACF/PACF (BT1) & Kiểm tra White Noise (BT2)
    clean_series = df_clean[TARGET_COL]
    acf_vals, pacf_vals = compute_acf_pacf(clean_series, lags=LAGS)
    plot_acf_pacf(
        clean_series, lags=LAGS,
        save_path=out_fig_dir / "08_acf_pacf_airpassengers.png", show=show,
    )

    wn = generate_white_noise(size=WN_SIZE, seed=SEED)
    wn_exceed_pct = compute_white_noise_exceed_pct(wn, lags=LAGS)
    plot_white_noise_acf(
        wn, lags=LAGS, save_path=out_fig_dir / "09_acf_white_noise.png", show=show,
    )
    plot_acf_comparison(
        clean_series, wn, lags=LAGS,
        save_path=out_fig_dir / "10_acf_comparison.png", show=show,
    )
    print("\n=== BƯỚC 5: ACF/PACF (BT1) & WHITE NOISE (BT2) ===")
    print(
        f"AirPassengers (lags={LAGS}): ACF(1)={acf_vals[1]:.4f}, ACF(12)={acf_vals[12]:.4f}, "
        f"PACF(1)={pacf_vals[1]:.4f}, PACF(13)={pacf_vals[13]:.4f}"
    )
    print(f"White Noise (n={WN_SIZE}, seed={SEED}): % lags vượt 95% CI = {wn_exceed_pct:.2f}%")
    print(f"\nHoàn tất pipeline Lab 1 -> CSV sạch: {saved_csv} | 11 PNG tại: {out_fig_dir}")

    return {
        "clean_path": saved_csv,
        "figures": [out_fig_dir / name for name in EXPECTED_FIGURES],
        "missing_count": missing_count,
        "outlier_counts": outlier_counts,
        "resid_stats": resid_stats,
        "wn_exceed_pct": wn_exceed_pct,
    }


def main() -> None:
    """Hàm thực thi chính khi gọi `python main.py` từ dòng lệnh.

    Args:
        None.

    Returns:
        None: Chạy trọn pipeline Lab 1 với cấu hình mặc định trong src/config.py.
    """
    run_pipeline()


if __name__ == "__main__":
    main()
