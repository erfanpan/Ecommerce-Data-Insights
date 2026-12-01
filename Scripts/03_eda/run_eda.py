import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
LOCALIZED_DIR = ROOT_DIR / "localized"
ENRICHED_DIR = ROOT_DIR / "enriched"
EDA_DIR = Path(__file__).resolve().parent
CHARTS_DIR = EDA_DIR / "charts"
TABLES_DIR = EDA_DIR / "tables"

plt.rcParams.update({
    "figure.dpi": 140,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "font.size": 10,
})


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    lat1_r, lon1_r, lat2_r, lon2_r = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2_r - lat1_r
    dlon = lon2_r - lon1_r
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlon / 2.0) ** 2
    return 2.0 * r * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def load_all():
    tables = {
        "orders": pd.read_csv(LOCALIZED_DIR / "orders.csv"),
        "order_items": pd.read_csv(LOCALIZED_DIR / "order_items.csv"),
        "order_payments": pd.read_csv(LOCALIZED_DIR / "order_payments.csv"),
        "order_reviews": pd.read_csv(LOCALIZED_DIR / "order_reviews.csv"),
        "customers": pd.read_csv(LOCALIZED_DIR / "customers.csv", dtype={"zip_code_prefix": str}),
        "sellers": pd.read_csv(LOCALIZED_DIR / "sellers.csv", dtype={"zip_code_prefix": str}),
        "products": pd.read_csv(LOCALIZED_DIR / "products.csv"),
        "product_categories": pd.read_csv(LOCALIZED_DIR / "product_categories.csv"),
        "geolocation": pd.read_csv(LOCALIZED_DIR / "geolocation.csv", dtype={"zip_code_prefix": str}),
        "marketing_leads": pd.read_csv(LOCALIZED_DIR / "marketing_leads.csv"),
        "closed_deals": pd.read_csv(LOCALIZED_DIR / "closed_deals.csv"),
        "socioeconomic": pd.read_csv(ENRICHED_DIR / "brazil_state_socioeconomic_2016_2018.csv"),
        "holidays": pd.read_csv(ENRICHED_DIR / "brazil_holidays_2016_2018.csv"),
    }
    return tables


