<div align="center">

# Olist Brazil — End-to-End E-Commerce Data Analytics & Machine Learning

### Quera Data Analytics Bootcamp — Final Capstone Project (Summer 1405 / 2026)

[![English](https://img.shields.io/badge/Language-English-0D5C4B?style=for-the-badge)](./README.md)
[![Persian](https://img.shields.io/badge/%D8%B2%D8%A8%D8%A7%D9%86-%D9%81%D8%A7%D8%B1%D8%B3%DB%8C-00A88F?style=for-the-badge)](./README.fa.md)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=flat-square&logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-6--Page%20Executive%20Dashboard-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-KMeans%20%7C%20NLP%20%7C%20HGB-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Status](https://img.shields.io/badge/Status-Completed-00A88F?style=flat-square)

**A fully reproducible, database-backed analytics, statistical inference, machine learning, and Power BI executive decision system built for a Brazilian online marketplace recovering from a post-2018 data shock.**

</div>

---

## Table of Contents

1. [Team & Mentorship](#team--mentorship)
2. [Business Scenario & Objectives](#business-scenario--objectives)
3. [Executive Snapshot (Key Verified Metrics)](#executive-snapshot-key-verified-metrics)
4. [Repository Architecture & Directory Tree](#repository-architecture--directory-tree)
5. [Phased Implementation Roadmap (Step-by-Step)](#phased-implementation-roadmap-step-by-step)
   - [Phase 0 — Raw Data Audit & MySQL Database (`olist_db`)](#phase-0--raw-data-audit--mysql-database-olist_db)
   - [Phase 1 — Portuguese-to-English Localization & Format Standardization](#phase-1--portuguese-to-english-localization--format-standardization)
   - [Phase 2 — External Socioeconomic & Holiday Data Enrichment](#phase-2--external-socioeconomic--holiday-data-enrichment)
   - [Phase 3 — Comprehensive Exploratory Data Analysis (EDA)](#phase-3--comprehensive-exploratory-data-analysis-eda)
   - [Phase 4 — Leakage-Free Feature Engineering & Task Datasets](#phase-4--leakage-free-feature-engineering--task-datasets)
   - [Phase 5 — Statistical Hypothesis Testing, Effect Sizes & 95% CIs](#phase-5--statistical-hypothesis-testing-effect-sizes--95-cis)
   - [Phase 6 — Machine Learning & Honest Temporal Evaluation](#phase-6--machine-learning--honest-temporal-evaluation)
   - [Phase 7 — 6-Page Executive Power BI Dashboard & Star Schema](#phase-7--6-page-executive-power-bi-dashboard--star-schema)
6. [Executive Action Plan (2019 Priorities)](#executive-action-plan-2019-priorities)
7. [How to Reproduce Locally](#how-to-reproduce-locally)
8. [Limitations & Analytical Guardrails](#limitations--analytical-guardrails)

---

## Team & Mentorship

**Quera Data Analytics Bootcamp — Summer 1405 (Group 6)**

| Role | Name |
|---|---|
| **Mentor** | **Arman Aghania** (آرمان آقانیا) |
| **Team Member** | **Erfan Pourahmadnejad** (عرفان پوراحمدنژاد) |
| **Team Member** | **Sara Solgi** (سارا سلگی) |
| **Team Member** | **Setayesh Yari** (ستایش یاری) |
| **Team Member** | **Mahdi Azadian** (مهدی آزادیان) |
| **Team Member** | **Mohammad Rostamnejad** (محمد رستم‌نژاد) |

---

## Business Scenario & Objectives

It is **January 2019**. Following an operational shock and partial data cutoff after August 2018, leadership of a Brazilian e-commerce marketplace (**Olist**) has hired our analytics team to audit all recoverable operational and marketing-funnel records (`Sep 2016 – Oct 2018`), answer targeted C-suite questions, and establish a trustworthy monitoring system for 2019.

Because management's external consultants are **skeptical**, every layer of this project obeys four strict engineering & scientific rules:

1. **Full Reproducibility:** Every cleaned table, enriched external dataset, statistical test, ML evaluation, and dashboard visual is script-driven and reproducible from raw files and MySQL.
2. **Database-Backed Workflow:** Normalized operational tables are stored in MySQL (`olist_db`) and consumed downstream via SQL extraction and Power Query M.
3. **English-Ready International Delivery:** Portuguese categories, Brazilian payment methods (`boleto`), CEP zip codes, accented cities, and state codes are standardized into clean English while preserving raw Portuguese review text for NLP.
4. **Scientific Honesty:** Separation of correlation from causation, explicit effect sizes and 95% confidence intervals (never p-values alone), strict leakage prevention, temporal splits for forecasting, and transparent model failure conditions.

---

## Executive Snapshot (Key Verified Metrics)

| Metric | Verified Value | Business Context |
|---|---:|---|
| **Total Orders** | `99,441` | `96,478` delivered (`97.0%`), abrupt post-Aug 2018 data cutoff |
| **Total GMV (BRL)** | `R$ 15.84M` | `R$ 13.59M` item revenue + `R$ 2.25M` freight (`14.2%` share) |
| **Unique Customers** | `96,096` | Only **`3.12%`** (`2,997`) repeat buyers — severe retention bottleneck |
| **Late Delivery Rate** | `8.11%` | `7,826` late delivered orders; swings from `1.4%` (Jun 18) to `21.4%` (Mar 18) |
| **Average Review Score** | `4.09 ★` | On-Time `4.29 ★` vs Late `2.57 ★` (**`-1.73 ★` drop**, `5.86x` dissatisfaction RR) |
| **Seller Acquisition Funnel** | `8,000 → 842 → 380` | `10.53%` MQL-to-deal conversion; `54.9%` (`462/842`) won sellers have `0` recorded sales |
| **Top Macro Correlate (IBGE)** | `r = 0.843` | State e-commerce penetration (`orders/100k`) vs `IDHM` (`GDP/c r = 0.779`, `Internet r = 0.751`) |
| **NLP Triage Model (Q2)** | `PR-AUC 0.883` | `F1 = 0.833`; Top-10% queue gives `3.67x` lift (`93.1%` dissatisfied); Top-30% captures `90.8%` |
| **Delay Forecast Model (Q3)** | `PR-AUC 0.083` | Honest temporal future test (`1.46x` lift vs `0.053` base) vs inflated leaky random split (`0.335`) |

---

## Repository Architecture & Directory Tree

```text
Ecommerce-Data-Insights/
├── README.md                                  # English project documentation (this file)
├── README.fa.md                               # Full Persian documentation (RTL)
│
├── DataBase/
│   ├── Olist.ipynb                            # MySQL 8.0 database construction & integrity checks
│   ├── olist_db.7z                            # Compressed MySQL 8.0 database dump (olist_db)
│   └── diagram olist_db.png                   # Entity-Relationship Diagram (ERD)
│
├── raw_data/
│   ├── olist/                                 # 9 original Kaggle Olist CSVs (orders, items, payments, reviews, etc.)
│   └── marketing-funnel/                      # 2 original Marketing Funnel CSVs (MQLs & closed deals)
│
├── localized/                                 # 11 cleaned & English-localized CSVs (output of Phase 1)
│   ├── orders.csv, order_items.csv, order_payments.csv, order_reviews.csv
│   ├── customers.csv, sellers.csv, geolocation.csv
│   ├── products.csv, product_categories.csv
│   └── marketing_leads.csv, closed_deals.csv
│
├── enriched/                                  # External Brazilian datasets (output of Phase 2)
│   ├── brazil_state_socioeconomic_2016_2018.csv   # 81 x 11 (27 states x 3 years: IBGE SIDRA + Atlas Brasil IDHM)
│   ├── brazil_holidays_2016_2018.csv              # 219 x 8 (National + all 27 state holidays, movable Easter dates)
│   └── README.MD
│
├── dataframe/                                 # Task-ready analytical & ML datasets (output of Phase 4)
│   ├── stats_orders.csv                       # Order-level dataset for H1–H6 hypothesis testing
│   ├── ml_customer_segmentation.csv           # Customer-level behavioral dataset (Q1 — no review/repeat leakage)
│   ├── ml_review_dissatisfaction.csv          # Portuguese text + binary dissatisfaction label (Q2)
│   ├── ml_delivery_delay_prediction.csv       # Strict pre-shipment feature table with temporal split keys (Q3)
│   └── ml_funnel_conversion.csv               # MQL-to-deal funnel dataset
│
├── Scripts/
│   ├── extract_sql.py                         # Extracts normalized tables from MySQL olist_db
│   ├── 01_localization/
│   │   ├── translate_and_localize.py          # English localization, typo/CEP/accent/city standardization
│   │   └── localization_report.md             # Audit log & before/after metrics
│   ├── 02_enrichment/
│   │   ├── fetch_external_data.py             # Live IBGE SIDRA API, BrasilAPI & Wikipedia holiday scraper
│   │   └── enrichment_report.md               # Sources, coverage & validation report
│   ├── 03_eda/
│   │   ├── run_eda.py                         # Automated end-to-end EDA script
│   │   ├── eda_report.md                      # Narrative EDA findings
│   │   ├── eda_summary.json                   # Machine-readable verified KPI summary
│   │   ├── charts/                            # 6 publication-ready PNG diagnostic figures
│   │   └── tables/                            # 7 summary CSVs (monthly, state macro, category, funnel, etc.)
│   ├── 04_feature_engineering/
│   │   ├── build_task_datasets.py             # Builds all 5 leakage-audited datasets in dataframe/
│   │   └── feature_engineering_report.md      # Feature dictionary & leakage guardrails
│   └── 05_statistical_supplement/
│       ├── compute_effect_sizes_ci.py         # Cliff's delta, Spearman/Partial rho, RR/RD, 1000-iter Bootstrap CIs
│       ├── stats_hypothesis_summary.csv       # Consolidated H1–H6 summary table
│       └── effect_sizes_ci_report.md          # Consultant-grade statistical interpretation
│
├── statistical_analysis.ipynb                 # Formal hypothesis testing notebook (H1–H6)
├── Statistical chart/                         # Diagnostic plots from statistical hypothesis tests
├── ml.ipynb                                   # Machine Learning notebook (Q1 K-Means, Q2 NLP, Q3 Delay Risk)
├── ml_charts/                                 # 10 ML diagnostic & evaluation charts (PR-AUC, calibration, PCA)
├── powerbi_export_ml/                         # 30 exported ML evaluation tables powering Power BI
│
├── Notebooks/                                 # Unified Master Notebook + stage notebook guide
│   ├── Olist_Complete_End_to_End_Pipeline.ipynb   # All scripts & notebooks merged in execution order (246 cells)
│   └── README.md
│
├── PowerBI/
│   ├── main.pbix                              # Final 6-page native Power BI Desktop executive dashboard
│   ├── olist_executive_theme.json             # Official schema-validated Power BI theme (0 schema errors)
│   ├── all_measures.tmdl                      # 54 formatted DAX measures across 7 display folders (TMDL View)
│   ├── dax_measures.dax                       # Full DAX measure definitions
│   ├── powerquery_from_db/                    # Fast MySQL / CleanedCSV Power Query M scripts (fnLoadSource)
│   ├── powerquery_scripts/                    # Raw-file Power Query M transformation scripts
│   ├── ml_tables/                             # 30 exported ML summary tables powering Pages 5 & 6
│   ├── tables_ready/                          # Segment profiles, hypothesis summary & executive action roadmap
│   ├── mockups/                               # Live screenshots of all 6 final Power BI dashboard pages
│   ├── dashboard_blueprint.md                 # Visual-by-visual specification
│   ├── powerbi_powerquery_cleaning_guide.md   # Star Schema & Power Query documentation
│   └── POWERBI_STEP_BY_STEP_GUIDE.md          # Full implementation playbook
│
└── docs/
    └── PROJECT_STORYTELLING.md                # 6-act executive storytelling guide & 5-minute defense pitch
```

---

## Phased Implementation Roadmap (Step-by-Step)

### Phase 0 — Raw Data Audit & MySQL Database (`olist_db`)
- Audited all **11 raw CSV tables** (`9` Olist transactional tables + `2` Marketing Funnel tables), resolving primary/foreign key anomalies (such as `1,000,163` duplicated geolocation zip-prefix rows aggregated down to `19,015` unique CEP prefixes).
- Designed and populated the normalized **MySQL 8.0** database (`DataBase/olist_db.7z`), documented with an ERD (`DataBase/diagram olist_db.png`), and provided `Scripts/extract_sql.py` so every downstream workflow pulls consistently from the database layer.

<div align="center">
  <img src="DataBase/diagram%20olist_db.png" alt="Olist Relational Database ERD" width="760"/>
</div>

---

### Phase 1 — Portuguese-to-English Localization & Format Standardization
**Script:** [`Scripts/01_localization/translate_and_localize.py`](Scripts/01_localization/translate_and_localize.py) | **Report:** [`localization_report.md`](Scripts/01_localization/localization_report.md)

- Translated **`19,784`** Brazilian payment entries from `boleto` → **`bank_slip`**.
- Added **`2`** missing Portuguese categories absent from Kaggle's translation table (`pc_gamer` → `gaming_pc`, `portateis_cozinha_e_preparadores_de_alimentos` → `portable_kitchen_and_food_preparers`).
- Fixed **`4`** original Kaggle English typos (`home_confort`, `costruction_tools_tools`, `costruction_tools_garden`, `fashio_female_clothing`) plus **`8`** `jewerly` → `jewelry` entries in `closed_deals`.
- Standardized Brazilian **5-digit CEP zip codes** with leading zeros, stripped Portuguese diacritics (`geolocation` unique cities `5,955 → 5,770`), recovered **`32`** malformed seller cities (e.g., `sp`, `sbc`, zip codes, emails — `611 → 585`), and enriched all location tables with English `state_name`, `region`, and `country = Brazil`.
- **Intentionally preserved** Portuguese `order_reviews` text (with newlines collapsed) to keep NLP tokenization faithful to real customer language.

---

### Phase 2 — External Socioeconomic & Holiday Data Enrichment
**Script:** [`Scripts/02_enrichment/fetch_external_data.py`](Scripts/02_enrichment/fetch_external_data.py) | **Report:** [`enrichment_report.md`](Scripts/02_enrichment/enrichment_report.md)

To earn full bonus rigor and test macroeconomic & calendar drivers, we built a live automated fetcher producing two zero-null external tables:
1. **`enriched/brazil_state_socioeconomic_2016_2018.csv` (`81 × 11`, 0 nulls):** Pulls live official data from **IBGE SIDRA API** (Tables `6579` Population, `5938` State GDP & GDP/capita, `7435` Gini Index, `7336` Internet Usage %, `4099` Unemployment %) across all **27 Brazilian states × 3 years (2016–2018)**, joined with **Atlas Brasil** `idhm_2010` (Municipal Human Development Index).
2. **`enriched/brazil_holidays_2016_2018.csv` (`219 × 8`, 0 nulls):** Combines **BrasilAPI** national holidays with scraped **Wikipedia** state holidays across all 27 states, computing movable Easter-anchored dates (e.g., RJ Carnival, MG Maundy Thursday, ES Nossa Senhora da Penha, PA Círio de Nazaré) with an `is_mandatory` indicator.

---

### Phase 3 — Comprehensive Exploratory Data Analysis (EDA)
**Script:** [`Scripts/03_eda/run_eda.py`](Scripts/03_eda/run_eda.py) | **Report:** [`eda_report.md`](Scripts/03_eda/eda_report.md)

- Generated **7 summary tables** (`Scripts/03_eda/tables/`) and **6 diagnostic charts** (`Scripts/03_eda/charts/`).
- Uncovered the **Nov 2017 Black Friday peak** (`7,544` orders, `R$ 1.18M`), **H1 2018 growth plateau** (`~6.5k` orders/month), **post-Aug 2018 data cutoff**, **`96.9%` one-time customer base**, **Northeast & RJ carrier delay concentration** (`13%–23%` late rate), and strong state-level macro correlations (`IDHM r = 0.8426`, `GDP/capita r = 0.7788`, `Internet r = 0.7508`).

<div align="center">
  <img src="Scripts/03_eda/charts/01_monthly_orders_revenue.png" alt="Monthly Orders and Revenue" width="48%"/>
  <img src="Scripts/03_eda/charts/04_delivery_delay_vs_review.png" alt="Delivery Delay vs Review Score" width="48%"/>
</div>

---

### Phase 4 — Leakage-Free Feature Engineering & Task Datasets
**Script:** [`Scripts/04_feature_engineering/build_task_datasets.py`](Scripts/04_feature_engineering/build_task_datasets.py) | **Report:** [`feature_engineering_report.md`](Scripts/04_feature_engineering/feature_engineering_report.md)

Constructed **5 clean, task-specific datasets** in `dataframe/` with explicit **data-leakage firewalls**:
- `stats_orders.csv` — Order-level table joining Haversine seller-to-customer distance (`km`), seller dispatch vs carrier transit split (`days`), voucher flags, review outcomes, IBGE state indicators, and Brazilian holiday counts inside each order's delivery window.
- `ml_customer_segmentation.csv` — Purely purchase-behavior features (GMV, items, weight, distance, freight share, installments, payment shares, same-state share); **excludes** review scores and repeat flags during clustering so they serve as clean post-hoc validation targets.
- `ml_review_dissatisfaction.csv` — Combined Portuguese title + comment text with binary `is_dissatisfied` (`review_score <= 2`) target.
- `ml_delivery_delay_prediction.csv` — **Strict pre-shipment features only** (order approval, estimated lead days, distance, weight, category, region, IBGE macro, expected window holidays) — zero post-shipping timestamps allowed.
- `ml_funnel_conversion.csv` — MQL acquisition channel, landing page, contact timing, and deal-won indicators.

---

### Phase 5 — Statistical Hypothesis Testing, Effect Sizes & 95% CIs
**Script:** [`Scripts/05_statistical_supplement/compute_effect_sizes_ci.py`](Scripts/05_statistical_supplement/compute_effect_sizes_ci.py) | **Report:** [`effect_sizes_ci_report.md`](Scripts/05_statistical_supplement/effect_sizes_ci_report.md)

Beyond classical hypothesis tests and p-values (in `statistical_analysis.ipynb`), we computed **direction, non-parametric effect sizes, and 1,000-iteration bootstrap / Wilson 95% confidence intervals** (`seed = 42`) for all 6 business hypotheses:

| # | Business Question | Key Metric & Direction | Effect Size & 95% CI | Conclusion |
|---|---|---|---|---|
| **H1** | Do voucher orders generate higher GMV? | Mean `R$ 131.86` vs `R$ 161.72` (Net cash `R$ 37.43` vs `R$ 162.02`) | `Cliff's δ = -0.1304` (Net cash `δ = -0.7892`); Mean diff `R$ -29.86` `[-35.71, -24.01]`; `p = 1.0` | **Rejected** — vouchers do NOT lift basket size and heavily reduce cash collected |
| **H2** | Does distance increase freight cost? | Positive monotonic link across `km` and `BRL` | `Spearman ρ = 0.5852` `[0.5808, 0.5897]`; Weight-controlled `Partial ρ = 0.6576` | **Confirmed** — strong distance pricing effect even after controlling for weight |
| **H3** | Do late deliveries receive lower ratings? | Late `2.565 ★` vs On-Time `4.294 ★` (`-1.729 ★` drop) | `Cliff's δ = -0.5536`; Diff `[-1.766, -1.691]`; Dissat `RR = 5.86x` (`54.0%` vs `9.2%`) | **Strongly Confirmed** — #1 observable driver of 1–2★ ratings *(observational, non-causal)* |
| **H4** | Who causes delays: sellers or carriers? | Carrier transit `9.36 d` vs Seller dispatch `2.85 d` | Carrier slower in **`84.56%`** of orders (`Wilson CI [84.32%, 84.78%]`); Median diff `-4.95 d` | **Confirmed** — carrier corridors (not seller prep) are the true bottleneck |
| **H5** | Are funnel-acquired sellers higher quality? | Dissatisfaction `11.42%` vs `14.84%` (`Z = -6.28, p = 1.66e-10`) | `RD = -3.42 pp` `[-4.38, -2.46]`; `RR = 0.770` (`23%` lower relative risk) | **Confirmed** — funnel sellers outperform legacy sellers once activated |
| **H6** | Do Brazilian holidays raise late delivery rate? | `7.49%` late with holiday vs `8.88%` without | `RD = -1.39 pp` | **Inverse Observed** — Olist already pads estimated lead windows around holidays |

---

### Phase 6 — Machine Learning & Honest Temporal Evaluation
Implemented in `ml.ipynb` and exported to `PowerBI/ml_tables/`:

1. **Q1 — Customer Segmentation (`K-Means, k = 5`, `n = 94,983`):**
   - Outperformed rule-based baseline (`Test Silhouette = 0.247` vs `0.080`) using purchase-behavior features only.
   - Identified **Segment 4 (`High-Value Installment Buyers`, `27.9%` share)**: highest median basket (`R$ 206.86`), longest installments (`5`), highest repeat rate (`5.6%`), yet **worst dissatisfaction (`16.8%`)** — immediate VIP retention & logistics rescue priority.
   - Identified **Segment 0 (`Local Southeast Card Shoppers`, `23.6%`)**: highest satisfaction (`4.27 ★`, `10.6%` dissat) — prime target for low-cost repeat-purchase campaigns.

2. **Q2 — Review Dissatisfaction Detection & Ticket Triage (`TF-IDF + Logistic Regression`):**
   - Conceptually, each TF-IDF document vector has length equal to the **post-preprocessing vocabulary size** (`len(vectorizer.vocabulary_)` after unigram/bigram extraction and `min_df`/`max_df`/`max_features` filtering).
   - Achieved **`Test PR-AUC = 0.883`**, **`ROC-AUC = 0.961`**, **`F1 = 0.833`** (vastly beating constant `0.253` and keyword-rule `0.496` baselines).
   - **Operational Triage Impact:** Prioritizing the **Top-10%** highest-risk queue yields **`3.67x` lift** (`93.1%` precision); reviewing the **Top-30%** queue captures **`90.8%`** of all dissatisfied customers — and exposes noisy **5★ ratings hiding angry Portuguese complaints** (*"falso, quero dinheiro de volta"*).
   - **When NOT to Trust:** Empty/short comments (`57%` of reviews have no text), sarcasm, ambiguous 3★ reviews, or unvalidated domain shift to live support tickets.

3. **Q3 — Pre-Shipment Delivery Delay Prediction (`HistGradientBoostingClassifier`):**
   - Demonstrates why **temporal validation** is non-negotiable: a leaky **Random Split** inflated `PR-AUC` to **`0.335`** (`4×` illusion by leaking calendar strike/disruption shocks), whereas an honest **Future Temporal Split (May–Aug 2018)** achieved **`PR-AUC = 0.083`** (`1.46x` Top-10% lift, 95% CI `[1.17x, 1.74x]` vs `0.053` base rate).
   - Top pre-shipment predictors: `estimated_lead_days` (`+0.071`), `purchase_month`, `customer_state_code`, `cust_state_gdp_per_capita_brl`, and `mean_distance_km`.
   - **When NOT to Trust:** Unobserved external shocks (carrier strikes, sudden August late-rate spikes causing lift decay from `3.53x` in June to `0.80x` in August). Recommended **only** as a soft weekly Top-10% watchlist until live carrier & seller SLA feeds are integrated.

---

### Phase 7 — 6-Page Executive Power BI Dashboard & Star Schema
**File:** [`PowerBI/main.pbix`](PowerBI/main.pbix) ([Direct Download via Google Drive](https://drive.google.com/file/d/1NWgeX2mf5Rosp-VfPUpgeXle_F6xl8Gb/view)) | **Theme:** [`olist_executive_theme.json`](PowerBI/olist_executive_theme.json) | **DAX:** [`all_measures.tmdl`](PowerBI/all_measures.tmdl) | **Links:** [`download_links.txt`](PowerBI/download_links.txt)

Built 100% with **native Power BI visuals** (zero background-image hacks), **Power Query M** ingestion (`powerquery_from_db/` supporting both `MySQL` and `CleanedCSV` modes via `pSourceMode`), **16 verified Star Schema relationships**, and **54 formatted DAX measures** organized in 7 display folders:

| Page | Executive Focus | Core Visuals & Insights |
|---|---|---|
| **01 \| Executive Summary** | Company Health & Data Shock | 6 KPI cards, Monthly Orders vs GMV combo chart (Nov 2017 peak + Aug 2018 cutoff), Payment Mix donut, Top 10 English Categories, 2019 Priorities |
| **02 \| Logistics & Delays** | Carrier SLA & H2/H3/H4 | Monthly Late-Rate Area Chart (`8.11%` benchmark), On-Time vs Late Review Mix (`-1.73★`), Top 10 Late States (`>=300` orders), Top 10 Freight States, Causality Caveat |
| **03 \| Commercial & Macro** | Vouchers (H1) & IBGE Enrichment | Voucher vs Non-Voucher GMV (`TREATAS` DAX), IBGE 2017 Bubble Scatter (`Internet %` vs `Orders/100k`, sized by GMV), Enriched State Benchmark Table with Data Bars |
| **04 \| Seller Funnel** | Acquisition & Quality (H5) | 3-Stage Activation Funnel (`8,000 → 842 → 380`), Color-Coded Channel Conversion Rates, Funnel vs Other Seller Dissatisfaction (`11.42%` vs `14.84%`), Top 8 Segments |
| **05 \| Customer & NLP AI** | ML Q1 (K-Means) & ML Q2 (NLP) | 5 Behavioral Segment Profiles, Diverging Z-Score Matrix Heatmap, Risk-Decile Ticket Triage Combo Chart (`90.8%` Top-30% recall), Top 12 Predictive Portuguese Terms |
| **06 \| Delay Risk & Action Plan** | ML Q3 (Temporal) & 2019 Roadmap | Leaky Random (`0.335`) vs Honest Temporal (`0.083`) Split, HGB Permutation Importance, May–Aug 2018 Drift Chart, Full Executive Action Plan Table (Finding → Recommendation → Owner → Guardrail) |

#### Live Power BI Desktop Dashboard Screenshots (All 6 Pages)

<div align="center">
  <img src="PowerBI/mockups/page_01_executive_summary.png" alt="Page 1 — Executive Summary" width="49%"/>
  <img src="PowerBI/mockups/page_02_logistics_delays.png" alt="Page 2 — Logistics & Delays" width="49%"/>
  <br/>
  <img src="PowerBI/mockups/page_03_commercial_macro.png" alt="Page 3 — Commercial & Macro" width="49%"/>
  <img src="PowerBI/mockups/page_04_seller_funnel.png" alt="Page 4 — Seller Funnel" width="49%"/>
  <br/>
  <img src="PowerBI/mockups/page_05_customer_nlp_ai.png" alt="Page 5 — Customer & NLP AI" width="49%"/>
  <img src="PowerBI/mockups/page_06_delay_risk_action_plan.png" alt="Page 6 — Delay Risk & Action Plan" width="49%"/>
</div>

---

## Executive Action Plan (2019 Priorities)

| Priority | Domain | Key Finding | Actionable Recommendation | Owner | Limitation / Guardrail |
|:---:|---|---|---|---|---|
| **1** | **Operations & Logistics** | Late orders (`8.11%`) drop scores by `-1.73★` (`5.86x` dissat RR); carrier transit (`9.36d`) is `3.3x` slower than seller dispatch (`2.85d`). | Renegotiate carrier SLAs in RJ & Northeast (`AL/MA/PI/CE`) and adopt dynamic holiday-aware delivery promises. | **COO / Logistics Lead** | Observational link: faster delivery alone will not fix damaged or wrong items. |
| **2** | **Commercial & Pricing** | Voucher orders have lower GMV (`R$ 131.86` vs `R$ 161.72`) and much lower net cash (`R$ 37.43`). | Enforce minimum basket thresholds (`>= R$ 150`) on promo coupons and split refund credits into a separate `voucher_type`. | **CFO & CMO** | Current DB mixes promotional coupons with service-recovery credits. |
| **3** | **CRM & Retention** | Only `3.12%` repeat buyers; Segment 4 (`27.9%`, med `R$ 206.86`) has highest repeat (`5.6%`) but worst dissat (`16.8%`). | Launch VIP proactive tracking & carrier upgrade for Segment 4; target high-satisfaction Segment 0 (`4.27★`) for repeat campaigns. | **Head of CRM** | `97%` one-time base limits classical RFM; track monthly cohort retention in 2019. |
| **4** | **Customer Support (NLP)** | TF-IDF + LR detects dissatisfaction at `PR-AUC 0.883`; Top-30% captures `90.8%` of complaints and catches noisy 5★ angry text. | Deploy probability-ranked ticket triage to handle Top-30% highest-risk queues first. | **Customer Support Lead** | Validate on labelled support tickets first (domain shift); `57%` of reviews have no text. |
| **5** | **Marketplace Growth** | Funnel sellers have lower dissat (`11.42%` vs `14.84%`), yet `54.9%` (`462/842`) have `0` recorded orders. | Shift spend from Email (`3.0%`) to Paid/Organic Search (`~12%`); launch a 30-day seller onboarding playbook outside SP. | **Head of Seller Growth** | Late-2018 won deals had a shorter sales window before the Aug 2018 cutoff. |
| **6** | **Predictive Ops (Delay ML)** | Honest temporal HGB achieves modest `1.46x` lift (`PR-AUC 0.083`), far below leaky random split (`0.335`). | Use strictly as a soft weekly Top-10% watchlist; integrate live carrier APIs & seller SLA history before automating. | **Data Science & Ops** | Monitor weekly flagged share and retrain monthly; avoid fixed probability thresholds. |

---

## How to Reproduce Locally

### Prerequisites
- **Python 3.10+** (`pandas`, `numpy`, `scipy`, `statsmodels`, `scikit-learn`, `matplotlib`, `requests`, `beautifulsoup4`, `lxml`, `mysql-connector-python`)
- **MySQL 8.0** (optional if using pre-extracted `localized/` CSVs; required to run from `DataBase/olist_db.7z`)
- **Power BI Desktop** (2025/2026 release recommended for `Card (new)` and `TMDL View`)

### Step-by-Step Execution
> **One-File Option:** To inspect or run the entire end-to-end codebase (Phases 1–8, `246` cells with preserved outputs) in one place, open [`Notebooks/Olist_Complete_End_to_End_Pipeline.ipynb`](Notebooks/Olist_Complete_End_to_End_Pipeline.ipynb).

```bash
# 1. Localize raw/cleaned Portuguese tables into standardized English (localized/)
python Scripts/01_localization/translate_and_localize.py

# 2. Fetch live IBGE SIDRA, Atlas Brasil & Brazilian 27-state holidays (enriched/)
python Scripts/02_enrichment/fetch_external_data.py

# 3. Run full automated EDA (tables, charts, eda_summary.json)
python Scripts/03_eda/run_eda.py

# 4. Build all 5 leakage-audited analytical & ML datasets (dataframe/)
python Scripts/04_feature_engineering/build_task_datasets.py

# 5. Compute effect sizes & 1000-iteration bootstrap 95% confidence intervals (H1–H6)
python Scripts/05_statistical_supplement/compute_effect_sizes_ci.py

# 6. Open the 6-page Executive Dashboard in Power BI Desktop
# -> PowerBI/main.pbix (or download from Google Drive: https://drive.google.com/file/d/1NWgeX2mf5Rosp-VfPUpgeXle_F6xl8Gb/view)
```

---

## Limitations & Analytical Guardrails

- **Post-August 2018 Cutoff:** Order volume drops sharply after August 2018 due to incomplete data recovery; all trend interpretations explicitly separate pre-cutoff plateau from truncation artifacts.
- **Correlation vs. Causation:** All operational associations (e.g., late delivery → low ratings, holidays → lower late rates) are observational and must be validated via controlled operational pilots in 2019.
- **Voucher Ambiguity:** `payment_type = 'voucher'` conflates promotional coupons with customer-service refund credits — schema remediation (`voucher_type`) is recommended before changing pricing policy.
- **Model Drift & Coverage:** NLP covers only the `~43%` of reviews with written text, and pre-shipment delay prediction cannot foresee exogenous carrier strikes without live logistics telemetry.

---

<div align="center">
  Built with analytical rigor by <b>Group 6 — Quera Data Analytics Bootcamp (Summer 1405)</b>
</div>
