from pathlib import Path
import re
import unicodedata
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
CLEANED_DIR = ROOT_DIR / "cleaned"
RAW_DIR = ROOT_DIR / "raw data" / "olist"
OUTPUT_DIR = ROOT_DIR / "localized"

# All 27 Brazilian federative units mapped to English names and macro-regions
BRAZIL_STATES = {
    "AC": ("Acre", "North"),
    "AL": ("Alagoas", "Northeast"),
    "AP": ("Amapa", "North"),
    "AM": ("Amazonas", "North"),
    "BA": ("Bahia", "Northeast"),
    "CE": ("Ceara", "Northeast"),
    "DF": ("Federal District", "Central-West"),
    "ES": ("Espirito Santo", "Southeast"),
    "GO": ("Goias", "Central-West"),
    "MA": ("Maranhao", "Northeast"),
    "MT": ("Mato Grosso", "Central-West"),
    "MS": ("Mato Grosso do Sul", "Central-West"),
    "MG": ("Minas Gerais", "Southeast"),
    "PA": ("Para", "North"),
    "PB": ("Paraiba", "Northeast"),
    "PR": ("Parana", "South"),
    "PE": ("Pernambuco", "Northeast"),
    "PI": ("Piaui", "Northeast"),
    "RJ": ("Rio de Janeiro", "Southeast"),
    "RN": ("Rio Grande do Norte", "Northeast"),
    "RS": ("Rio Grande do Sul", "South"),
    "RO": ("Rondonia", "North"),
    "RR": ("Roraima", "North"),
    "SC": ("Santa Catarina", "South"),
    "SP": ("Sao Paulo", "Southeast"),
    "SE": ("Sergipe", "Northeast"),
    "TO": ("Tocantins", "North"),
}

PAYMENT_TYPE_EN = {
    "boleto": "bank_slip",
    "credit_card": "credit_card",
    "debit_card": "debit_card",
    "voucher": "voucher",
    "not_defined": "not_defined",
}

# Fill categories missing from the original Kaggle translation file and fix known typos
CATEGORY_TRANSLATION_OVERRIDES = {
    "pc_gamer": "gaming_pc",
    "portateis_cozinha_e_preparadores_de_alimentos": "portable_kitchen_and_food_preparers",
}

CATEGORY_ENGLISH_TYPO_FIXES = {
    "home_confort": "home_comfort",
    "costruction_tools_tools": "construction_tools_tools",
    "costruction_tools_garden": "construction_tools_garden",
    "fashio_female_clothing": "fashion_female_clothing",
}

PORTUGUESE_PARTICLES = {"da", "de", "do", "das", "dos", "e"}


def strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def format_city_name(raw_city: object) -> str | None:
    if pd.isna(raw_city):
        return None

    city = str(raw_city).strip()
    if not city:
        return None

    city = strip_accents(city).lower()
    city = city.replace("´", "'").replace("`", "'")

    # Strip appended state/country info like "pinhais/pr" or "novo hamburgo, rio grande do sul, brasil"
    city = re.sub(r"\s*\([^)]*\)", "", city)
    city = re.split(r"\s*[/\\,]\s*", city)[0].strip()
    city = re.sub(r"\s+", " ", city)

    words = []
    for i, word in enumerate(city.split(" ")):
        if i > 0 and word in PORTUGUESE_PARTICLES:
            words.append(word)
        elif "'" in word:
            # Handle names like "d'oeste" -> "d'Oeste"
            parts = word.split("'")
            words.append(parts[0] + "'" + "'".join(p.capitalize() for p in parts[1:]))
        else:
            words.append(word.capitalize())
    return " ".join(words)


def build_category_mapping() -> tuple[pd.DataFrame, dict[str, str]]:
    cat_df = pd.read_csv(CLEANED_DIR / "product_categories.csv")

    # Cross-check against raw translation file if needed
    raw_trans_path = RAW_DIR / "product_category_name_translation.csv"
    if raw_trans_path.exists():
        raw_trans = pd.read_csv(raw_trans_path)
        raw_map = dict(zip(raw_trans["product_category_name"], raw_trans["product_category_name_english"]))
        cat_df["category_name_english"] = cat_df["category_name_english"].fillna(
            cat_df["category_name"].map(raw_map)
        )

    cat_df["category_name_english"] = cat_df.apply(
        lambda r: CATEGORY_TRANSLATION_OVERRIDES.get(r["category_name"], r["category_name_english"]),
        axis=1,
    )
    cat_df["category_name_english"] = cat_df["category_name_english"].replace(CATEGORY_ENGLISH_TYPO_FIXES)
    cat_df["category_label"] = cat_df["category_name_english"].str.replace("_", " ").str.title()

    cat_df = cat_df.rename(
        columns={
            "category_name": "category_name_pt",
            "category_name_english": "category_name_en",
        }
    )

    mapping = dict(zip(cat_df["category_name_pt"], cat_df["category_name_en"]))
    return cat_df, mapping


def localize_geolocation() -> tuple[pd.DataFrame, dict[str, str]]:
    geo = pd.read_csv(CLEANED_DIR / "geolocation.csv", dtype={"zip_code_prefix": str})
    geo["zip_code_prefix"] = geo["zip_code_prefix"].str.strip().str.zfill(5)
    geo["city"] = geo["city"].map(format_city_name)
    geo["state_code"] = geo["state"].str.strip().str.upper()
    geo["state_name"] = geo["state_code"].map(lambda s: BRAZIL_STATES[s][0])
    geo["region"] = geo["state_code"].map(lambda s: BRAZIL_STATES[s][1])
    geo["country"] = "Brazil"

    geo = geo[["zip_code_prefix", "latitude", "longitude", "city", "state_code", "state_name", "region", "country"]]
    zip_to_city = dict(zip(geo["zip_code_prefix"], geo["city"]))
    return geo, zip_to_city


