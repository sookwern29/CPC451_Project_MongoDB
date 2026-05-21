#!/usr/bin/env python3
"""
visualize.py – Generate PNG charts for all 4 queries + performance comparison
==============================================================================
Run AFTER:
  python run_queries.py --mode standalone
  python run_queries.py --mode docker

Usage:
  python visualize.py

Output: charts/ folder with 6 PNG files ready to paste into the report.
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")          # no GUI needed – just saves files
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

# ── Config ────────────────────────────────────────────────────────────────────
OUT_DIR        = "charts"
SA_FILE        = "results_standalone.json"
DK_FILE        = "results_docker.json"
PALETTE_SA     = "#2E86AB"      # standalone colour (blue)
PALETTE_DK     = "#E84855"      # docker colour    (red)
PALETTE_ACCENT = "#3BB273"      # accent / third colour
BG_COLOUR      = "#F8F9FA"
GRID_COLOUR    = "#DEE2E6"
# ─────────────────────────────────────────────────────────────────────────────


def load(path: str) -> dict:
    if not os.path.exists(path):
        print(f"[ERR] {path} not found. Run run_queries.py first.")
        sys.exit(1)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(fig, name: str) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"[OK]  Saved → {path}")


def base_fig(w=10, h=5):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor(BG_COLOUR)
    ax.set_facecolor(BG_COLOUR)
    ax.grid(axis="x", color=GRID_COLOUR, linewidth=0.8, zorder=0)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(labelsize=9)
    return fig, ax


# ══════════════════════════════════════════════════════════════════════════════
#  Q1 – Top Revenue Product Categories
# ══════════════════════════════════════════════════════════════════════════════

def chart_q1(data: dict) -> None:
    rows     = data["Q1"]["results"]
    labels   = [f'{r["sub_category"]}\n({r["category"]})' for r in rows]
    revenue  = [r["total_revenue"]     for r in rows]
    margin   = [r["avg_profit_margin"] for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.patch.set_facecolor(BG_COLOUR)
    fig.suptitle("Q1 – Top 10 Revenue Product Categories",
                 fontsize=12, fontweight="bold", y=1.01)

    y = np.arange(len(labels))
    for ax in (ax1, ax2):
        ax.set_facecolor(BG_COLOUR)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.grid(axis="x", color=GRID_COLOUR, linewidth=0.8, zorder=0)

    # Left: total revenue
    ax1.barh(y, revenue, color=PALETTE_SA, zorder=3)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=8)
    ax1.invert_yaxis()
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1_000_000:.1f}M"))
    ax1.set_xlabel("Total Revenue (USD)", fontsize=9)
    ax1.set_title("Total Revenue by Sub-Category", fontsize=10)
    for i, v in enumerate(revenue):
        ax1.text(v + max(revenue)*0.01, i, f"${v/1e6:.2f}M", va="center", fontsize=8)

    # Right: avg profit margin (colour-coded high=green, low=red)
    colours = [PALETTE_ACCENT if m >= 50 else PALETTE_DK if m < 30 else "#6BAED6"
               for m in margin]
    ax2.barh(y, margin, color=colours, zorder=3)
    ax2.set_yticks(y)
    ax2.set_yticklabels(labels, fontsize=8)
    ax2.invert_yaxis()
    ax2.set_xlabel("Avg Profit Margin (%)", fontsize=9)
    ax2.set_title("Avg Profit Margin by Sub-Category", fontsize=10)
    for i, v in enumerate(margin):
        ax2.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=8)

    plt.tight_layout()
    save(fig, "q1_top_revenue_categories.png")


# ══════════════════════════════════════════════════════════════════════════════
#  Q2 – Most Profitable Countries
# ══════════════════════════════════════════════════════════════════════════════

def chart_q2(data: dict) -> None:
    rows    = data["Q2"]["results"]
    labels  = [r["country"]          for r in rows]
    profit  = [r["total_profit"]      for r in rows]
    revenue = [r["total_revenue"]     for r in rows]
    margin  = [r["avg_profit_margin"] for r in rows]

    fig, ax = base_fig(w=11, h=6)
    y     = np.arange(len(labels))
    h_bar = 0.38

    ax.barh(y + h_bar/2, revenue, height=h_bar, color=PALETTE_SA,
            label="Total Revenue (USD)", zorder=3)
    ax.barh(y - h_bar/2, profit,  height=h_bar, color=PALETTE_ACCENT,
            label="Total Profit (USD)",  zorder=3)

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1_000_000:.1f}M"))
    ax.set_xlabel("Amount (USD)", fontsize=9)
    ax.set_title("Q2 – Top 10 Most Profitable Countries",
                 fontsize=12, fontweight="bold", pad=12)
    ax.legend(fontsize=9, loc="lower right")

    # profit margin as annotation
    for i, (rev, pro, mar) in enumerate(zip(revenue, profit, margin)):
        ax.text(rev + max(revenue)*0.005, i + h_bar/2,
                f"${rev/1e6:.2f}M", va="center", fontsize=7.5)
        ax.text(pro + max(revenue)*0.005, i - h_bar/2,
                f"${pro/1e6:.2f}M  ({mar:.1f}%)", va="center", fontsize=7.5)

    save(fig, "q2_most_profitable_countries.png")


# ══════════════════════════════════════════════════════════════════════════════
#  Q3 – Monthly Revenue Trend
# ══════════════════════════════════════════════════════════════════════════════

def chart_q3(data: dict) -> None:
    rows    = data["Q3"]["results"]
    labels  = [f'{r["year"]}-{str(r["month"]).zfill(2)}' for r in rows]
    revenue = [r["total_revenue"]   for r in rows]
    orders  = [r["total_orders"]    for r in rows]
    wknd    = [r["weekend_orders"]  for r in rows]
    wkdy    = [r["weekday_orders"]  for r in rows]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    fig.patch.set_facecolor(BG_COLOUR)
    fig.suptitle("Q3 – Monthly Revenue Trend Analysis",
                 fontsize=12, fontweight="bold")

    x = np.arange(len(labels))

    for ax in (ax1, ax2):
        ax.set_facecolor(BG_COLOUR)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color=GRID_COLOUR, linewidth=0.8, zorder=0)

    # Top panel: revenue line + area
    ax1.fill_between(x, revenue, alpha=0.15, color=PALETTE_SA)
    ax1.plot(x, revenue, color=PALETTE_SA, linewidth=2, marker="o",
             markersize=4, zorder=3, label="Total Revenue")
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1_000_000:.1f}M"))
    ax1.set_ylabel("Total Revenue (USD)", fontsize=9)
    ax1.legend(fontsize=9)

    # Bottom panel: stacked bar weekend vs weekday orders
    ax2.bar(x, wkdy, color=PALETTE_SA,     label="Weekday Orders", zorder=3)
    ax2.bar(x, wknd, bottom=wkdy, color=PALETTE_DK,
            label="Weekend Orders", zorder=3)
    ax2.set_ylabel("Order Count", fontsize=9)
    ax2.legend(fontsize=9)

    step = max(1, len(labels) // 15)
    ax2.set_xticks(x[::step])
    ax2.set_xticklabels(labels[::step], rotation=45, ha="right", fontsize=8)

    plt.tight_layout()
    save(fig, "q3_monthly_revenue_trend.png")


# ══════════════════════════════════════════════════════════════════════════════
#  Q4 – Payment Method Revenue
# ══════════════════════════════════════════════════════════════════════════════

def chart_q4(data: dict) -> None:
    rows     = data["Q4"]["results"]
    methods  = [r["payment_method"]  for r in rows]
    revenue  = [r["total_revenue"]   for r in rows]
    success  = [r["success_rate"]    for r in rows]
    discount = [r["avg_discount"]    for r in rows]

    x     = np.arange(len(methods))
    width = 0.35

    fig, ax1 = plt.subplots(figsize=(12, 5.5))
    fig.patch.set_facecolor(BG_COLOUR)
    ax1.set_facecolor(BG_COLOUR)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", color=GRID_COLOUR, linewidth=0.8, zorder=0)

    bars = ax1.bar(x - width/2, revenue, width, color=PALETTE_SA,
                   label="Total Revenue (USD)", zorder=3)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1_000_000:.1f}M"))
    ax1.set_ylabel("Total Revenue (USD)", fontsize=9, color=PALETTE_SA)
    ax1.set_ylim(0, max(revenue) * 1.25)

    ax2 = ax1.twinx()
    ax2.set_facecolor(BG_COLOUR)
    ax2.spines[["top", "left"]].set_visible(False)
    ax2.bar(x + width/2, success, width, color=PALETTE_ACCENT,
            label="Payment Success Rate (%)", zorder=3)
    ax2.set_ylabel("Payment Success Rate (%)", fontsize=9, color=PALETTE_ACCENT)
    ax2.set_ylim(0, max(success) * 1.3)

    ax1.set_xticks(x)
    ax1.set_xticklabels(methods, fontsize=9, rotation=15, ha="right")
    ax1.set_title("Q4 – Payment Method Revenue & Success Rate Analysis",
                  fontsize=12, fontweight="bold", pad=12)

    # avg discount as text annotation
    for i, (d, rev) in enumerate(zip(discount, revenue)):
        ax1.text(i - width/2, rev + max(revenue)*0.01,
                 f"disc: {d:.1f}%", ha="center", fontsize=7.5, color="#555")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, fontsize=9, loc="upper right")

    save(fig, "q4_payment_method_revenue.png")


# ══════════════════════════════════════════════════════════════════════════════
#  Performance Comparison
# ══════════════════════════════════════════════════════════════════════════════

def chart_performance(sa: dict, dk: dict) -> None:
    q_ids  = list(sa.keys())
    sa_ms  = [sa[q]["elapsed_ms"] for q in q_ids]
    dk_ms  = [dk[q]["elapsed_ms"] for q in q_ids]
    labels = [sa[q]["name"] for q in q_ids]
    # shorten labels for chart
    labels = [l.replace(" Analysis", "").replace(" Behaviour", "") for l in labels]

    x     = np.arange(len(q_ids))
    width = 0.35

    fig, ax = base_fig(w=11, h=5.5)
    ax.grid(axis="y", color=GRID_COLOUR, linewidth=0.8, zorder=0)
    ax.grid(axis="x", visible=False)

    b1 = ax.bar(x - width/2, sa_ms, width, color=PALETTE_SA,
                label="Stand-alone (ms)", zorder=3)
    b2 = ax.bar(x + width/2, dk_ms, width, color=PALETTE_DK,
                label="Docker (ms)",      zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{q}\n{l}" for q, l in zip(q_ids, labels)],
                       fontsize=9)
    ax.set_ylabel("Execution Time (ms)", fontsize=9)
    ax.set_title("Performance Comparison – Stand-alone vs Docker",
                 fontsize=12, fontweight="bold", pad=12)
    ax.legend(fontsize=10)

    for rect in list(b1) + list(b2):
        h = rect.get_height()
        ax.text(rect.get_x() + rect.get_width()/2, h + max(sa_ms+dk_ms)*0.01,
                f"{h:.0f}ms", ha="center", fontsize=8)

    save(fig, "performance_comparison.png")


# ══════════════════════════════════════════════════════════════════════════════
#  Summary Dashboard (all 4 query timings in one figure)
# ══════════════════════════════════════════════════════════════════════════════

def chart_dashboard(sa: dict, dk: dict) -> None:
    """4-panel mini dashboard showing key metric from each query."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.patch.set_facecolor(BG_COLOUR)
    fig.suptitle("E-Commerce Analytics Dashboard – MongoDB Query Results",
                 fontsize=13, fontweight="bold", y=1.01)

    # --- Q1: Top Revenue Categories ---
    rows1   = sa["Q1"]["results"][:7]
    ax      = axes[0, 0]
    ax.set_facecolor(BG_COLOUR)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", color=GRID_COLOUR)
    cats    = [r["sub_category"]  for r in rows1]
    revs    = [r["total_revenue"] for r in rows1]
    ax.barh(cats, revs, color=PALETTE_SA, zorder=3)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1e6:.1f}M"))
    ax.set_title("Q1 – Top Revenue Categories", fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=8)

    # --- Q2: Most Profitable Countries ---
    rows2   = sa["Q2"]["results"][:7]
    ax      = axes[0, 1]
    ax.set_facecolor(BG_COLOUR)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="x", color=GRID_COLOUR)
    countries = [r["country"]      for r in rows2]
    profits   = [r["total_profit"] for r in rows2]
    ax.barh(countries, profits, color=PALETTE_ACCENT, zorder=3)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1e6:.1f}M"))
    ax.set_title("Q2 – Most Profitable Countries", fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=8)

    # --- Q3: Monthly Revenue Trend (line) ---
    rows3   = sa["Q3"]["results"]
    ax      = axes[1, 0]
    ax.set_facecolor(BG_COLOUR)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=GRID_COLOUR)
    xlabels = [f'{r["year"]}-{str(r["month"]).zfill(2)}' for r in rows3]
    rev3    = [r["total_revenue"] for r in rows3]
    x3      = np.arange(len(xlabels))
    ax.fill_between(x3, rev3, alpha=0.15, color=PALETTE_SA)
    ax.plot(x3, rev3, color=PALETTE_SA, linewidth=1.5, marker="o", markersize=3)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1e6:.1f}M"))
    step = max(1, len(xlabels) // 8)
    ax.set_xticks(x3[::step])
    ax.set_xticklabels(xlabels[::step], rotation=45, ha="right", fontsize=7)
    ax.set_title("Q3 – Monthly Revenue Trend", fontsize=10, fontweight="bold")

    # --- Q4: Payment Method Revenue ---
    rows4   = sa["Q4"]["results"]
    ax      = axes[1, 1]
    ax.set_facecolor(BG_COLOUR)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=GRID_COLOUR)
    methods = [r["payment_method"] for r in rows4]
    rev4    = [r["total_revenue"]  for r in rows4]
    ax.bar(methods, rev4, color=PALETTE_SA, zorder=3)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda v, _: f"${v/1e6:.1f}M"))
    ax.set_title("Q4 – Revenue by Payment Method", fontsize=10, fontweight="bold")
    ax.tick_params(labelsize=8, axis="x", rotation=15)

    plt.tight_layout()
    save(fig, "dashboard.png")


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    print("[INFO] Loading results …")
    sa = load(SA_FILE)
    dk = load(DK_FILE)

    print("[INFO] Generating charts …\n")
    chart_q1(sa)
    chart_q2(sa)
    chart_q3(sa)
    chart_q4(sa)
    chart_performance(sa, dk)
    chart_dashboard(sa, dk)

    print(f"\n[DONE] All charts saved to  ./{OUT_DIR}/")
    print("       Files:")
    for f in sorted(os.listdir(OUT_DIR)):
        if f.endswith(".png"):
            print(f"         {OUT_DIR}/{f}")
    print("\n  Paste these PNG files directly into your Word report.")


if __name__ == "__main__":
    main()
