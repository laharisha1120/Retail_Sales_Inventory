"""Matplotlib charts (saved as PNG; optionally shown on screen)."""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt


def _finish(fig, path, show):
    fig.tight_layout()
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=130)
    if show:
        plt.show()
    plt.close(fig)


def monthly_sales_chart(monthly_df, path=None, show=False):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(monthly_df["month"], monthly_df["revenue"], color="#2a6f97")
    ax.bar_label(bars, fmt="%.0f", fontsize=8)
    ax.set_title("Monthly Revenue")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    _finish(fig, path, show)


def top_products_chart(top_df, path=None, show=False):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(top_df["name"][::-1], top_df["units_sold"][::-1], color="#e07a1f")
    ax.set_title("Top-Selling Products (units sold)")
    ax.set_xlabel("Units sold")
    _finish(fig, path, show)


def use_headless_backend():
    matplotlib.use("Agg")