def localize_customers(zip_to_city: dict[str, str]) -> pd.DataFrame:
    cust = pd.read_csv(CLEANED_DIR / "customers.csv", dtype={"zip_code_prefix": str})
    cust["zip_code_prefix"] = cust["zip_code_prefix"].str.strip().str.zfill(5)
    cust["customer_city"] = cust["customer_city"].map(format_city_name)

    # Prefer geolocation lookup if city looks malformed
    bad_mask = cust["customer_city"].isna() | cust["customer_city"].str.contains(r"[@]|^\d+$", regex=True, na=False)
    cust.loc[bad_mask, "customer_city"] = cust.loc[bad_mask, "zip_code_prefix"].map(zip_to_city)

    cust["customer_state_code"] = cust["customer_state"].str.strip().str.upper()
    cust["customer_state_name"] = cust["customer_state_code"].map(lambda s: BRAZIL_STATES[s][0])
    cust["customer_region"] = cust["customer_state_code"].map(lambda s: BRAZIL_STATES[s][1])
    cust["customer_country"] = "Brazil"

    return cust[
        [
            "customer_id",
            "customer_unique_id",
            "zip_code_prefix",
            "customer_city",
            "customer_state_code",
            "customer_state_name",
            "customer_region",
            "customer_country",
        ]
    ]


def localize_sellers(zip_to_city: dict[str, str]) -> pd.DataFrame:
    sellers = pd.read_csv(CLEANED_DIR / "sellers.csv", dtype={"zip_code_prefix": str})
    sellers["zip_code_prefix"] = sellers["zip_code_prefix"].str.strip().str.zfill(5)

    raw_city = sellers["seller_city"].astype(str).str.strip().str.lower()
    # Values like "sp", "sp / sp", "sbc", emails, or zip codes are not real city names
    unparseable = raw_city.str.contains(r"@|^\d+$|^sp(?:\s*/.*)?$|^sbc(?:/.*)?$", regex=True, na=True)

    sellers["seller_city"] = sellers["seller_city"].map(format_city_name)
    sellers.loc[unparseable, "seller_city"] = sellers.loc[unparseable, "zip_code_prefix"].map(zip_to_city)

    sellers["seller_state_code"] = sellers["seller_state"].str.strip().str.upper()
    sellers["seller_state_name"] = sellers["seller_state_code"].map(lambda s: BRAZIL_STATES[s][0])
    sellers["seller_region"] = sellers["seller_state_code"].map(lambda s: BRAZIL_STATES[s][1])
    sellers["seller_country"] = "Brazil"

    return sellers[
        [
            "seller_id",
            "zip_code_prefix",
            "seller_city",
            "seller_state_code",
            "seller_state_name",
            "seller_region",
            "seller_country",
        ]
    ]


def localize_products(cat_map: dict[str, str]) -> pd.DataFrame:
    products = pd.read_csv(CLEANED_DIR / "products.csv")
    unmapped = set(products["product_category_name"].dropna()) - set(cat_map)
    if unmapped:
        raise ValueError(f"Unmapped product categories found: {unmapped}")

    products["product_category_name"] = products["product_category_name"].map(cat_map)
    return products


def localize_payments() -> pd.DataFrame:
    payments = pd.read_csv(CLEANED_DIR / "order_payments.csv")
    payments["payment_type"] = payments["payment_type"].replace(PAYMENT_TYPE_EN)
    return payments


def localize_closed_deals() -> pd.DataFrame:
    deals = pd.read_csv(CLEANED_DIR / "closed_deals.csv")
    deals["business_segment"] = deals["business_segment"].replace({"jewerly": "jewelry"})
    for col in ("has_company", "has_gtin"):
        deals[col] = deals[col].astype("Int64")
    return deals


def localize_reviews() -> pd.DataFrame:
    # Keep original Portuguese comment text intact for downstream TF-IDF modeling;
    # only normalize embedded newlines so CSV exports remain clean.
    reviews = pd.read_csv(CLEANED_DIR / "order_reviews.csv")
    for col in ("review_title", "review_message"):
        reviews[col] = reviews[col].apply(
            lambda x: re.sub(r"[\r\n]+", " ", str(x)).strip() if pd.notna(x) else x
        )
    return reviews


def pass_through_csv(filename: str) -> pd.DataFrame:
    return pd.read_csv(CLEANED_DIR / filename)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    cat_df, cat_map = build_category_mapping()
    geo_df, zip_to_city = localize_geolocation()
    customers_df = localize_customers(zip_to_city)
    sellers_df = localize_sellers(zip_to_city)
    products_df = localize_products(cat_map)
    payments_df = localize_payments()
    deals_df = localize_closed_deals()
    reviews_df = localize_reviews()

    outputs = {
        "product_categories.csv": cat_df,
        "geolocation.csv": geo_df,
        "customers.csv": customers_df,
        "sellers.csv": sellers_df,
        "products.csv": products_df,
        "order_payments.csv": payments_df,
        "closed_deals.csv": deals_df,
        "order_reviews.csv": reviews_df,
        "orders.csv": pass_through_csv("orders.csv"),
        "order_items.csv": pass_through_csv("order_items.csv"),
        "marketing_leads.csv": pass_through_csv("marketing_leads.csv"),
    }

    for name, df in outputs.items():
        out_path = OUTPUT_DIR / name
        df.to_csv(out_path, index=False, encoding="utf-8")
        print(f"Saved {name}: {df.shape[0]} rows, {df.shape[1]} cols")


if __name__ == "__main__":
    main()
