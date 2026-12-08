import textwrap
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "mockups"
EDA_TABLES = ROOT / "03_eda" / "tables"
ML_TABLES = ROOT / "05_powerbi" / "ml_tables"
READY_TABLES = ROOT / "05_powerbi" / "tables_ready"

C_SIDEBAR = "#0D5C4B"
C_SIDEBAR_BTN = "#146C5A"
C_SIDEBAR_SEL = "#1E293B"
C_MINT_TXT = "#5EEAD4"
C_CANVAS = "#E6E9EC"
C_CARD = "#FFFFFF"
C_BORDER = "#D8DEE4"
C_TEAL = "#00A88F"
C_CORAL = "#E85D75"
C_SLATE = "#2D3436"
C_MUTED = "#64748B"
C_AMBER = "#F59E0B"
C_BLUE = "#2563EB"

PAGES = [
    "01 | Executive Summary",
    "02 | Logistics & Delays",
    "03 | Commercial & Macro",
    "04 | Seller Funnel",
    "05 | Customer & NLP AI",
    "06 | Delay Risk & Action Plan",
]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "text.parse_math": False,
})


def new_page(active_idx: int):
    # 16:9 canvas: 12.8 x 7.2 inches = 1280 x 720 logical coordinates
    fig = plt.figure(figsize=(12.8, 7.2), dpi=150, facecolor=C_CANVAS)
    bg = fig.add_axes([0, 0, 1, 1], frameon=False)
    bg.set_xlim(0, 1280)
    bg.set_ylim(0, 720)
    bg.invert_yaxis()
    bg.axis("off")

    # Canvas background
    bg.add_patch(Rectangle((0, 0), 1280, 720, facecolor=C_CANVAS, edgecolor="none"))
    # Left dark emerald sidebar
    bg.add_patch(Rectangle((0, 0), 210, 720, facecolor=C_SIDEBAR, edgecolor="none"))

    # Brand header
    bg.text(14, 34, "OLIST BRAZIL", color="#FFFFFF", fontsize=14, fontweight="bold", va="center")
    bg.text(14, 56, "Executive Analytics (2016-2018)", color="#A7F3D0", fontsize=7.8, va="center")

    # Year button slicer (3 tiles side-by-side)
    bg.text(14, 92, "Year", color="#FFFFFF", fontsize=8.5, fontweight="bold", va="center")
    for i, yr in enumerate(["2016", "2017", "2018"]):
        x0 = 14 + i * 62
        bg.add_patch(FancyBboxPatch((x0, 104), 56, 30, boxstyle="round,pad=0,rounding_size=3",
                                    facecolor=C_SIDEBAR_BTN, edgecolor="#2D8A76", linewidth=0.8))
        bg.text(x0 + 28, 119, yr, color="#FFFFFF", fontsize=8.5, ha="center", va="center", fontweight="bold")

    # 3 dropdown slicers
    slicers = [
        ("Customer Region", 160),
        ("Order Status", 224),
        ("Product Category", 288),
    ]
    for label, y0 in slicers:
        bg.text(14, y0, label, color="#FFFFFF", fontsize=8.5, fontweight="bold", va="center")
        bg.add_patch(FancyBboxPatch((14, y0 + 11), 182, 26, boxstyle="round,pad=0,rounding_size=3",
                                    facecolor=C_SIDEBAR_BTN, edgecolor="#2D8A76", linewidth=0.8))
        bg.text(22, y0 + 24, "All", color="#FFFFFF", fontsize=8.5, va="center")
        bg.text(184, y0 + 24, "v", color="#A7F3D0", fontsize=8, ha="center", va="center")

    # Page Navigator buttons
    for idx, pname in enumerate(PAGES):
        y0 = 408 + idx * 48
        is_sel = idx == active_idx
        fill = C_SIDEBAR_SEL if is_sel else C_SIDEBAR_BTN
        edge = C_TEAL if is_sel else "#2D8A76"
        txt_col = C_MINT_TXT if is_sel else "#FFFFFF"
        bg.add_patch(FancyBboxPatch((12, y0), 186, 38, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor=fill, edgecolor=edge, linewidth=1.0 if is_sel else 0.7))
        bg.text(20, y0 + 19, pname, color=txt_col, fontsize=7.6,
                fontweight="bold" if is_sel else "normal", va="center")

    return fig, bg


def draw_card(bg, x, y, w, h, title=None, subtitle=None):
    # Subtle drop shadow
    bg.add_patch(FancyBboxPatch((x + 2, y + 3), w, h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor="#0F172A", alpha=0.06, edgecolor="none"))
    bg.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor=C_CARD, edgecolor=C_BORDER, linewidth=0.9))
    if title:
        bg.text(x + 12, y + 18, title, color="#0F172A", fontsize=9.2, fontweight="bold", va="center")
    if subtitle:
        bg.text(x + 12, y + 33, subtitle, color=C_MUTED, fontsize=7.2, va="center")


def draw_kpi(bg, x, y, w, h, label, value, sub, val_color=C_SIDEBAR, accent=None):
    draw_card(bg, x, y, w, h)
    if accent:
        bg.add_patch(Rectangle((x, y + 8), 4, h - 16, facecolor=accent, edgecolor="none"))
    bg.text(x + 12, y + 20, label, color=C_MUTED, fontsize=7.8, fontweight="bold", va="center")
    bg.text(x + 12, y + 52, value, color=val_color, fontsize=15.5, fontweight="bold", va="center")
    bg.text(x + 12, y + 78, sub, color=C_MUTED, fontsize=6.9, va="center")


