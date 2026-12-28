"""Cấu hình dùng chung cho pytest (chuyển Matplotlib sang backend headless Agg)."""

import matplotlib

matplotlib.use("Agg")
