from pathlib import Path
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
LOCALIZED_DIR = ROOT_DIR / "localized"
ENRICHED_DIR = ROOT_DIR / "enriched"
OUT_DIR = ROOT_DIR / "datasets_ready"


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    lat1_r, lon1_r, lat2_r, lon2_r = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2_r - lat1_r
    dlon = lon2_r - lon1_r
    a = np.sin(dlat / 2.0) ** 2 + np.cos(lat1_r) * np.cos(lat2_r) * np.sin(dlon / 2.0) ** 2
    return 2.0 * r * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def build_holiday_lookup(holidays: pd.DataFrame) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    mandatory = holidays[holidays["is_mandatory"]].copy()
    mandatory["dt64"] = pd.to_datetime(mandatory["date"]).values.astype("datetime64[D]")

    nat_dates = np.sort(mandatory.loc[mandatory["scope"] == "national", "dt64"].unique())
    state_dates = {}
    for st, grp in mandatory[mandatory["scope"] == "state"].groupby("state_code"):
        state_dates[st] = np.sort(grp["dt64"].unique())
    return nat_dates, state_dates


def count_holidays_in_window(start_arr, end_arr, states_arr, nat_dates, state_dates):
    n = len(start_arr)
    nat_counts = np.zeros(n, dtype=int)
    st_counts = np.zeros(n, dtype=int)
    tot_counts = np.zeros(n, dtype=int)

    valid = (~pd.isna(start_arr)) & (~pd.isna(end_arr)) & (end_arr >= start_arr)
    idx_valid = np.where(valid)[0]

    for i in idx_valid:
        s = start_arr[i]
        e = end_arr[i]
        n_hits = nat_dates[(nat_dates >= s) & (nat_dates <= e)]
        nat_counts[i] = len(n_hits)

        st_arr = state_dates.get(states_arr[i])
        if st_arr is not None and len(st_arr) > 0:
            s_hits = st_arr[(st_arr >= s) & (st_arr <= e)]
            st_counts[i] = len(s_hits)
            tot_counts[i] = len(np.union1d(n_hits, s_hits))
        else:
            tot_counts[i] = len(n_hits)

    return nat_counts, st_counts, tot_counts


def load_inputs():
    orders = pd.read_csv(LOCALIZED_DIR / "orders.csv")
    for c in [
        "purchase_timestamp",
        "approved_at",
        "delivered_carrier_date",
        "delivered_customer_date",
        "estimated_delivery_date",
    ]:
        orders[c] = pd.to_datetime(orders[c], errors="coerce")

    items = pd.read_csv(LOCALIZED_DIR / "order_items.csv")
    payments = pd.read_csv(LOCALIZED_DIR / "order_payments.csv")
    reviews = pd.read_csv(LOCALIZED_DIR / "order_reviews.csv")
    customers = pd.read_csv(LOCALIZED_DIR / "customers.csv", dtype={"zip_code_prefix": str})
    sellers = pd.read_csv(LOCALIZED_DIR / "sellers.csv", dtype={"zip_code_prefix": str})
    products = pd.read_csv(LOCALIZED_DIR / "products.csv")
    geo = pd.read_csv(LOCALIZED_DIR / "geolocation.csv", dtype={"zip_code_prefix": str})
    leads = pd.read_csv(LOCALIZED_DIR / "marketing_leads.csv")
    deals = pd.read_csv(LOCALIZED_DIR / "closed_deals.csv")
    socio = pd.read_csv(ENRICHED_DIR / "brazil_state_socioeconomic_2016_2018.csv")
    holidays = pd.read_csv(ENRICHED_DIR / "brazil_holidays_2016_2018.csv")

    return {
        "orders": orders,
        "items": items,
        "payments": payments,
        "reviews": reviews,
        "customers": customers,
        "sellers": sellers,
        "products": products,
        "geo": geo,
        "leads": leads,
        "deals": deals,
        "socio": socio,
        "holidays": holidays,
    }


