"""Smoke test end-to-end cho pipeline Lab 1 (main.py -> CSV sạch & 11 biểu đồ PNG)."""

from pathlib import Path

import pandas as pd

from main import EXPECTED_FIGURES, run_pipeline
from src.config import RAW_PATH, TARGET_COL


def test_pipeline_generates_clean_csv_and_all_figures(tmp_path: Path) -> None:
    """Kiểm tra chạy trọn pipeline sinh ra airpassengers_clean.csv sạch và đủ 11 biểu đồ PNG.

    Args:
        tmp_path (Path): Thư mục tạm do pytest cung cấp để kiểm thử đầu ra độc lập.

    Returns:
        None.
    """
    clean_csv = tmp_path / "processed" / "airpassengers_clean.csv"
    fig_dir = tmp_path / "figures"

    summary = run_pipeline(
        raw_path=RAW_PATH,
        clean_path=clean_csv,
        fig_dir=fig_dir,
        show=False,
    )

    assert clean_csv.exists() and clean_csv.stat().st_size > 0
    df_clean = pd.read_csv(clean_csv, index_col=0, parse_dates=True)
    assert len(df_clean) == 144
    assert TARGET_COL in df_clean.columns
    assert int(df_clean[TARGET_COL].isna().sum()) == 0

    for filename in EXPECTED_FIGURES:
        img_path = fig_dir / filename
        assert img_path.exists(), f"Thiếu biểu đồ đầu ra: {filename}"
        assert img_path.stat().st_size > 0, f"Biểu đồ đầu ra bị rỗng: {filename}"

    assert len(summary["figures"]) == 11
    assert 0.0 <= float(summary["wn_exceed_pct"]) <= 10.0
    assert summary["resid_stats"]["count"] == 132.0