def add_axes_px(fig, x, y, w, h):
    # Convert top-left pixel box (1280x720) to matplotlib bottom-left normalized rect
    return fig.add_axes([x / 1280.0, 1.0 - (y + h) / 720.0, w / 1280.0, h / 720.0])


def draw_insight_box(bg, x, y, w, h, title, bullets):
    draw_card(bg, x, y, w, h, title=title)
    bg.add_patch(Rectangle((x, y + 6), 4, h - 12, facecolor=C_SIDEBAR, edgecolor="none"))
    cy = y + 42
    for head, body in bullets:
        bg.text(x + 14, cy, f"• {head}:", color=C_SIDEBAR, fontsize=7.6, fontweight="bold", va="top")
        cy += 15
        # Wrap lines cleanly
        words = body.split()
        line = ""
        lines = []
        max_chars = max(32, int((w - 34) / 5.6))
        for wd in words:
            if len(line) + len(wd) + 1 <= max_chars:
                line = (line + " " + wd).strip()
            else:
                lines.append(line)
                line = wd
        if line:
            lines.append(line)
        for ln in lines:
            bg.text(x + 18, cy, ln, color="#334155", fontsize=7.1, va="top")
            cy += 13
        cy += 6


def build_page_1():
    fig, bg = new_page(0)
    kpis = [
        ("TOTAL GMV (BRL)", "R$ 15.84M", "R$ 13.59M Items + R$ 2.25M Frt", C_SIDEBAR, C_TEAL),
        ("TOTAL ORDERS", "99,441", "97.0% Delivered | 1.2% Canceled", C_SIDEBAR, C_TEAL),
        ("UNIQUE CUSTOMERS", "96,096", "96.9% One-Time Shoppers", C_SLATE, C_BLUE),
        ("REPEAT BUYER RATE", "3.12%", "Only 2,997 Repeat Buyers", C_CORAL, C_CORAL),
        ("LATE DELIVERY RATE", "8.11%", "7,826 Late Delivered Orders", C_CORAL, C_CORAL),
        ("AVG REVIEW SCORE", "4.09 ★", "Dissatisfaction (<=2★): 14.69%", C_SIDEBAR, C_AMBER),
    ]
    for i, (lbl, val, sub, col, acc) in enumerate(kpis):
        draw_kpi(bg, 225 + i * 175, 16, 165, 92, lbl, val, sub, col, acc)

    # Middle left: Monthly Orders & GMV
    draw_card(bg, 225, 122, 665, 285,
              "Monthly Orders & Gross Merchandise Value (BRL)",
              "Sep 2016 – Oct 2018 | Black Friday Peak (Nov 2017: R$ 1.18M) & Post-Aug 2018 Cutoff")
    monthly = pd.read_csv(EDA_TABLES / "monthly_performance.csv")
    ax1 = add_axes_px(fig, 278, 172, 555, 200)
    x = np.arange(len(monthly))
    ax1.bar(x, monthly["order_count"], color=C_TEAL, alpha=0.82, width=0.68, label="Orders")
    ax1.set_ylabel("Orders", fontsize=7.5, color=C_SIDEBAR)
    ax1.tick_params(axis="y", labelsize=7, colors=C_SIDEBAR)
    ax1.set_xticks(x[::2])
    ax1.set_xticklabels(monthly["year_month"].iloc[::2], rotation=40, ha="right", fontsize=6.5)
    ax1.spines["top"].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.3)

    ax2 = ax1.twinx()
    ax2.plot(x, monthly["gmv_brl"] / 1000.0, color=C_SLATE, marker="o", markersize=3, linewidth=1.6, label="GMV (k BRL)")
    ax2.set_ylabel("GMV (k BRL)", fontsize=7.5, color=C_SLATE)
    ax2.tick_params(axis="y", labelsize=7, colors=C_SLATE)
    ax2.spines["top"].set_visible(False)
    # Annotate Nov 2017 peak
    peak_i = int(monthly["order_count"].idxmax())
    ax1.annotate("Nov 2017\n7,544 ord", xy=(peak_i, monthly.loc[peak_i, "order_count"]),
                 xytext=(peak_i - 4, 6800), fontsize=6.5, fontweight="bold", color=C_CORAL,
                 arrowprops=dict(arrowstyle="->", color=C_CORAL, lw=0.9))

    # Middle right: Payment Mix Donut
    draw_card(bg, 902, 122, 363, 285,
              "Payment Value Mix by Method (BRL)",
              "Credit Card 78.3% | Bank Slip (ex-Boleto) 17.9%")
    pay = pd.read_csv(EDA_TABLES / "payment_breakdown.csv")
    pay = pay[pay["total_value"] > 0].sort_values("total_value", ascending=False)
    axp = add_axes_px(fig, 912, 165, 340, 225)
    colors_p = [C_SIDEBAR, C_TEAL, C_CORAL, C_BLUE]
    labels_p = [t.replace("_", " ").title() for t in pay["payment_type"]]
    wedges, _, autotexts = axp.pie(
        pay["total_value"], labels=labels_p, autopct="%1.1f%%",
        startangle=130, colors=colors_p, pctdistance=0.76,
        wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.5),
        textprops=dict(fontsize=7.2, color="#1E293B")
    )
    for at in autotexts:
        at.set_color("#FFFFFF")
        at.set_fontsize(6.8)
        at.set_fontweight("bold")
    axp.text(0, 0, "R$ 16.0M\nTotal Paid", ha="center", va="center", fontsize=8, fontweight="bold", color=C_SIDEBAR)

    # Bottom left: Top 10 Categories
    draw_card(bg, 225, 420, 625, 285,
              "Top 10 Product Categories by Item Revenue (BRL)",
              "Localized English categories (2 missing added, 4 typos fixed)")
    cats = pd.read_csv(EDA_TABLES / "category_performance.csv").head(10).iloc[::-1]
    axc = add_axes_px(fig, 358, 464, 468, 222)
    lbls = [c.replace("_", " ").title() for c in cats["product_category_name"]]
    bars = axc.barh(lbls, cats["revenue_brl"] / 1e6, color=C_SIDEBAR, height=0.68)
    axc.set_xlabel("Item Revenue (Million BRL)", fontsize=7.5, color=C_MUTED)
    axc.tick_params(labelsize=7)
    axc.set_xlim(0, 1.48)
    axc.spines["top"].set_visible(False)
    axc.spines["right"].set_visible(False)
    axc.grid(axis="x", linestyle="--", alpha=0.3)
    for b in bars:
        w = b.get_width()
        axc.text(w + 0.02, b.get_y() + b.get_height() / 2, f"R$ {w:.2f}M", va="center", fontsize=6.7, color=C_SLATE)

    # Bottom right: Executive Insight Box
    draw_insight_box(bg, 862, 420, 403, 285, "Executive Diagnosis & 2019 Priorities", [
        ("Data Shock & Plateau", "GMV reached R$ 15.84M before an abrupt post-Aug 2018 data cutoff. H1 2018 stabilized near ~6.5k orders/month."),
        ("Retention Bottleneck", "Only 3.12% of 96,096 buyers ever placed a repeat order; growth depends almost entirely on new acquisition."),
        ("Primary Satisfaction Risk", "Late deliveries (8.11%) drop mean review score by -1.73 stars (2.57 vs 4.29) and multiply <=2★ risk by 5.86x."),
        ("Immediate 2019 Action", "COO: fix carrier SLAs in RJ/NE | Support: deploy NLP triage | CFO/CMO: add >=R$150 basket rule on vouchers."),
    ])

    fig.savefig(OUT_DIR / "page_01_executive_summary.png", dpi=150)
    plt.close(fig)