def audit_tables(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for name, df in tables.items():
        null_cols = {c: int(v) for c, v in df.isna().sum().items() if v > 0}
        rows.append({
            "table": name,
            "rows": int(len(df)),
            "cols": int(df.shape[1]),
            "duplicate_rows": int(df.duplicated().sum()),
            "null_columns": json.dumps(null_cols),
        })
    return pd.DataFrame(rows)


def analyze_orders_and_quality(tables: dict[str, pd.DataFrame]) -> dict:
    orders = tables["orders"].copy()
    for col in [
        "purchase_timestamp",
        "approved_at",
        "delivered_carrier_date",
        "delivered_customer_date",
        "estimated_delivery_date",
    ]:
        orders[col] = pd.to_datetime(orders[col], errors="coerce")

    items = tables["order_items"]
    payments = tables["order_payments"]
    reviews = tables["order_reviews"]
    customers = tables["customers"]
    geo = tables["geolocation"]

    unique_customers = int(customers["customer_unique_id"].nunique())
    cust_order_counts = customers.merge(orders[["order_id", "customer_id"]], on="customer_id")
    orders_per_unique = cust_order_counts.groupby("customer_unique_id")["order_id"].nunique()

    # Check Brazil geo bounding box anomalies
    geo_out = geo[
        (geo["latitude"] < -34.0)
        | (geo["latitude"] > 6.0)
        | (geo["longitude"] < -74.5)
        | (geo["longitude"] > -34.0)
    ]

    delivered = orders[orders["order_status"] == "delivered"].copy()
    delivered["actual_days"] = (
        delivered["delivered_customer_date"] - delivered["purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    delivered["estimated_days"] = (
        delivered["estimated_delivery_date"] - delivered["purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    delivered["delay_days"] = (
        delivered["delivered_customer_date"] - delivered["estimated_delivery_date"]
    ).dt.total_seconds() / 86400.0
    delivered["is_late"] = delivered["delivered_customer_date"] > delivered["estimated_delivery_date"]

    anomalies = {
        "orders_without_items": int((~orders["order_id"].isin(items["order_id"])).sum()),
        "orders_without_payments": int((~orders["order_id"].isin(payments["order_id"])).sum()),
        "orders_without_reviews": int((~orders["order_id"].isin(reviews["order_id"])).sum()),
        "delivered_missing_delivery_date": int(delivered["delivered_customer_date"].isna().sum()),
        "delivered_missing_carrier_date": int(delivered["delivered_carrier_date"].isna().sum()),
        "delivered_missing_approved_at": int(delivered["approved_at"].isna().sum()),
        "carrier_before_approval": int(
            (orders["delivered_carrier_date"] < orders["approved_at"]).sum()
        ),
        "customer_before_carrier": int(
            (orders["delivered_customer_date"] < orders["delivered_carrier_date"]).sum()
        ),
        "zero_freight_items": int((items["freight_value"] == 0).sum()),
        "geo_outside_brazil_zips": int(len(geo_out)),
    }

    summary = {
        "total_orders": int(len(orders)),
        "unique_customers": unique_customers,
        "repeat_buyer_count": int((orders_per_unique > 1).sum()),
        "repeat_buyer_pct": round(float((orders_per_unique > 1).mean() * 100), 2),
        "order_status_counts": {k: int(v) for k, v in orders["order_status"].value_counts().items()},
        "delivered_orders_with_dates": int(delivered["delay_days"].notna().sum()),
        "late_delivery_count": int(delivered["is_late"].sum()),
        "late_delivery_pct": round(float(delivered["is_late"].mean() * 100), 2),
        "actual_delivery_days_median": round(float(delivered["actual_days"].median()), 2),
        "actual_delivery_days_mean": round(float(delivered["actual_days"].mean()), 2),
        "estimated_delivery_days_median": round(float(delivered["estimated_days"].median()), 2),
        "anomalies": anomalies,
    }
    return summary, orders, delivered


def make_charts(tables: dict[str, pd.DataFrame], orders: pd.DataFrame, delivered: pd.DataFrame) -> dict:
    items = tables["order_items"]
    payments = tables["order_payments"]
    reviews = tables["order_reviews"]
    customers = tables["customers"]
    sellers = tables["sellers"]
    products = tables["products"]
    geo = tables["geolocation"]
    leads = tables["marketing_leads"]
    deals = tables["closed_deals"]
    socio = tables["socioeconomic"]

    # 1. Monthly orders & GMV
    order_rev = items.groupby("order_id", as_index=False).agg(
        items_price=("price", "sum"),
        freight_total=("freight_value", "sum"),
        item_count=("item_number", "count"),
    )
    order_rev["gmv"] = order_rev["items_price"] + order_rev["freight_total"]
    m_df = orders.merge(order_rev, on="order_id", how="left")
    m_df["year_month"] = m_df["purchase_timestamp"].dt.to_period("M").astype(str)
    monthly = (
        m_df.groupby("year_month", as_index=False)
        .agg(order_count=("order_id", "count"), gmv_brl=("gmv", "sum"), item_price_brl=("items_price", "sum"))
        .sort_values("year_month")
    )
    monthly.to_csv(TABLES_DIR / "monthly_performance.csv", index=False)

    fig, ax1 = plt.subplots(figsize=(11, 4.8))
    x = np.arange(len(monthly))
    ax1.bar(x, monthly["order_count"], color="#3b82f6", alpha=0.8, label="Orders")
    ax1.set_ylabel("Order Count", color="#1d4ed8")
    ax1.tick_params(axis="y", labelcolor="#1d4ed8")
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly["year_month"], rotation=45, ha="right", fontsize=8)

    ax2 = ax1.twinx()
    ax2.plot(x, monthly["gmv_brl"] / 1000.0, color="#dc2626", marker="o", linewidth=2, label="GMV (k BRL)")
    ax2.set_ylabel("Gross Merchandise Value (Thousand BRL)", color="#b91c1c")
    ax2.tick_params(axis="y", labelcolor="#b91c1c")
    ax2.spines["top"].set_visible(False)

    plt.title("Monthly Order Volume & GMV (2016-2018)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_monthly_orders_revenue.png")
    plt.close(fig)

    # 2. Order status & payment types
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    status_counts = orders["order_status"].value_counts()
    axes[0].barh(status_counts.index[::-1], status_counts.values[::-1], color="#2563eb")
    axes[0].set_title("Order Status Distribution")
    axes[0].set_xlabel("Orders")

    pay_agg = (
        payments.groupby("payment_type", as_index=False)
        .agg(records=("order_id", "count"), total_value=("payment_value", "sum"))
        .sort_values("total_value", ascending=True)
    )
    pay_agg.to_csv(TABLES_DIR / "payment_breakdown.csv", index=False)
    axes[1].barh(pay_agg["payment_type"], pay_agg["total_value"] / 1e6, color="#059669")
    axes[1].set_title("Payment Value by Method (Million BRL)")
    axes[1].set_xlabel("Total Payment (Million BRL)")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_order_status_and_payments.png")
    plt.close(fig)

    # 3. Top categories & top states
    prod_items = items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
    prod_items["product_category_name"] = prod_items["product_category_name"].fillna("uncategorized")
    cat_agg = (
        prod_items.groupby("product_category_name", as_index=False)
        .agg(items_sold=("order_id", "count"), revenue_brl=("price", "sum"), freight_brl=("freight_value", "sum"))
        .sort_values("revenue_brl", ascending=False)
    )
    cat_agg.to_csv(TABLES_DIR / "category_performance.csv", index=False)

    top_cats = cat_agg.head(12).iloc[::-1]
    cust_states = customers["customer_state_code"].value_counts().rename("customers")
    sell_states = sellers["seller_state_code"].value_counts().rename("sellers")
    state_mix = pd.concat([cust_states, sell_states], axis=1).fillna(0).astype(int)
    state_mix["customer_pct"] = (state_mix["customers"] / state_mix["customers"].sum() * 100).round(2)
    state_mix["seller_pct"] = (state_mix["sellers"] / state_mix["sellers"].sum() * 100).round(2)
    state_mix = state_mix.sort_values("customers", ascending=False)

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    axes[0].barh(top_cats["product_category_name"], top_cats["revenue_brl"] / 1e6, color="#7c3aed")
    axes[0].set_title("Top 12 Product Categories by Revenue (Million BRL)")
    axes[0].set_xlabel("Revenue (Million BRL)")

    top_st = state_mix.head(10).iloc[::-1]
    y_pos = np.arange(len(top_st))
    axes[1].barh(y_pos - 0.18, top_st["customer_pct"], height=0.35, label="Customers %", color="#0284c7")
    axes[1].barh(y_pos + 0.18, top_st["seller_pct"], height=0.35, label="Sellers %", color="#f59e0b")
    axes[1].set_yticks(y_pos)
    axes[1].set_yticklabels(top_st.index)
    axes[1].set_title("Top 10 States: Customer vs Seller Share (%)")
    axes[1].set_xlabel("Share (%)")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "03_top_categories_and_states.png")
    plt.close(fig)

    # 4. Delivery delay vs review score
    deliv_rev = delivered.merge(reviews[["order_id", "review_score"]], on="order_id", how="inner")
    deliv_rev = deliv_rev[deliv_rev["delay_days"].notna()].copy()
    deliv_rev["delivery_timing"] = np.where(deliv_rev["is_late"], "Late", "On Time")
    timing_stats = deliv_rev.groupby("delivery_timing")["review_score"].agg(["count", "mean", "median"])

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.5))
    clipped_delay = deliv_rev["delay_days"].clip(-40, 40)
    axes[0].hist(clipped_delay, bins=45, color="#475569", edgecolor="white")
    axes[0].axvline(0, color="#dc2626", linestyle="--", linewidth=1.5, label="Estimated Date (0)")
    axes[0].set_title("Delivery Delay Distribution (Actual - Estimated Days)")
    axes[0].set_xlabel("Days (clipped [-40, 40]; negative = early)")
    axes[0].set_ylabel("Delivered Orders")
    axes[0].legend()

    dist_pct = (
        pd.crosstab(deliv_rev["delivery_timing"], deliv_rev["review_score"], normalize="index") * 100
    )
    scores = [1, 2, 3, 4, 5]
    x_s = np.arange(len(scores))
    axes[1].bar(x_s - 0.18, [dist_pct.loc["On Time", s] for s in scores], width=0.36, label="On Time", color="#10b981")
    axes[1].bar(x_s + 0.18, [dist_pct.loc["Late", s] for s in scores], width=0.36, label="Late", color="#ef4444")
    axes[1].set_xticks(x_s)
    axes[1].set_xticklabels([f"{s} Star" for s in scores])
    axes[1].set_ylabel("Share of Reviews (%)")
    axes[1].set_title("Review Score Share: On-Time vs Late Deliveries")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_delivery_delay_vs_review.png")
    plt.close(fig)

    # 5. Distance vs freight & state socio-economic correlation
    geo_clean = geo[
        (geo["latitude"].between(-34.0, 6.0)) & (geo["longitude"].between(-74.5, -34.0))
    ][["zip_code_prefix", "latitude", "longitude"]]

    item_geo = (
        items.merge(orders[["order_id", "customer_id", "purchase_timestamp"]], on="order_id")
        .merge(customers[["customer_id", "zip_code_prefix", "customer_state_code"]], on="customer_id")
        .merge(geo_clean, on="zip_code_prefix", how="left")
        .rename(columns={"latitude": "cust_lat", "longitude": "cust_lng", "zip_code_prefix": "cust_zip"})
        .merge(sellers[["seller_id", "zip_code_prefix", "seller_state_code"]], on="seller_id")
        .merge(geo_clean, on="zip_code_prefix", how="left")
        .rename(columns={"latitude": "sell_lat", "longitude": "sell_lng", "zip_code_prefix": "sell_zip"})
    )
    valid_geo = item_geo.dropna(subset=["cust_lat", "cust_lng", "sell_lat", "sell_lng"]).copy()
    valid_geo["distance_km"] = haversine_km(
        valid_geo["sell_lat"], valid_geo["sell_lng"], valid_geo["cust_lat"], valid_geo["cust_lng"]
    )
    dist_corr = float(valid_geo["distance_km"].corr(valid_geo["freight_value"]))

    # State-level orders + GMV + socio-economic 2017 benchmark
    ord_state = (
        orders.merge(customers[["customer_id", "customer_state_code"]], on="customer_id")
        .merge(order_rev, on="order_id", how="left")
        .merge(deliv_rev[["order_id", "is_late", "review_score"]].drop_duplicates("order_id"), on="order_id", how="left")
    )
    st_perf = ord_state.groupby("customer_state_code", as_index=False).agg(
        orders=("order_id", "count"),
        gmv_brl=("gmv", "sum"),
        avg_order_value=("gmv", "mean"),
        avg_freight=("freight_total", "mean"),
        late_rate_pct=("is_late", lambda x: float(pd.Series(x).dropna().mean() * 100) if pd.Series(x).notna().any() else np.nan),
        avg_review=("review_score", "mean"),
    )
    socio_2017 = socio[socio["year"] == 2017].copy()
    st_merged = st_perf.merge(socio_2017, left_on="customer_state_code", right_on="state_code", how="left")
    st_merged["orders_per_100k_pop"] = (st_merged["orders"] / st_merged["population"] * 100000).round(2)
    st_merged["gmv_per_capita_brl"] = (st_merged["gmv_brl"] / st_merged["population"]).round(2)
    st_merged = st_merged.sort_values("orders", ascending=False)
    st_merged.to_csv(TABLES_DIR / "state_performance_socioeconomic.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    sample_geo = valid_geo.sample(n=min(6000, len(valid_geo)), random_state=42)
    axes[0].scatter(sample_geo["distance_km"], sample_geo["freight_value"], alpha=0.2, s=10, color="#0f766e")
    axes[0].set_ylim(0, 180)
    axes[0].set_xlim(0, 3500)
    axes[0].set_title(f"Seller-Customer Distance vs Freight (r = {dist_corr:.3f})")
    axes[0].set_xlabel("Haversine Distance (km)")
    axes[0].set_ylabel("Item Freight Value (BRL)")

    axes[1].scatter(st_merged["internet_usage_pct"], st_merged["orders_per_100k_pop"], s=65, color="#2563eb", alpha=0.85)
    for _, row in st_merged.iterrows():
        if row["state_code"] in {"SP", "DF", "RJ", "MG", "RS", "PR", "SC", "BA", "MA", "AM"}:
            axes[1].annotate(row["state_code"], (row["internet_usage_pct"] + 0.4, row["orders_per_100k_pop"] + 1.5), fontsize=8)
    axes[1].set_title("State Internet Usage (2017) vs Orders per 100k Pop")
    axes[1].set_xlabel("Internet Usage Rate (%) - IBGE")
    axes[1].set_ylabel("Orders per 100k Residents")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_distance_vs_freight_and_socioecon.png")
    plt.close(fig)

    # 6. Funnel conversion & review text availability
    funnel = leads.merge(deals[["mql_id", "seller_id", "won_date", "business_segment"]], on="mql_id", how="left")
    funnel["converted"] = funnel["seller_id"].notna()
    funnel_origin = (
        funnel.groupby("origin", as_index=False)
        .agg(mqls=("mql_id", "count"), converted=("converted", "sum"))
    )
    funnel_origin["conversion_rate_pct"] = (funnel_origin["converted"] / funnel_origin["mqls"] * 100).round(2)
    funnel_origin = funnel_origin.sort_values("conversion_rate_pct", ascending=True)
    funnel_origin.to_csv(TABLES_DIR / "funnel_by_origin.csv", index=False)

    rev_copy = reviews.copy()
    rev_copy["has_message"] = rev_copy["review_message"].notna() & (rev_copy["review_message"].astype(str).str.strip() != "")
    rev_copy["has_title"] = rev_copy["review_title"].notna() & (rev_copy["review_title"].astype(str).str.strip() != "")
    rev_copy["has_any_text"] = rev_copy["has_message"] | rev_copy["has_title"]
    rev_by_score = rev_copy.groupby("review_score", as_index=False).agg(
        total_reviews=("review_key", "count"),
        pct_with_text=("has_any_text", lambda s: round(float(s.mean() * 100), 2)),
        pct_with_message=("has_message", lambda s: round(float(s.mean() * 100), 2)),
    )
    rev_by_score.to_csv(TABLES_DIR / "reviews_by_score.csv", index=False)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    axes[0].barh(funnel_origin["origin"], funnel_origin["conversion_rate_pct"], color="#d97706")
    axes[0].set_title("Marketing Funnel Conversion Rate by Origin (%)")
    axes[0].set_xlabel("Closed Deal Conversion Rate (%)")

    axes[1].bar(rev_by_score["review_score"], rev_by_score["pct_with_text"], color="#6366f1")
    axes[1].set_title("Share of Reviews Containing Written Text by Star Score")
    axes[1].set_xlabel("Review Score (Stars)")
    axes[1].set_ylabel("Reviews with Title or Message (%)")
    axes[1].set_xticks([1, 2, 3, 4, 5])
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "06_funnel_and_review_text.png")
    plt.close(fig)

    # Extra metrics for summary JSON
    active_funnel_sellers = int(deals["seller_id"].isin(items["seller_id"]).sum())
    voucher_orders = set(payments.loc[payments["payment_type"] == "voucher", "order_id"])
    ord_pay_gmv = order_rev.copy()
    ord_pay_gmv["has_voucher"] = ord_pay_gmv["order_id"].isin(voucher_orders)

    extra = {
        "total_gmv_brl": round(float(order_rev["gmv"].sum()), 2),
        "total_item_revenue_brl": round(float(order_rev["items_price"].sum()), 2),
        "total_freight_brl": round(float(order_rev["freight_total"].sum()), 2),
        "avg_order_gmv_brl": round(float(order_rev["gmv"].mean()), 2),
        "median_order_gmv_brl": round(float(order_rev["gmv"].median()), 2),
        "top_month": monthly.sort_values("order_count", ascending=False).iloc[0].to_dict(),
        "distance_km_median": round(float(valid_geo["distance_km"].median()), 2),
        "distance_km_mean": round(float(valid_geo["distance_km"].mean()), 2),
        "distance_freight_pearson_r": round(dist_corr, 4),
        "review_mean_on_time": round(float(timing_stats.loc["On Time", "mean"]), 3),
        "review_mean_late": round(float(timing_stats.loc["Late", "mean"]), 3),
        "dissatisfied_rate_pct": round(float((reviews["review_score"] <= 2).mean() * 100), 2),
        "dissatisfied_with_text_pct": round(float(rev_copy.loc[rev_copy["review_score"] <= 2, "has_any_text"].mean() * 100), 2),
        "satisfied_with_text_pct": round(float(rev_copy.loc[rev_copy["review_score"] >= 4, "has_any_text"].mean() * 100), 2),
        "voucher_order_count": int(ord_pay_gmv["has_voucher"].sum()),
        "voucher_order_avg_gmv": round(float(ord_pay_gmv.loc[ord_pay_gmv["has_voucher"], "gmv"].mean()), 2),
        "non_voucher_order_avg_gmv": round(float(ord_pay_gmv.loc[~ord_pay_gmv["has_voucher"], "gmv"].mean()), 2),
        "mql_total": int(len(leads)),
        "closed_deals_total": int(len(deals)),
        "funnel_conversion_pct": round(float(len(deals) / len(leads) * 100), 2),
        "funnel_sellers_with_sales": active_funnel_sellers,
        "state_corr_gdp_pc_vs_orders_per_100k": round(
            float(st_merged["gdp_per_capita_brl"].corr(st_merged["orders_per_100k_pop"])), 4
        ),
        "state_corr_internet_vs_orders_per_100k": round(
            float(st_merged["internet_usage_pct"].corr(st_merged["orders_per_100k_pop"])), 4
        ),
        "state_corr_idhm_vs_orders_per_100k": round(
            float(st_merged["idhm_2010"].corr(st_merged["orders_per_100k_pop"])), 4
        ),
    }
    return extra


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    tables = load_all()
    audit_df = audit_tables(tables)
    audit_df.to_csv(TABLES_DIR / "table_audit.csv", index=False)

    order_summary, orders, delivered = analyze_orders_and_quality(tables)
    business_summary = make_charts(tables, orders, delivered)

    full_summary = {
        "order_and_quality": order_summary,
        "business_and_enrichment": business_summary,
    }
    with open(EDA_DIR / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(full_summary, f, indent=2)

    print("EDA completed. Summary saved to 03_eda/eda_summary.json")


if __name__ == "__main__":
    main()