def build_stats_orders(data: dict) -> pd.DataFrame:
    orders = data["orders"].copy()
    items = data["items"]
    payments = data["payments"]
    reviews = data["reviews"]
    customers = data["customers"]
    sellers = data["sellers"]
    products = data["products"]
    geo = data["geo"]
    deals = data["deals"]
    socio = data["socio"]
    holidays = data["holidays"]

    geo_clean = geo[
        geo["latitude"].between(-34.0, 6.0) & geo["longitude"].between(-74.5, -34.0)
    ][["zip_code_prefix", "latitude", "longitude"]]

    # Enrich item-level with product dimensions, seller info, and seller/customer distances
    items_ext = (
        items.merge(
            products[
                [
                    "product_id",
                    "product_category_name",
                    "product_weight_g",
                    "product_length_cm",
                    "product_height_cm",
                    "product_width_cm",
                ]
            ],
            on="product_id",
            how="left",
        )
        .merge(
            sellers[["seller_id", "zip_code_prefix", "seller_state_code", "seller_region"]],
            on="seller_id",
            how="left",
        )
        .merge(geo_clean, on="zip_code_prefix", how="left")
        .rename(columns={"latitude": "sell_lat", "longitude": "sell_lng"})
    )
    items_ext["item_volume_cm3"] = (
        items_ext["product_length_cm"] * items_ext["product_height_cm"] * items_ext["product_width_cm"]
    )

    ord_cust_geo = orders[["order_id", "customer_id"]].merge(
        customers[
            [
                "customer_id",
                "customer_unique_id",
                "zip_code_prefix",
                "customer_city",
                "customer_state_code",
                "customer_region",
            ]
        ],
        on="customer_id",
        how="left",
    ).merge(geo_clean, on="zip_code_prefix", how="left").rename(
        columns={"latitude": "cust_lat", "longitude": "cust_lng", "zip_code_prefix": "customer_zip_prefix"}
    )

    items_ext = items_ext.merge(
        ord_cust_geo[["order_id", "cust_lat", "cust_lng"]], on="order_id", how="left"
    )
    items_ext["distance_km"] = np.where(
        items_ext[["sell_lat", "sell_lng", "cust_lat", "cust_lng"]].notna().all(axis=1),
        haversine_km(items_ext["sell_lat"], items_ext["sell_lng"], items_ext["cust_lat"], items_ext["cust_lng"]),
        np.nan,
    )

    # Order-level item aggregation (primary seller = seller of item_number 1 / highest price)
    items_sorted = items_ext.sort_values(["order_id", "price", "item_number"], ascending=[True, False, True])
    primary_seller = items_sorted.drop_duplicates("order_id")[
        ["order_id", "seller_id", "seller_state_code", "seller_region", "product_category_name"]
    ].rename(columns={"seller_id": "primary_seller_id", "product_category_name": "primary_category"})

    item_agg = items_ext.groupby("order_id", as_index=False).agg(
        item_count=("item_number", "count"),
        unique_sellers_count=("seller_id", "nunique"),
        unique_categories_count=("product_category_name", "nunique"),
        items_price_brl=("price", "sum"),
        freight_value_brl=("freight_value", "sum"),
        total_weight_g=("product_weight_g", "sum"),
        total_volume_cm3=("item_volume_cm3", "sum"),
        mean_distance_km=("distance_km", "mean"),
        max_distance_km=("distance_km", "max"),
    )
    item_agg["order_gmv_brl"] = (item_agg["items_price_brl"] + item_agg["freight_value_brl"]).round(2)
    item_agg["freight_to_price_ratio"] = np.where(
        item_agg["items_price_brl"] > 0,
        (item_agg["freight_value_brl"] / item_agg["items_price_brl"]).round(4),
        np.nan,
    )

    # Payment aggregation (separating voucher vs non-voucher revenue)
    pay = payments.copy()
    pay["voucher_val"] = np.where(pay["payment_type"] == "voucher", pay["payment_value"], 0.0)
    pay["non_voucher_val"] = np.where(pay["payment_type"] != "voucher", pay["payment_value"], 0.0)
    pay_sorted = pay.sort_values(["order_id", "payment_value", "payment_sequence"], ascending=[True, False, True])
    primary_pay = pay_sorted.drop_duplicates("order_id")[["order_id", "payment_type"]].rename(
        columns={"payment_type": "primary_payment_type"}
    )

    pay_agg = pay.groupby("order_id", as_index=False).agg(
        payment_rows_count=("payment_sequence", "count"),
        total_payment_brl=("payment_value", "sum"),
        voucher_payment_brl=("voucher_val", "sum"),
        non_voucher_payment_brl=("non_voucher_val", "sum"),
        max_installments=("installments", "max"),
        has_credit_card=("payment_type", lambda s: int((s == "credit_card").any())),
        has_bank_slip=("payment_type", lambda s: int((s == "bank_slip").any())),
        has_voucher=("payment_type", lambda s: int((s == "voucher").any())),
    )

    # Review aggregation (handle orders with >1 review by taking latest creation date)
    rev_sorted = reviews.sort_values(["order_id", "review_creation_date", "review_key"], ascending=[True, False, False])
    rev_dedup = rev_sorted.drop_duplicates("order_id").copy()
    rev_dedup["has_review_text"] = (
        rev_dedup["review_title"].notna() | rev_dedup["review_message"].notna()
    ).astype(int)
    rev_dedup["is_dissatisfied"] = (rev_dedup["review_score"] <= 2).astype(int)
    rev_cols = rev_dedup[["order_id", "review_score", "is_dissatisfied", "has_review_text"]]

    # Assemble main order-level frame
    df = (
        orders.merge(ord_cust_geo.drop(columns=["customer_id"]), on="order_id", how="left")
        .merge(item_agg, on="order_id", how="left")
        .merge(primary_seller, on="order_id", how="left")
        .merge(pay_agg, on="order_id", how="left")
        .merge(primary_pay, on="order_id", how="left")
        .merge(rev_cols, on="order_id", how="left")
    )

    df["purchase_year"] = df["purchase_timestamp"].dt.year
    df["purchase_month"] = df["purchase_timestamp"].dt.month
    df["purchase_dow"] = df["purchase_timestamp"].dt.dayofweek
    df["purchase_hour"] = df["purchase_timestamp"].dt.hour

    df["approval_hours"] = (df["approved_at"] - df["purchase_timestamp"]).dt.total_seconds() / 3600.0
    df["seller_dispatch_days"] = (df["delivered_carrier_date"] - df["approved_at"]).dt.total_seconds() / 86400.0
    df["carrier_transit_days"] = (
        df["delivered_customer_date"] - df["delivered_carrier_date"]
    ).dt.total_seconds() / 86400.0
    df["actual_delivery_days"] = (
        df["delivered_customer_date"] - df["purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    df["estimated_lead_days"] = (
        df["estimated_delivery_date"] - df["purchase_timestamp"]
    ).dt.total_seconds() / 86400.0
    df["delay_days"] = (
        df["delivered_customer_date"] - df["estimated_delivery_date"]
    ).dt.total_seconds() / 86400.0
    df["is_late"] = np.where(
        df["delivered_customer_date"].notna() & df["estimated_delivery_date"].notna(),
        (df["delivered_customer_date"] > df["estimated_delivery_date"]).astype(float),
        np.nan,
    )

    df["is_same_state"] = np.where(
        df["customer_state_code"].notna() & df["seller_state_code"].notna(),
        (df["customer_state_code"] == df["seller_state_code"]).astype(float),
        np.nan,
    )
    df["is_same_region"] = np.where(
        df["customer_region"].notna() & df["seller_region"].notna(),
        (df["customer_region"] == df["seller_region"]).astype(float),
        np.nan,
    )

    funnel_sellers = set(deals["seller_id"].dropna())
    df["is_funnel_acquired_seller"] = df["primary_seller_id"].isin(funnel_sellers).astype(int)

    # Holiday counts during actual delivery window and expected delivery window
    nat_dates, state_dates = build_holiday_lookup(holidays)
    p_dates = df["purchase_timestamp"].values.astype("datetime64[D]")
    d_dates = df["delivered_customer_date"].values.astype("datetime64[D]")
    e_dates = df["estimated_delivery_date"].values.astype("datetime64[D]")
    st_arr = df["customer_state_code"].fillna("").values

    nat_act, st_act, tot_act = count_holidays_in_window(p_dates, d_dates, st_arr, nat_dates, state_dates)
    _, _, tot_est = count_holidays_in_window(p_dates, e_dates, st_arr, nat_dates, state_dates)

    df["actual_transit_national_holidays"] = nat_act
    df["actual_transit_state_holidays"] = st_act
    df["actual_transit_total_holidays"] = tot_act
    df["expected_window_total_holidays"] = tot_est

    # Merge customer state socio-economic indicators by year
    socio_sub = socio[
        [
            "year",
            "state_code",
            "population",
            "gdp_per_capita_brl",
            "gini_index",
            "internet_usage_pct",
            "unemployment_rate_pct",
            "idhm_2010",
        ]
    ].rename(
        columns={
            "year": "purchase_year",
            "state_code": "customer_state_code",
            "population": "cust_state_population",
            "gdp_per_capita_brl": "cust_state_gdp_per_capita_brl",
            "gini_index": "cust_state_gini_index",
            "internet_usage_pct": "cust_state_internet_usage_pct",
            "unemployment_rate_pct": "cust_state_unemployment_pct",
            "idhm_2010": "cust_state_idhm_2010",
        }
    )
    df = df.merge(socio_sub, on=["purchase_year", "customer_state_code"], how="left")

    return df


def build_ml_customer_segmentation(stats_df: pd.DataFrame) -> pd.DataFrame:
    # Exclude canceled/unavailable? Keep valid non-canceled orders for purchasing behavior,
    # or aggregate across all non-canceled orders; flag if customer only ever had canceled orders.
    valid = stats_df[~stats_df["order_status"].isin(["canceled", "unavailable"])].copy()
    snapshot_date = valid["purchase_timestamp"].max() + pd.Timedelta(days=1)

    cust = valid.groupby("customer_unique_id", as_index=False).agg(
        first_purchase=("purchase_timestamp", "min"),
        last_purchase=("purchase_timestamp", "max"),
        frequency_orders=("order_id", "nunique"),
        monetary_gmv_brl=("order_gmv_brl", "sum"),
        monetary_items_brl=("items_price_brl", "sum"),
        total_freight_brl=("freight_value_brl", "sum"),
        total_items=("item_count", "sum"),
        avg_order_gmv_brl=("order_gmv_brl", "mean"),
        avg_items_per_order=("item_count", "mean"),
        avg_weight_g=("total_weight_g", "mean"),
        avg_distance_km=("mean_distance_km", "mean"),
        distinct_categories=("primary_category", "nunique"),
        voucher_order_share=("has_voucher", "mean"),
        credit_card_order_share=("has_credit_card", "mean"),
        bank_slip_order_share=("has_bank_slip", "mean"),
        total_voucher_brl=("voucher_payment_brl", "sum"),
        avg_max_installments=("max_installments", "mean"),
        late_delivery_rate=("is_late", "mean"),
        avg_delay_days=("delay_days", "mean"),
        avg_review_score=("review_score", "mean"),
        dissatisfied_order_rate=("is_dissatisfied", "mean"),
        same_state_order_share=("is_same_state", "mean"),
        customer_state_code=("customer_state_code", "first"),
        customer_region=("customer_region", "first"),
        cust_state_gdp_per_capita_brl=("cust_state_gdp_per_capita_brl", "mean"),
        cust_state_internet_usage_pct=("cust_state_internet_usage_pct", "mean"),
        cust_state_idhm_2010=("cust_state_idhm_2010", "mean"),
    )

    cust["recency_days"] = (snapshot_date - cust["last_purchase"]).dt.total_seconds() / 86400.0
    cust["tenure_days"] = (cust["last_purchase"] - cust["first_purchase"]).dt.total_seconds() / 86400.0
    cust["freight_share_of_gmv"] = np.where(
        cust["monetary_gmv_brl"] > 0,
        (cust["total_freight_brl"] / cust["monetary_gmv_brl"]).round(4),
        np.nan,
    )
    cust["is_repeat_buyer"] = (cust["frequency_orders"] > 1).astype(int)
    return cust


def build_ml_review_dissatisfaction(data: dict) -> pd.DataFrame:
    reviews = data["reviews"].copy()
    orders = data["orders"][["order_id", "purchase_timestamp", "order_status"]].copy()

    df = reviews.merge(orders, on="order_id", how="left")
    title = df["review_title"].fillna("").astype(str).str.strip()
    msg = df["review_message"].fillna("").astype(str).str.strip()

    df["has_title"] = (title != "").astype(int)
    df["has_message"] = (msg != "").astype(int)
    df["has_any_text"] = ((df["has_title"] == 1) | (df["has_message"] == 1)).astype(int)
    df["combined_text"] = (title + " " + msg).str.strip()
    df["text_char_len"] = df["combined_text"].str.len()
    df["text_word_len"] = df["combined_text"].apply(lambda s: len(s.split()) if s else 0)
    df["is_dissatisfied"] = (df["review_score"] <= 2).astype(int)

    cols = [
        "review_key",
        "review_id",
        "order_id",
        "purchase_timestamp",
        "review_creation_date",
        "order_status",
        "review_score",
        "is_dissatisfied",
        "review_title",
        "review_message",
        "combined_text",
        "has_title",
        "has_message",
        "has_any_text",
        "text_char_len",
        "text_word_len",
    ]
    return df[cols]


def build_ml_delivery_delay(stats_df: pd.DataFrame) -> pd.DataFrame:
    # Only delivered orders with known actual and estimated dates; keep ONLY pre-shipment features.
    deliv = stats_df[
        (stats_df["order_status"] == "delivered")
        & stats_df["is_late"].notna()
        & stats_df["approved_at"].notna()
    ].copy()
    deliv["is_late"] = deliv["is_late"].astype(int)

    cols = [
        "order_id",
        "purchase_timestamp",
        "purchase_year",
        "purchase_month",
        "purchase_dow",
        "purchase_hour",
        "approval_hours",
        "estimated_lead_days",
        "expected_window_total_holidays",
        "item_count",
        "unique_sellers_count",
        "items_price_brl",
        "freight_value_brl",
        "freight_to_price_ratio",
        "total_weight_g",
        "total_volume_cm3",
        "mean_distance_km",
        "max_distance_km",
        "is_same_state",
        "is_same_region",
        "primary_category",
        "primary_payment_type",
        "customer_state_code",
        "customer_region",
        "seller_state_code",
        "seller_region",
        "is_funnel_acquired_seller",
        "cust_state_gdp_per_capita_brl",
        "cust_state_internet_usage_pct",
        "delay_days",
        "is_late",
    ]
    return deliv[cols]


def build_ml_funnel_conversion(data: dict) -> pd.DataFrame:
    leads = data["leads"].copy()
    deals = data["deals"][["mql_id", "seller_id", "won_date"]].copy()
    leads["first_contact_date"] = pd.to_datetime(leads["first_contact_date"], errors="coerce")

    df = leads.merge(deals, on="mql_id", how="left")
    df["is_converted"] = df["seller_id"].notna().astype(int)
    df["contact_year"] = df["first_contact_date"].dt.year
    df["contact_month"] = df["first_contact_date"].dt.month
    df["contact_dow"] = df["first_contact_date"].dt.dayofweek

    lp_counts = df["landing_page_id"].value_counts()
    df["landing_page_mql_volume"] = df["landing_page_id"].map(lp_counts)

    cols = [
        "mql_id",
        "first_contact_date",
        "contact_year",
        "contact_month",
        "contact_dow",
        "origin",
        "landing_page_id",
        "landing_page_mql_volume",
        "is_converted",
    ]
    return df[cols]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = load_inputs()

    stats_df = build_stats_orders(data)
    stats_df.to_csv(OUT_DIR / "stats_orders.csv", index=False, encoding="utf-8")
    print(f"Saved stats_orders.csv: {stats_df.shape}")

    cust_df = build_ml_customer_segmentation(stats_df)
    cust_df.to_csv(OUT_DIR / "ml_customer_segmentation.csv", index=False, encoding="utf-8")
    print(f"Saved ml_customer_segmentation.csv: {cust_df.shape}")

    rev_df = build_ml_review_dissatisfaction(data)
    rev_df.to_csv(OUT_DIR / "ml_review_dissatisfaction.csv", index=False, encoding="utf-8")
    print(f"Saved ml_review_dissatisfaction.csv: {rev_df.shape}")

    delay_df = build_ml_delivery_delay(stats_df)
    delay_df.to_csv(OUT_DIR / "ml_delivery_delay_prediction.csv", index=False, encoding="utf-8")
    print(f"Saved ml_delivery_delay_prediction.csv: {delay_df.shape}")

    funnel_df = build_ml_funnel_conversion(data)
    funnel_df.to_csv(OUT_DIR / "ml_funnel_conversion.csv", index=False, encoding="utf-8")
    print(f"Saved ml_funnel_conversion.csv: {funnel_df.shape}")


if __name__ == "__main__":
    main()