def build_page_2():
    fig, bg = new_page(1)
    kpis = [
        ("LATE DELIVERY RATE", "8.11%", "7,826 of 96,470 Delivered", C_CORAL, C_CORAL),
        ("AVG REVIEW (ON-TIME)", "4.29 ★", "Median 5.0 | <=2★: 9.2%", C_TEAL, C_TEAL),
        ("AVG REVIEW (LATE)", "2.57 ★", "-1.73★ Drop (Cliff δ = -0.55)", C_CORAL, C_CORAL),
        ("SELLER DISPATCH", "2.85 Days", "Median: 1.85 Days", C_BLUE, C_BLUE),
        ("CARRIER TRANSIT", "9.36 Days", "3.3x Seller (84.6% Slower)", C_CORAL, C_CORAL),
    ]
    for i, (lbl, val, sub, col, acc) in enumerate(kpis):
        draw_kpi(bg, 225 + i * 210, 16, 198, 92, lbl, val, sub, col, acc)

    # Middle left: Monthly Late Rate Volatility
    draw_card(bg, 225, 122, 560, 285,
              "Monthly Late Delivery Rate (%) — Volatility & External Shocks",
              "Swings from 1.4% (Jun 2018) to 21.4% (Mar 2018 carrier disruption)")
    lr = pd.read_csv(ML_TABLES / "q3_late_rate_by_month.csv")
    ax1 = add_axes_px(fig, 272, 170, 495, 210)
    x = np.arange(len(lr))
    ax1.plot(x, lr["late_rate"] * 100, color=C_CORAL, marker="o", markersize=3.5, linewidth=1.8)
    ax1.fill_between(x, lr["late_rate"] * 100, alpha=0.12, color=C_CORAL)
    ax1.axhline(8.11, color=C_SLATE, linestyle="--", linewidth=1, label="Overall Mean (8.11%)")
    ax1.set_xticks(x[::2])
    ax1.set_xticklabels(lr["month"].iloc[::2], rotation=40, ha="right", fontsize=6.5)
    ax1.set_ylabel("Late Rate (%)", fontsize=7.5)
    ax1.tick_params(labelsize=7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.3)
    ax1.legend(fontsize=7, frameon=False)

    # Middle right: Review Score Share On-Time vs Late (computed directly from real EDA stats)
    draw_card(bg, 797, 122, 468, 285,
              "Review Score Mix (%): On-Time vs Late Deliveries",
              "Stats H3: Mann-Whitney p < 0.0001 | Dissatisfaction RR = 5.86x")
    # Compute exact shares from localized data quickly
    stats_path = ROOT / "dataframe" / "stats_orders.csv"
    if not stats_path.exists():
        stats_path = ROOT / "datasets_ready" / "stats_orders.csv"
    ord_df = pd.read_csv(stats_path, usecols=["order_status", "is_late", "review_score"]).dropna()
    ord_df = ord_df[ord_df["order_status"] == "delivered"]
    ct = pd.crosstab(ord_df["is_late"], ord_df["review_score"], normalize="index") * 100
    ax2 = add_axes_px(fig, 842, 172, 405, 208)
    stars = [1, 2, 3, 4, 5]
    xs = np.arange(5)
    ax2.bar(xs - 0.18, [ct.loc[0.0, s] for s in stars], width=0.36, color=C_TEAL, label="On Time (4.29★)")
    ax2.bar(xs + 0.18, [ct.loc[1.0, s] for s in stars], width=0.36, color=C_CORAL, label="Late (2.57★)")
    ax2.set_xticks(xs)
    ax2.set_xticklabels([f"{s}★" for s in stars], fontsize=8)
    ax2.set_ylabel("Share of Reviews (%)", fontsize=7.5)
    ax2.tick_params(labelsize=7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.3)
    ax2.legend(fontsize=7.2, frameon=False)

    # Bottom left: Highest Late-Rate States
    st = pd.read_csv(EDA_TABLES / "state_performance_socioeconomic.csv")
    top_late = st[st["orders"] >= 300].sort_values("late_rate_pct", ascending=False).head(10).iloc[::-1]
    draw_card(bg, 225, 420, 355, 285,
              "Highest Late-Rate States (>=300 Orders)",
              "Northeast & RJ corridors exceed 13-23% late rate")
    ax3 = add_axes_px(fig, 268, 466, 290, 218)
    ax3.barh(top_late["state_code"], top_late["late_rate_pct"], color=C_CORAL, height=0.68)
    ax3.axvline(8.11, color=C_SLATE, linestyle="--", linewidth=1)
    ax3.set_xlabel("Late Delivery Rate (%)", fontsize=7.2)
    ax3.tick_params(labelsize=7)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.grid(axis="x", linestyle="--", alpha=0.3)

    # Bottom middle: Avg Freight by Top 10 States (H2 Distance vs Freight)
    top_frt = st.sort_values("avg_freight", ascending=False).head(10).iloc[::-1]
    draw_card(bg, 592, 420, 355, 285,
              "Highest Avg Freight Cost by State (BRL)",
              "Stats H2: Distance-Freight Spearman ρ = 0.585 (Weight-Adj: 0.658)")
    ax4 = add_axes_px(fig, 635, 466, 290, 218)
    ax4.barh(top_frt["state_code"], top_frt["avg_freight"], color=C_SIDEBAR, height=0.68)
    ax4.set_xlabel("Avg Freight per Order (BRL)", fontsize=7.2)
    ax4.tick_params(labelsize=7)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)
    ax4.grid(axis="x", linestyle="--", alpha=0.3)

    # Bottom right: COO Action & Causality Caveat
    draw_insight_box(bg, 959, 420, 306, 285, "Operations Action & Caveat", [
        ("True Bottleneck (H4)", "Carrier transit (9.36d) is slower than seller dispatch (2.85d) in 84.6% of orders."),
        ("Action (Owner: COO)", "Renegotiate RJ & Northeast carrier SLAs; add dynamic holiday-aware lead buffers."),
        ("Causality Caveat", "Late arrival strongly predicts 1-2★ scores, but faster shipping alone won't fix damaged or wrong products."),
    ])

    fig.savefig(OUT_DIR / "page_02_logistics_delays.png", dpi=150)
    plt.close(fig)


def build_page_3():
    fig, bg = new_page(2)
    kpis = [
        ("VOUCHER AVG GMV", "R$ 131.86", "Median R$ 87.97 (p = 1.0)", C_CORAL, C_CORAL),
        ("NON-VOUCHER GMV", "R$ 161.72", "R$ 29.86 Higher (CI: 24-36)", C_TEAL, C_TEAL),
        ("VOUCHER ORDERS", "3,866", "3.89% Share | R$ 379.4k Paid", C_SLATE, C_AMBER),
        ("AVG INSTALLMENTS", "3.51", "Credit Card Financing", C_BLUE, C_BLUE),
        ("IDHM CORRELATION", "r = 0.843", "IBGE GDP/c r=0.78 | Net 0.75", C_SIDEBAR, C_TEAL),
    ]
    for i, (lbl, val, sub, col, acc) in enumerate(kpis):
        draw_kpi(bg, 225 + i * 210, 16, 198, 92, lbl, val, sub, col, acc)

    # Middle left: Voucher vs Non-Voucher Comparison (H1 & H1b)
    draw_card(bg, 225, 122, 430, 285,
              "Stats H1: Voucher vs Non-Voucher Order Value (BRL)",
              "Vouchers do NOT raise GMV (δ = -0.13) and slash net cash (δ = -0.79)")
    ax1 = add_axes_px(fig, 275, 174, 360, 206)
    cats_v = ["Mean GMV", "Median GMV", "Net Cash Paid"]
    v_vals = [131.86, 87.97, 37.43]
    nv_vals = [161.72, 106.10, 162.02]
    xv = np.arange(3)
    b1 = ax1.bar(xv - 0.18, v_vals, width=0.35, color=C_CORAL, label="With Voucher")
    b2 = ax1.bar(xv + 0.18, nv_vals, width=0.35, color=C_TEAL, label="No Voucher")
    ax1.set_xticks(xv)
    ax1.set_xticklabels(cats_v, fontsize=7.8)
    ax1.set_ylabel("BRL (R$)", fontsize=7.5)
    ax1.set_ylim(0, 195)
    ax1.tick_params(labelsize=7)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.3)
    ax1.legend(fontsize=7.2, frameon=False)
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 3, f"R${h:.0f}", ha="center", fontsize=6.5)

    # Middle right: IBGE Enrichment Bubble Scatter
    st = pd.read_csv(EDA_TABLES / "state_performance_socioeconomic.csv")
    draw_card(bg, 667, 122, 598, 285,
              "State E-Commerce Penetration vs Internet Usage (IBGE 2017)",
              "Bubble Size = GMV (BRL) | Strong Macro Link: IDHM r=0.843, GDP/c r=0.779")
    ax2 = add_axes_px(fig, 720, 172, 525, 208)
    reg_colors = {"Southeast": C_SIDEBAR, "South": C_TEAL, "Central-West": C_BLUE, "Northeast": C_AMBER, "North": C_CORAL}
    for reg, grp in st.groupby("region"):
        ax2.scatter(grp["internet_usage_pct"], grp["orders_per_100k_pop"],
                    s=np.clip(grp["gmv_brl"] / 22000.0, 25, 320),
                    color=reg_colors.get(reg, C_SLATE), alpha=0.8, label=reg, edgecolors="white", linewidth=0.6)
    for _, r in st.iterrows():
        if r["state_code"] in {"SP", "RJ", "DF", "MG", "SC", "RS", "PR", "BA", "MA", "AM"}:
            ax2.annotate(r["state_code"], (r["internet_usage_pct"] + 0.5, r["orders_per_100k_pop"] + 1.5), fontsize=7, fontweight="bold", color=C_SLATE)
    ax2.set_xlabel("Internet Usage Rate (%) — IBGE 2017", fontsize=7.5)
    ax2.set_ylabel("Orders per 100k Residents", fontsize=7.5)
    ax2.tick_params(labelsize=7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(True, linestyle="--", alpha=0.25)
    ax2.legend(fontsize=6.5, frameon=False, ncol=2, loc="upper left")

    # Bottom left: Top 8 States Macro Benchmark Table
    draw_card(bg, 225, 420, 680, 285,
              "Top 8 States: E-Commerce & IBGE / Atlas Brasil Macro Benchmark",
              "Enriched with IBGE SIDRA (GDP, Internet, Pop) & Atlas Brasil (IDHM 2010)")
    top8 = st.head(8)[["state_code", "region", "orders", "gmv_brl", "avg_freight", "late_rate_pct", "gdp_per_capita_brl", "idhm_2010", "orders_per_100k_pop"]].copy()
    ax_t = add_axes_px(fig, 236, 464, 658, 228)
    ax_t.axis("off")
    cols = ["State", "Region", "Orders", "GMV (k R$)", "Avg Frt", "Late %", "GDP/c R$", "IDHM", "Ord/100k"]
    cell_txt = [
        [r["state_code"], r["region"], f"{int(r['orders']):,}", f"{r['gmv_brl']/1000:,.0f}",
         f"R${r['avg_freight']:.1f}", f"{r['late_rate_pct']:.1f}%", f"{r['gdp_per_capita_brl']:,.0f}",
         f"{r['idhm_2010']:.3f}", f"{r['orders_per_100k_pop']:.1f}"]
        for _, r in top8.iterrows()
    ]
    tbl = ax_t.table(cellText=cell_txt, colLabels=cols, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.2)
    tbl.scale(1, 1.38)
    for (ri, ci), cell in tbl.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        if ri == 0:
            cell.set_facecolor(C_SIDEBAR)
            cell.set_text_props(color="#FFFFFF", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if ri % 2 == 0 else "#FFFFFF")

    # Bottom right: Commercial Strategy Box
    draw_insight_box(bg, 917, 420, 348, 285, "Commercial & Expansion Actions", [
        ("Voucher Redesign (CFO/CMO)", "Require minimum basket >= R$150 on promo coupons; separate complaint refund credits in DB."),
        ("Macro Opportunity", "High-IDHM hubs (DF, SC, PR, RS) offer strong purchasing power with far lower freight than North."),
        ("Data Limitation", "Current payment_type='voucher' mixes promotional coupons with service-recovery refunds."),
    ])

    fig.savefig(OUT_DIR / "page_03_commercial_macro.png", dpi=150)
    plt.close(fig)


def build_page_4():
    fig, bg = new_page(3)
    kpis = [
        ("MARKETING LEADS", "8,000", "Jun 2017 – May 2018", C_SIDEBAR, C_BLUE),
        ("CLOSED DEALS", "842", "Signed Seller Contracts", C_SIDEBAR, C_TEAL),
        ("CONVERSION RATE", "10.53%", "Paid Search Best (12.3%)", C_TEAL, C_TEAL),
        ("ACTIVE FUNNEL SELLERS", "380", "54.9% (462) Yet to Sell!", C_CORAL, C_CORAL),
        ("FUNNEL DISSAT. RATE", "11.42%", "vs 14.84% Others (RR=0.77x)", C_TEAL, C_TEAL),
    ]
    for i, (lbl, val, sub, col, acc) in enumerate(kpis):
        draw_kpi(bg, 225 + i * 210, 16, 198, 92, lbl, val, sub, col, acc)

    # Middle left: Seller Acquisition & Activation Funnel
    draw_card(bg, 225, 122, 390, 285,
              "Seller Acquisition & Activation Funnel",
              "54.9% of won contracts (462/842) have 0 recorded orders")
    ax1 = add_axes_px(fig, 240, 175, 360, 210)
    ax1.axis("off")
    stages = [
        ("1. Marketing Qualified Leads (MQLs)", 8000, 1.00, C_SIDEBAR),
        ("2. Closed Deals (10.53% of MQL)", 842, 0.52, C_TEAL),
        ("3. Active Selling (45.1% of Deals)", 380, 0.30, C_AMBER),
    ]
    for i, (st_lbl, val, w_frac, col) in enumerate(stages):
        y0 = 0.72 - i * 0.31
        x0 = (1.0 - w_frac) / 2.0
        ax1.add_patch(FancyBboxPatch((x0, y0), w_frac, 0.22, boxstyle="round,pad=0,rounding_size=0.03",
                                     facecolor=col, edgecolor="none"))
        ax1.text(0.5, y0 + 0.11, f"{val:,}", color="#FFFFFF", ha="center", va="center", fontsize=11, fontweight="bold")
        ax1.text(0.5, y0 - 0.055, st_lbl, color="#334155", ha="center", va="center", fontsize=7.6, fontweight="bold")

    # Middle right: Conversion by Origin Channel
    fo = pd.read_csv(EDA_TABLES / "funnel_by_origin.csv").sort_values("conversion_rate_pct", ascending=True)
    draw_card(bg, 627, 122, 638, 285,
              "MQL-to-Deal Conversion Rate (%) by Acquisition Channel",
              "Search channels convert ~12%; Email (3.0%) & Social (5.6%) lag sharply")
    ax2 = add_axes_px(fig, 742, 168, 495, 218)
    cols_o = [C_TEAL if v >= 11 else (C_AMBER if v >= 7 else C_CORAL) for v in fo["conversion_rate_pct"]]
    lbls_o = [s.replace("_", " ").title() for s in fo["origin"]]
    bars = ax2.barh(lbls_o, fo["conversion_rate_pct"], color=cols_o, height=0.68)
    ax2.set_xlabel("Conversion Rate (%)", fontsize=7.5)
    ax2.set_xlim(0, 19.5)
    ax2.tick_params(labelsize=7)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="x", linestyle="--", alpha=0.3)
    for b, mql_n in zip(bars, fo["mqls"]):
        w = b.get_width()
        ax2.text(w + 0.3, b.get_y() + b.get_height() / 2, f"{w:.1f}% ({mql_n:,} MQL)", va="center", fontsize=6.5, color=C_SLATE)

    # Bottom left: Stats H5 Funnel vs Other Sellers Dissatisfaction
    draw_card(bg, 225, 420, 340, 285,
              "Stats H5: Seller Quality Comparison",
              "Z = -6.28, p = 1.66e-10 | 95% CI: [-4.38, -2.46] pp")
    ax3 = add_axes_px(fig, 275, 472, 265, 206)
    bars3 = ax3.bar(["Funnel Sellers\n(n=4,430)", "Other Sellers\n(n=94,243)"], [11.42, 14.84],
                    color=[C_TEAL, C_CORAL], width=0.48)
    ax3.set_ylabel("Dissatisfaction Rate (<=2★ %)", fontsize=7.5)
    ax3.set_ylim(0, 19)
    ax3.tick_params(labelsize=7.5)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.grid(axis="y", linestyle="--", alpha=0.3)
    for b in bars3:
        h = b.get_height()
        ax3.text(b.get_x() + b.get_width() / 2, h + 0.5, f"{h:.2f}%", ha="center", fontsize=8.5, fontweight="bold")

    # Bottom middle: Top Closed Deal Business Segments
    cd = pd.read_csv(ROOT / "localized" / "closed_deals.csv")
    top_seg = cd["business_segment"].value_counts().head(8).iloc[::-1]
    draw_card(bg, 577, 420, 365, 285,
              "Top 8 Acquired Seller Business Segments",
              "Home Decor, Health & Beauty and Car Accessories lead")
    ax4 = add_axes_px(fig, 712, 466, 210, 218)
    ax4.barh([s.replace("_", " ").title() for s in top_seg.index], top_seg.values, color=C_SIDEBAR, height=0.66)
    ax4.set_xlabel("Closed Deals", fontsize=7.2)
    ax4.tick_params(labelsize=6.7)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)
    ax4.grid(axis="x", linestyle="--", alpha=0.3)

    # Bottom right: Seller Growth Action Box
    draw_insight_box(bg, 954, 420, 311, 285, "Marketplace Growth Actions", [
        ("Quality Confirmed (H5)", "Funnel sellers have 23% lower relative dissatisfaction risk (11.42% vs 14.84%)."),
        ("Action (Seller Growth)", "Shift budget from Email (3.0%) to Search (~12%); build 30-day onboarding to activate 462 dormant sellers outside SP."),
        ("Observation Caveat", "Deals won late in 2018 had limited sales time before the Aug 2018 order cutoff."),
    ])

    fig.savefig(OUT_DIR / "page_04_seller_funnel.png", dpi=150)
    plt.close(fig)


def build_page_5():
    fig, bg = new_page(4)
    kpis = [
        ("CUSTOMER SEGMENTS", "5", "Test Silhouette 0.247 vs 0.080", C_SIDEBAR, C_BLUE),
        ("TOP SPEND SEGMENT", "Seg 4 (27.9%)", "Med R$ 207 | 16.8% Dissat.!", C_CORAL, C_CORAL),
        ("NLP TEST PR-AUC", "0.883", "ROC-AUC 0.961 | F1 0.833", C_TEAL, C_TEAL),
        ("TOP-10% TICKET LIFT", "3.67x", "93.1% Dissat. in Decile 1", C_SIDEBAR, C_TEAL),
        ("TOP-30% RECALL", "90.8%", "Handles 91% of Complaints", C_SIDEBAR, C_AMBER),
    ]
    for i, (lbl, val, sub, col, acc) in enumerate(kpis):
        draw_kpi(bg, 225 + i * 210, 16, 198, 92, lbl, val, sub, col, acc)

    # Middle left: 5 Segments Profile Table
    segs = pd.read_csv(READY_TABLES / "dim_customer_segments.csv")
    draw_card(bg, 225, 122, 585, 285,
              "ML Q1: 5 Behavioral Customer Segments (K-Means, n = 94,983)",
              "Built on purchase behavior only (no review/repeat leakage) | Seg 4 = Highest Spend & Highest Friction")
    ax_t = add_axes_px(fig, 236, 170, 563, 222)
    ax_t.axis("off")
    cols = ["Segment", "Share", "Med GMV", "Dist km", "Frt %", "Inst.", "Review", "Dissat %", "Repeat"]
    rows = [
        [r["short_label"], f"{r['share_pct']:.1f}%", f"R${r['median_gmv_brl']:.0f}", f"{r['median_distance_km']:.0f}",
         f"{r['freight_share_pct']:.0f}%", f"{int(r['median_installments'])}", f"{r['avg_review_score']:.2f}★",
         f"{r['dissatisfaction_rate_pct']:.1f}%", f"{r['repeat_buyer_pct']:.1f}%"]
        for _, r in segs.iterrows()
    ]
    tbl = ax_t.table(cellText=rows, colLabels=cols, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.2)
    tbl.scale(1, 2.05)
    for (ri, ci), cell in tbl.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        if ri == 0:
            cell.set_facecolor(C_SIDEBAR)
            cell.set_text_props(color="#FFFFFF", fontweight="bold")
        elif ri == 5 and ci in (0, 2, 7):  # Highlight Seg 4 paradox
            cell.set_facecolor("#FDE8EC")
            cell.set_text_props(color="#9F1239", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if ri % 2 == 0 else "#FFFFFF")

    # Middle right: Heatmap Z-Score
    hm = pd.read_csv(ML_TABLES / "q1_heatmap_zmean.csv")
    piv = hm.pivot(index="segment", columns="feature", values="mean_z_score")
    short_cols = ["BankSlip", "Card", "Dist", "Frt%", "Inst", "GMV", "SameSt", "Items", "Voucher", "Weight"]
    piv = piv[["bank_slip_order_share", "credit_card_order_share", "avg_distance_km", "freight_share_of_gmv",
               "avg_max_installments", "monetary_gmv_brl", "same_state_order_share", "total_items",
               "voucher_order_share", "avg_weight_g"]]
    draw_card(bg, 822, 122, 443, 285,
              "Segment Behavioral Fingerprint (Mean Z-Score)",
              "Red = Above Avg | Blue = Below Avg")
    axh = add_axes_px(fig, 875, 168, 375, 200)
    im = axh.imshow(piv.values, cmap="RdBu_r", vmin=-1.8, vmax=1.8, aspect="auto")
    axh.set_yticks(range(5))
    axh.set_yticklabels([f"Seg {i}" for i in range(5)], fontsize=7)
    axh.set_xticks(range(len(short_cols)))
    axh.set_xticklabels(short_cols, rotation=40, ha="right", fontsize=6.5)
    for i in range(5):
        for j in range(len(short_cols)):
            v = piv.values[i, j]
            axh.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=5.8,
                     color="white" if abs(v) > 1.1 else "#1E293B")

    # Bottom left: Q2 Decile Lift & Cumulative Recall
    ld = pd.read_csv(ML_TABLES / "q2_lift_decile.csv")
    draw_card(bg, 225, 420, 365, 285,
              "ML Q2: Ticket Triage by Risk Decile",
              "Top 30% queue captures 90.8% of dissatisfied cases")
    ax3 = add_axes_px(fig, 272, 468, 278, 206)
    ax3.bar(ld["decile"], ld["rate"] * 100, color=C_CORAL, alpha=0.82, width=0.65, label="Dissat. %")
    ax3.set_xlabel("Risk Decile (1 = Highest Risk)", fontsize=7.2)
    ax3.set_ylabel("Dissatisfied (%)", fontsize=7.2, color=C_CORAL)
    ax3.set_xticks(range(1, 11))
    ax3.tick_params(labelsize=6.8)
    ax3.spines["top"].set_visible(False)
    ax3b = ax3.twinx()
    ax3b.plot(ld["decile"], ld["cum_recall"] * 100, color=C_SIDEBAR, marker="o", markersize=3, linewidth=1.6, label="Cum. Recall")
    ax3b.set_ylabel("Cum. Recall (%)", fontsize=7.2, color=C_SIDEBAR)
    ax3b.set_ylim(0, 110)
    ax3b.tick_params(labelsize=6.8)
    ax3b.spines["top"].set_visible(False)

    # Bottom middle: Top Predictive Portuguese Terms
    tw = pd.read_csv(ML_TABLES / "q2_top_words.csv")
    tw_sub = pd.concat([tw[tw["direction"] == "dissatisfied"].head(6), tw[tw["direction"] == "satisfied"].head(6)]).sort_values("coef")
    draw_card(bg, 602, 420, 360, 285,
              "Top Predictive Review Terms (TF-IDF + LR)",
              "Red = Pushes to Dissatisfied | Teal = Satisfied")
    ax4 = add_axes_px(fig, 686, 466, 260, 218)
    c4 = [C_CORAL if v > 0 else C_TEAL for v in tw_sub["coef"]]
    ax4.barh(tw_sub["term"], tw_sub["coef"], color=c4, height=0.68)
    ax4.axvline(0, color=C_SLATE, linewidth=0.8)
    ax4.set_xlabel("Logistic Regression Coef", fontsize=7.2)
    ax4.tick_params(labelsize=6.7)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)

    # Bottom right: CRM & Support Guardrails
    draw_insight_box(bg, 974, 420, 291, 285, "CRM & Support Guardrails", [
        ("Seg 4 VIP Rescue", "Top spenders (R$ 207) suffer 16.8% dissatisfaction — prioritize carrier & tracking alerts."),
        ("Noisy Ratings Proven", "NLP catches angry 5★ reviews ('falso, quero dinheiro de volta')."),
        ("When NOT to Trust", "Empty/short text, sarcasm, 3★ reviews, or unvalidated support ticket domain shift."),
    ])

    fig.savefig(OUT_DIR / "page_05_customer_nlp_ai.png", dpi=150)
    plt.close(fig)


def build_page_6():
    fig, bg = new_page(5)
    kpis = [
        ("TEMPORAL TEST PR-AUC", "0.083", "Future Split vs 0.053 Base", C_SIDEBAR, C_TEAL),
        ("RANDOM SPLIT ILLUSION", "0.335", "4x Overstated — Avoided!", C_CORAL, C_CORAL),
        ("TOP-10% ALERT LIFT", "1.46x", "95% CI: [1.17x, 1.74x]", C_BLUE, C_BLUE),
        ("TOP RISK PREDICTOR", "Est. Lead Days", "Perm. Importance: +0.071", C_SIDEBAR, C_AMBER),
    ]
    for i, (lbl, val, sub, col, acc) in enumerate(kpis):
        draw_kpi(bg, 225 + i * 263, 16, 251, 92, lbl, val, sub, col, acc)

    # Middle left: Random vs Temporal Split Honesty Chart
    rvt = pd.read_csv(ML_TABLES / "q3_random_vs_temporal.csv")
    draw_card(bg, 225, 122, 310, 250,
              "ML Q3: Random vs Temporal Split",
              "Random split leaks calendar shocks (4x inflation)")
    ax1 = add_axes_px(fig, 275, 174, 240, 172)
    b1 = ax1.bar(["Random Split\n(Leaky)", "Temporal Future\n(Honest)"], rvt["PR_AUC"], color=[C_CORAL, C_TEAL], width=0.48)
    ax1.axhline(0.053, color=C_SLATE, linestyle="--", lw=1, label="Test Base (0.053)")
    ax1.set_ylabel("PR-AUC", fontsize=7.5)
    ax1.set_ylim(0, 0.40)
    ax1.tick_params(labelsize=7.2)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for b in b1:
        h = b.get_height()
        ax1.text(b.get_x() + b.get_width() / 2, h + 0.012, f"{h:.3f}", ha="center", fontsize=8.5, fontweight="bold")
    ax1.legend(fontsize=6.8, frameon=False)

    # Middle center: Feature Importance
    pi = pd.read_csv(ML_TABLES / "q3_permutation_importance.csv").head(8).iloc[::-1]
    draw_card(bg, 547, 122, 370, 250,
              "Pre-Shipment Delay Predictors (HGB)",
              "Validation PR-AUC drop when shuffled")
    ax2 = add_axes_px(fig, 682, 170, 218, 178)
    lbls2 = [f.replace("_", " ").replace("cust state ", "state ") for f in pi["feature"]]
    ax2.barh(lbls2, pi["importance"], color=C_SIDEBAR, height=0.66)
    ax2.set_xlabel("PR-AUC Drop", fontsize=7.2)
    ax2.tick_params(labelsize=6.6)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    # Middle right: Test Window Monthly Drift
    mt = pd.read_csv(ML_TABLES / "q3_monthly_test.csv")
    draw_card(bg, 929, 122, 336, 250,
              "Test Drift (May-Aug 2018)",
              "Lift falls when late rate jumps in Aug")
    ax3 = add_axes_px(fig, 974, 172, 240, 172)
    ax3.bar(mt["month"], mt["late_rate"] * 100, color=C_CORAL, alpha=0.8, width=0.5, label="Late %")
    ax3.set_ylabel("Late Rate (%)", fontsize=7, color=C_CORAL)
    ax3.tick_params(labelsize=6.8)
    ax3.spines["top"].set_visible(False)
    ax3b = ax3.twinx()
    ax3b.plot(mt["month"], mt["lift_at_threshold"], color=C_SIDEBAR, marker="o", linewidth=1.6, label="Lift")
    ax3b.set_ylabel("Lift @ Thr", fontsize=7, color=C_SIDEBAR)
    ax3b.tick_params(labelsize=6.8)
    ax3b.spines["top"].set_visible(False)

    # Bottom full-width: Executive Action Roadmap Table
    rm = pd.read_csv(READY_TABLES / "executive_action_roadmap.csv")
    draw_card(bg, 225, 386, 1040, 318,
              "Executive Action Plan — Findings, Recommendations, Action Owners & Limitations (Jan 2019)",
              "Synthesized from Database Audit, IBGE Enrichment, 6 Statistical Tests (Effect Size + 95% CI), and 3 ML Models")
    ax_t = add_axes_px(fig, 236, 430, 1018, 262)
    ax_t.axis("off")
    cols = ["#", "Domain", "Key Finding", "Actionable Recommendation", "Owner", "Limitation / Guardrail"]
    def wrap(s, n):
        return textwrap.fill(str(s), width=n)
    rows = [
        [str(r["priority"]), wrap(r["domain"], 16), wrap(r["finding"], 42), wrap(r["recommendation"], 42),
         wrap(r["action_owner"], 14), wrap(r["limitation_and_guardrail"], 28)]
        for _, r in rm.iterrows()
    ]
    tbl = ax_t.table(cellText=rows, colLabels=cols, loc="center", cellLoc="left",
                     colWidths=[0.03, 0.13, 0.28, 0.28, 0.10, 0.18])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(5.7)
    tbl.scale(1, 2.35)
    for (ri, ci), cell in tbl.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        if ri == 0:
            cell.set_facecolor(C_SIDEBAR)
            cell.set_text_props(color="#FFFFFF", fontweight="bold")
        else:
            cell.set_facecolor("#F8FAFC" if ri % 2 == 0 else "#FFFFFF")
            if ci == 4:
                cell.set_text_props(color=C_SIDEBAR, fontweight="bold")

    fig.savefig(OUT_DIR / "page_06_delay_risk_action_plan.png", dpi=150)
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_page_1()
    build_page_2()
    build_page_3()
    build_page_4()
    build_page_5()
    build_page_6()
    print("Generated all 6 dashboard mockups in 05_powerbi/mockups/")


if __name__ == "__main__":
    main()
