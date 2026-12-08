# نقشه جامع طراحی داشبورد مدیریتی Power BI (زبان داشبورد: انگلیسی)

این سند نقشه دقیق طراحی و پیاده‌سازی داشبورد مدیریتی را بر پایه تمام یافته‌های واقعی پروژه (`Database`، `Localization`، `Enrichment`، `EDA`، `Statistical Analysis` و `Machine Learning / powerbi_export_ml`) و با الهام از استایل مدرن و خوانای داشبوردهای نمونه (**METRICALIST Financial Overview** به عنوان ستون فقرات طراحی + **PwC Executive Insight Cards** از کالکشن Karokasb) ارائه می‌دهد.

> **فایل‌های آماده همراه این نقشه:**
> * تم آماده Power BI: `05_powerbi/olist_executive_theme.json` (در Power BI: `View → Themes → Browse for themes`)
> * کتابخانه کامل فرمول‌های DAX: `05_powerbi/dax_measures.dax`
> * راهنمای Power Query و Star Schema: `05_powerbi/powerbi_powerquery_cleaning_guide.md`

---

## ۱. هویت بصری و قوانین طراحی (الهام‌گرفته از METRICALIST + Karokasb)

### الف) پالت رنگی ثابت و معنایی (Semantic Color Palette)
برای جلوگیری از شلوغی بصری و ایجاد زبان رنگی یکپارچه برای مدیران و مشاوران شکاک:
* **نوار ناوبری سمت چپ (Left Sidebar):** سبز زمردی تیره **`#0D5C4B`** با متن سفید **`#FFFFFF`** و دکمه صفحه فعال به رنگ ذغالی **`#1E293B`**.
* **پس‌زمینه صفحه (Canvas):** خاکستری خنثی روشن **`#E6E9EC`** (مشابه METRICALIST برای تفکیک واضح کارت‌ها).
* **کارت‌ها و نمودارها (Cards):** سفید خالص **`#FFFFFF`** با گوشه‌های کمی گرد (`6px`)، حاشیه ظریف **`#D8DEE4`** و سایه ملایم.
* **رنگ‌های معنایی داده (ثابت در کل ۶ صفحه):**
  * **مثبت / درآمد / به‌موقع / رضایت:** سبز-فیروزه‌ای **`#00A88F`** و سبز تیره **`#0D5C4B`**
  * **منفی / ریسک / تاخیر / نارضایتی (`<=2★`) / لغو / واچر:** مرجانی-قرمز **`#E85D75`**
  * **هشدار / میانی / ۳ ستاره / فانل:** کهربایی **`#F59E0B`**
  * **خطوط درصد و میانگین / Baseline:** ذغالی **`#475569`** (خط‌چین برای Baseline و آستانه‌ها)
  * **دسته‌بندی ثانویه / بخش‌بندی مشتریان:** آبی کبالت **`#2563EB`** و بنفش ملایم **`#8B5CF6`**

### ب) چیدمان استاندارد هر صفحه (۱۶:۹ — `1280 × 720`)
* **ستون چپ ثابت (`210px` ≈ ۱۶٪ عرض، رنگ `#0D5C4B`):**
  1. لوگو/عنوان پروژه در بالا: **`OLIST BRAZIL`** و زیرعنوان **`Executive Analytics (2016–2018)`**
  2. فیلترهای سراسری (Global Slicers با Sync روی صفحات ۱ تا ۴):
     * `Year` (دکمه‌های افقی Tile: `2016 | 2017 | 2018`)
     * `Customer Region` (Dropdown: `Southeast, South, Northeast, Central-West, North`)
     * `Order Status` (Dropdown، پیش‌فرض همه یا `delivered`)
     * `Product Category` (Dropdown با ستون `category_label`)
  3. منوی دکمه‌های ناوبری بین ۶ صفحه (Page Navigator یا Bookmarks):
     * `01 | Executive Summary`
     * `02 | Logistics & Delays`
     * `03 | Commercial & Macro`
     * `04 | Seller Funnel`
     * `05 | Customer & NLP AI`
     * `06 | Delay Risk & Action Plan`
* **بخش اصلی صفحه (۳ ردیف منظم از بالا به پایین):**
  * **ردیف بالا (`~105px`):** نوار ۵ تا ۶ کارت KPI کلیدی (عدد بزرگ با واحد صریح مثل `R$ 15.84M` یا `8.11%` + زیرنویس مقایسه/هدف).
  * **ردیف میانی (`~290px`):** نمودارهای اصلی روند زمانی و پاسخ مستقیم به سوالات مدیران.
  * **ردیف پایین (`~265px`):** تحلیل تفکیکی (جدول/نقشه/ماتریس) + یک باکس ثابت **`Key Insights & Action Note`** در گوشه پایین-راست (الهام از PwC در Karokasb).

### پ) استاندارد واحدها و محورها (الزام صورت پروژه)
* واحد پولی در تمام عناوین و محورها: **`BRL (R$)`** (مثال: `Total GMV (R$)`، محور `Revenue (Million BRL)`).
* واحد مسافت: **`km`** (`Haversine Distance (km)`).
* واحد زمان: **`Days`** یا **`Hours`** (`Actual Delivery Time (Days)`).
* واحد امتیاز: **`Stars (1–5)`** (`Avg Review Score (1–5★)`).
* همه نمودارها دارای عنوان انگلیسی دقیق + زیرعنوان توضیحی کوتاه (Subtitle) شامل معیار و دوره زمانی باشند.

---

## ۲. معماری دقیق ۶ صفحه داشبورد (تک‌تک نمودارها، جداول و سوالات مدیران)

### صفحه ۱: `01 | Executive Summary` (نمای کلان مدیرعامل و هیئت‌مدیره)
* **پرسش کلیدی:** وضعیت کلی کسب‌وکار بین ۲۰۱۶ تا ۲۰۱۸ چیست، شوک داده کجا رخ داده، و مهم‌ترین ریسک‌های فوری ۲۰۱۹ کدام‌اند؟
* **نوار KPI بالا (۶ کارت):**
  1. `Total GMV (BRL)` → `R$ 15.84M` *(Sub: `R$ 13.59M Items + R$ 2.25M Freight`)*
  2. `Total Orders` → `99,441` *(Sub: `97.0% Delivered | 1.24% Canceled/Unavail.`)*
  3. `Unique Customers` → `96,096` *(Sub: `Repeat Buyer Rate: 3.12%` — رنگ هشدار `#E85D75`)*
  4. `Avg Order Value (BRL)` → `R$ 160.58` *(Sub: `Median: R$ 105.29`)*
  5. `Late Delivery Rate` → `8.11%` *(Sub: `7,826 Late Orders` — رنگ `#E85D75`)*
  6. `Avg Review Score` → `4.09 ★` *(Sub: `Dissatisfaction (<=2★): 14.69%`)*
* **ردیف میانی:**
  * **چپ (۶۵٪) — Combo Chart (`Line and Clustered Column`):**
    * عنوان: `Monthly Orders & Gross Merchandise Value (Sep 2016 – Oct 2018)`
    * محور X: `Dim_Date[Year_Month]`
    * ستون‌ها (سبز `#00A88F`): `[Total Orders]`
    * خط (ذغالی `#2D3436`): `[Total GMV (BRL)]`
    * *توضیح بصری (Callout/Annotation):* اشاره به اوج Black Friday در **`2017-11`** (`7,544` سفارش / `R$ 1.18M`) و افت ناگهانی پس از **`2018-08`** (به‌دلیل شوک داده: تنها ۱۶ سفارش در Sep 2018 و ۴ سفارش در Oct 2018).
  * **راست (۳۵٪) — Donut Chart:**
    * عنوان: `Payment Value Mix by Method (BRL)`
    * ستون: `Fact_Order_Payments[payment_type]` (با `bank_slip` به جای `boleto`)
    * مقدار: `[Total Payment Value (BRL)]`
    * نمایش برچسب درصد + مبلغ: `Credit Card 78.3%`, `Bank Slip 17.9%`, `Voucher 2.4%`, `Debit Card 1.4%`.
* **ردیف پایین:**
  * **چپ (۶۰٪) — Clustered Bar Chart (افقی):**
    * عنوان: `Top 10 Product Categories by Item Revenue (BRL)`
    * محور Y: `Dim_Products[category_label]`
    * محور X: `[Item Revenue (BRL)]` (با رنگ `#0D5C4B` و Data Labels: `Health Beauty R$ 1.26M`, `Watches Gifts R$ 1.21M`, `Bed Bath Table R$ 1.04M`, ...).
  * **راست (۴۰٪) — باکس متنی `Executive Diagnosis (Jan 2019)`:**
    * **Finding:** Growth plateaued in H1 2018 (~6.5k orders/mo) before the Aug 2018 data cutoff; repeat purchase rate is critically low (`3.12%`).
    * **Priority 1 (Operations):** Late deliveries (`8.11%`) strongly coincide with collapsed ratings (`2.57★` vs `4.29★`).
    * **Priority 2 (Growth):** Customer base is 96.9% one-time buyers; retention & logistics SLA fixes must precede discount spending.

---

### صفحه ۲: `02 | Logistics & Delays` (داشبورد مدیر عملیات و لجستیک)
* **پرسش‌های پاسخ‌داده‌شده:**
  * **Stats Q3:** آیا سفارش‌های با تاخیر امتیاز پایین‌تری می‌گیرند؟ (`4.29★` در برابر `2.57★`، `Mann-Whitney p < 0.001`)
  * **Stats Q2:** آیا افزایش فاصله فروشنده و مشتری هزینه ارسال را بالا می‌برد؟ (`Spearman r = 0.585`, `p < 0.001`)
  * **Stats Q4:** گلوگاه اصلی زمان تحویل فروشنده است یا شرکت حمل‌ونقل؟ (`Carrier Transit = 9.36d` در برابر `Seller Dispatch = 2.85d`, `p = 1.0` برای فرض برتری زمان فروشنده ← گلوگاه اصلی حمل‌ونقل است!)
* **نوار KPI بالا (۵ کارت):**
  1. `Late Delivery Rate` → `8.11%` (`7,826` orders)
  2. `Avg Review (On-Time)` → `4.29 ★` (سبز `#00A88F`)
  3. `Avg Review (Late)` → `2.57 ★` (مرجانی `#E85D75` — افت **`-1.73 ★`**)
  4. `Avg Seller Dispatch` → `2.85 Days` *(Median: `1.85 d`)*
  5. `Avg Carrier Transit` → `9.36 Days` *(Median: `7.11 d` — ۳.۳ برابر زمان فروشنده)*
* **ردیف میانی:**
  * **چپ (۵۵٪) — Line Chart با خط مرجع میانگین (`8.11%`):**
    * عنوان: `Monthly Late Delivery Rate (%) — Volatility & External Shocks`
    * داده: `Fact_Orders[purchase_date]` (یا `q3_late_rate_by_month.csv`)
    * نمایش قله‌های بحرانی: **`2017-11` (`14.3%` بلک فرایدی)**، **`2018-02` (`16.0%`)** و **`2018-03` (`21.4%` شوک لجستیکی/پستی)** و افت به **`1.4%`** در `2018-06`.
  * **راست (۴۵٪) — 100% Stacked Column / Clustered Column Chart:**
    * عنوان: `Review Star Distribution (%): On-Time vs Late Deliveries`
    * محور X: `1★` تا `5★` | سری‌ها: `On Time (#00A88F)` در برابر `Late (#E85D75)`
    * به وضوح نشان می‌دهد در سفارش‌های با تاخیر، سهم ۱ ستاره به شکل انفجاری بالا می‌رود.
* **ردیف پایین:**
  * **چپ (۳۵٪) — Filled Map / Shape Map (برزیل):**
    * عنوان: `Late Delivery Rate (%) by Customer State`
    * Location: `Dim_Customers[customer_state_name]` + `customer_country` (`Brazil`)
    * Color saturation: `[Late Delivery Rate (%)]` (از سبز `#00A88F` تا قرمز `#E85D75` برای ایالت‌های پرریسک مانند `AL 23.4%`, `MA 19.2%`, `PI 15.9%`, `CE 15.2%`, `RJ 13.3%`).
  * **وسط (۳۵٪) — Scatter Plot (`stats_orders.csv` / خلاصه ایالتی):**
    * عنوان: `Haversine Distance (km) vs Freight Cost (BRL) — Spearman r = 0.585`
    * محور X: `Distance Bin` یا `Avg Distance (km)` | محور Y: `Avg Freight (BRL)` | اندازه حباب: `Total Orders` | رنگ: `Customer Region`.
  * **راست (۳۰٪) — باکس متنی `Operations Recommendation & Caveat`:**
    * **Finding:** Carrier transit (`9.36d`) dominates seller dispatch (`2.85d`); late orders score `1.73★` lower.
    * **Action (Owner: COO):** Renegotiate carrier SLAs on Northeast & RJ corridors and switch delivery estimates to holiday-aware dynamic buffers.
    * **Limitation (Causality):** Association is strong, but shortening lead times alone does not guarantee higher ratings if product defects or damaged packaging remain unresolved.

---

### صفحه ۳: `03 | Commercial & Macro` (داشبورد مدیر مالی و بازاریابی + داده‌های IBGE/Atlas)
* **پرسش‌های پاسخ‌داده‌شده:**
  * **Stats Q1:** آیا استفاده از کد تخفیف (`Voucher`) درآمد بیشتری ایجاد کرده است؟ (**خیر:** میانگین GMV واچردار `R$ 131.86` و میانه `R$ 87.97` در برابر بدون واچر `R$ 161.72` و میانه `R$ 106.10`؛ `Mann-Whitney p = 1.0`).
  * **Enrichment Insight:** چگونه شاخص‌های اقتصادی-اجتماعی برزیل (`IBGE` و `Atlas Brasil`) نفوذ بازار در ۲۷ ایالت را توضیح می‌دهند؟ (`IDHM r = 0.843`, `GDP/capita r = 0.779`, `Internet r = 0.751`).
* **نوار KPI بالا (۵ کارت):**
  1. `Avg GMV (Voucher Orders)` → `R$ 131.86` *(مرجانی `#E85D75` — `R$ 29.86` کمتر!)*
  2. `Avg GMV (Non-Voucher)` → `R$ 161.72` *(سبز `#00A88F`)*
  3. `Voucher Orders` → `3,866` *(سهم `3.89%` کل سفارش‌ها؛ ارزش واچر `R$ 379.4k`)*
  4. `Avg Credit Installments` → `3.51` *(بخش قابل توجه سبدهای بزرگ اقساطی است)*
  5. `IDHM vs Penetration Corr.` → `r = 0.843` *(داده‌های IBGE 2017 + Atlas Brasil)*
* **ردیف میانی:**
  * **چپ (۴۵٪) — Clustered Column Chart (مقایسه مستقیم واچر):**
    * عنوان: `Order Value Comparison (BRL): Voucher vs Non-Voucher Orders`
    * مقایسه `Mean GMV` و `Median GMV` و `Net Non-Voucher Cash Payment` برای دو گروه `Has Voucher = Yes` در برابر `No`.
  * **راست (۵۵٪) — Bubble Scatter Chart (داده امتیازی IBGE & Atlas Brasil):**
    * عنوان: `State E-Commerce Penetration vs Socio-Economic Development (2017 IBGE)`
    * منبع: `state_performance_socioeconomic.csv` / `Dim_State_SocioEconomic`
    * محور X: `internet_usage_pct` (یا `gdp_per_capita_brl` با قابلیت تغییر با Field Parameter!)
    * محور Y: `orders_per_100k_pop`
    * اندازه حباب: `gmv_brl` | رنگ: `region` | برچسب ایالت (`SP`, `DF`, `RJ`, `MG`, `SC`, `RS`, `BA`, `MA`, `AM`).
* **ردیف پایین:**
  * **چپ (۶۵٪) — Matrix Table با Data Bars:**
    * عنوان: `Regional Performance & Macro Benchmark (27 States)`
    * ستون‌ها: `Region / State`, `Orders`, `GMV (BRL)`, `Avg Freight (BRL)`, `Late Rate (%)`, `GDP/Capita (BRL)`, `Internet (%)`, `IDHM`, `Orders / 100k Pop`.
  * **راست (۳۵٪) — باکس متنی `Commercial & Expansion Strategy`:**
    * **Finding:** Vouchers do not increase order GMV (`p = 1.0`, `R$ 131.86` vs `R$ 161.72`); SP + RJ + MG drive 66.6% of orders.
    * **Action (Owner: CMO & CFO):** Redesign voucher rules with minimum basket thresholds (`>= R$ 150`) to drive incremental spend; target high-IDHM / under-penetrated South & Central-West hubs (`DF`, `SC`, `PR`, `GO`) before subsidizing high-freight North routes.
    * **Limitation:** Voucher analysis is observational (vouchers may be compensation coupons for past failed orders, not pure promotional campaigns).

---

### صفحه ۴: `04 | Seller Funnel` (داشبورد توسعه کسب‌وکار و جذب فروشندگان)
* **پرسش‌های پاسخ‌داده‌شده:**
  * قیف جذب فروشندگان چگونه کار می‌کند و کدام کانال‌ها بهترین نرخ تبدیل را دارند؟
  * **Stats Q5:** آیا فروشندگان جذب‌شده از فانل بازاریابی کیفیت بالاتری دارند یا نرخ نارضایتی بیشتری؟ (**نرخ نارضایتی آن‌ها به‌طور معناداری کمتر است:** `11.42%` در برابر `14.84%` برای سایر فروشندگان؛ `Chi-square = 39.21`, `Z = -6.28`, `p = 1.66e-10`!).
* **نوار KPI بالا (۵ کارت):**
  1. `Marketing Qualified Leads` → `8,000`
  2. `Closed Deals (Won)` → `842`
  3. `Lead-to-Deal Conversion` → `10.53%`
  4. `Active Funnel Sellers` → `380` *(سهم فعال‌سازی `45.1%` از قراردادهای بسته‌شده؛ `462` فروشنده هنوز فروش ثبت نکرده‌اند!)*
  5. `Funnel Seller Dissatisfaction` → `11.42%` *(سبز `#00A88F` — `3.42 pp` بهتر از `14.84%` سایرین)*
* **ردیف میانی:**
  * **چپ (۴۰٪) — Funnel Chart:**
    * عنوان: `Seller Acquisition & Activation Funnel`
    * مراحل: `1. MQLs (8,000)` → `2. Closed Deals (842 | 10.5%)` → `3. Active Sellers With Orders (380 | 4.8%)`
  * **راست (۶۰٪) — Clustered Bar Chart:**
    * عنوان: `Lead Conversion Rate (%) & MQL Volume by Acquisition Channel`
    * محور Y: `Dim_Marketing_Leads[origin]`
    * محور X: `[Funnel Conversion Rate (%)]` (با Tooltip تعداد MQL و Closed Deals: `unknown 16.29%`, `paid_search 12.30%`, `organic_search 11.80%`, `direct_traffic 11.22%`, `referral 8.45%`, `social 5.56%`, `display 5.08%`, `email 3.04%`).
* **ردیف پایین:**
  * **چپ (۳۵٪) — Clustered Column Chart (پاسخ به Stats Q5):**
    * عنوان: `Customer Dissatisfaction Rate (%): Funnel vs Non-Funnel Sellers`
    * دو ستون: `Marketing Funnel Sellers (11.42%)` در برابر `Other Sellers (14.84%)` با زیرعنوان `Z = -6.28, p < 0.0001`.
  * **وسط (۳۵٪) — Clustered Bar Chart:**
    * عنوان: `Top 10 Closed Deal Business Segments`
    * محور Y: `Fact_Closed_Deals[business_segment]` (با اصلاح `jewelry`) | محور X: `[Closed Deals]`.
  * **راست (۳۰٪) — باکس متنی `Marketplace Growth Actions`:**
    * **Finding:** Funnel sellers deliver significantly lower dissatisfaction (`11.42%` vs `14.84%`), yet **54.9% (`462/842`)** of won sellers have zero recorded sales.
    * **Action (Owner: Head of Seller Growth):** Reallocate budget from low-converting `Email (3.0%)` & `Social (5.6%)` toward `Paid/Organic Search (>11.8%)`; launch a 30-day Seller Onboarding program to activate the 462 dormant signed sellers and recruit local sellers outside SP (`SP` holds >50% of sellers).
    * **Limitation:** Many `closed_deals` won late in 2018 may simply lack sufficient sales observation window before the Aug 2018 order cutoff.

---

### صفحه ۵: `05 | Customer & NLP AI` (داشبورد CRM و پشتیبانی — خروجی مستقیم ML Q1 و ML Q2)
* **منبع مستقیم:** جداول آماده تیم ML در `powerbi_export_ml/` (`q1_segment_medians.csv`, `q1_segment_profile.csv`, `q1_heatmap_zmean.csv`, `q1_baselines.csv`, `q2_final_test.csv`, `q2_lift_decile.csv`, `q2_top_words.csv`, `q2_flagged_by_score.csv`, `q2_confusion_matrix.csv`).
* **نوار KPI بالا (۵ کارت):**
  1. `Customer Segments (K-Means)` → `5` *(Test Silhouette `0.247` vs Rule `0.080`)*
  2. `Highest-Value Segment` → `Seg 4 (27.9%)` *(Median `R$ 206.86`, `5` Installments, `5.6%` Repeat)*
  3. `NLP Test PR-AUC` → `0.883` *(ROC-AUC `0.961`, F1 `0.833` vs Baseline `0.253`)*
  4. `Top-10% Ticket Lift` → `3.67x` *(`93.1%` of Decile-1 tickets are dissatisfied)*
  5. `Top-30% Recall` → `90.8%` *(Handling top 30% queue catches 91% of complaints!)*
* **ردیف میانی (بخش‌بندی مشتریان — Q1):**
  * **چپ (۵۵٪) — Table / Matrix با Conditional Formatting (`q1_segment_medians` + `q1_segment_profile`):**
    * عنوان: `5 Behavioral Customer Segments (94,983 Active Customers)`
    * نام‌گذاری مدیریتی روی `seg` (در Power Query یک ستون `segment_name` اضافه کنید):
      * `Seg 4 (27.9%)` — **`High-Value Installment Buyers`**: میانه `R$ 206.86`، `5` قسط، وزن `1,975g`، بیشترین تکرار خرید (`5.6%`) اما **بالاترین نارضایتی (`16.8%`)**!
      * `Seg 0 (23.6%)` — **`Local Southeast Card Shoppers`**: `96.3%` جنوب‌شرق، فاصله `81 km`، ۱۰۰٪ هم‌استانی، **بالاترین رضایت (`4.265★`)** و کمترین نارضایتی (`10.6%`).
      * `Seg 1 (24.5%)` — **`Long-Distance Small-Basket Card`**: میانه `R$ 70.98`، بیشترین فاصله (`630 km`)، **بیشترین نسبت هزینه حمل (`28%` از GMV)**، کمترین تکرار خرید (`1.2%`).
      * `Seg 2 (20.2%)` — **`Bank Slip (Boleto) Payers`**: ۱۰۰٪ پرداخت با فیش بانکی، ۱ قسط، میانه `R$ 97.21`، نارضایتی `13.6%`.
      * `Seg 3 (3.8%)` — **`Voucher-Driven Buyers`**: ۱۰۰٪ استفاده از واچر، میانه `R$ 91.29`، تکرار خرید بالا (`4.9%`).
  * **راست (۴۵٪) — Matrix Heatmap (`q1_heatmap_zmean.csv`):**
    * عنوان: `Segment Behavioral Fingerprint (Mean Z-Score by Feature)`
    * سطرها: `segment_name` | ستون‌ها: `feature` | رنگ‌بندی Diverging (آبی برای منفی، سفید `0`، سبز/مرجانی برای مثبت).
* **ردیف پایین (تشخیص نارضایتی متنی و اولویت‌بندی تیکت — Q2):**
  * **چپ (۳۵٪) — Combo Chart (`q2_lift_decile.csv`):**
    * عنوان: `Support Ticket Triage: Dissatisfaction Rate & Cumulative Recall by Decile`
    * محور X: `decile` (`1` پرریسک‌ترین تا `10`)
    * ستون‌ها (`#E85D75`): `rate` (`93.1%` در دهک ۱، `80.9%` در دهک ۲، `56.0%` در دهک ۳)
    * خط (`#0D5C4B`): `cum_recall` (`36.8%` ← `68.7%` ← `90.8%` در ۳ دهک اول!).
  * **وسط (۳۵٪) — Diverging Bar Chart (`q2_top_words.csv`):**
    * عنوان: `Top Predictive Portuguese Terms (TF-IDF + Logistic Regression)`
    * مثبت به سمت نارضایتی (`#E85D75`): `nao`, `nao recomendo`, `pessimo`, `pessima`, `ruim`, `nao gostei`, `horrivel`, `diferente`, `demora`, `incompleto`, `falso`
    * منفی به سمت رضایت (`#00A88F`): `recomendo`, `excelente`, `otima`, `parabens`, `otimo`, `amei`, `satisfeito`, `rapida`, `perfeito`.
  * **راست (۳۰٪) — باکس متنی `CRM & Support Action + Model Guardrails`:**
    * **Finding:** `Seg 4` drives the highest spend (`R$ 206.86`) & repeat rate (`5.6%`) but suffers the worst dissatisfaction (`16.8%`). Meanwhile, the NLP model (`PR-AUC 0.883`) catches noisy 5★ ratings hiding angry text (*"fake product, refund!"*).
    * **Action (Owner: Head of CRM & Support):** Prioritize VIP white-glove logistics for `Seg 4`; deploy TF-IDF risk ranking to auto-route Top-30% support tickets (`90.8%` recall).
    * **When NOT to Trust:** Do not trust scores on empty/1–3 word texts, sarcasm, 3★ ambiguous reviews, or uncalibrated support tickets without first validating on labelled support-ticket text (domain shift!).

---

### صفحه ۶: `06 | Delay Risk & Action Plan` (هشدار زودهنگام تاخیر ML Q3 + نقشه راه اجرایی)
* **هدف صفحه:** جلب اعتماد **مشاوران شکاک مدیریت** با شفافیت کامل درباره قدرت واقعی و محدودیت‌های مدل پیش‌بینی تاخیر (`Q3`) + جمع‌بندی یکپارچه تمام توصیه‌ها و مسئولان اقدام.
* **منبع مستقیم:** `powerbi_export_ml/q3_final_test.csv`, `q3_random_vs_temporal.csv`, `q3_permutation_importance.csv`, `q3_monthly_test.csv`, `q3_calibration.csv`, `q3_feature_ablation.csv`.
* **نوار KPI بالا (۴ کارت):**
  1. `Temporal Test PR-AUC` → `0.083` *(vs Base `0.053` | Random Split inflated: `0.335`!)*
  2. `Test ROC-AUC (HGB)` → `0.667` *(vs km/day Rule `0.477`)*
  3. `Alert Lift (Top 10% Budget)` → `1.46x` *(95% CI: `1.17x – 1.74x`)*
  4. `Top Risk Driver` → `Estimated Lead Days` *(Perm. Importance `+0.071`)*
* **ردیف میانی:**
  * **چپ (۳۵٪) — Clustered Column Chart (`q3_random_vs_temporal.csv` + `q3_final_test.csv`):**
    * عنوان: `Honest Validation: Random Split Illusion (0.335) vs Future Temporal Test (0.083)`
    * نشان می‌دهد چرا تیم شما از خطای رایج Shuffle Split اجتناب کرده و اعتبار علمی کار را تضمین کرده است.
  * **وسط (۳۵٪) — Horizontal Bar Chart (`q3_permutation_importance.csv`):**
    * عنوان: `Pre-Shipment Delay Predictors (Permutation Importance)`
    * رتبه‌بندی: `estimated_lead_days`, `purchase_month`, `customer_state_code`, `cust_state_gdp_per_capita_brl`, `mean_distance_km`, `customer_region`, `freight_value_brl`, `expected_window_total_holidays`.
  * **راست (۳۰٪) — Line Chart (`q3_monthly_test.csv` / `q3_calibration.csv`):**
    * عنوان: `Temporal Drift in Test Window (Jun–Aug 2018): Late Rate vs Lift`
    * نمایش افت Lift از `3.53x` در `2018-06` به `0.80x` در شوک `2018-08` (توجیه علمی نیاز به بازآموزش ماهانه و افزودن داده‌های زنده شرکت حمل).
* **ردیف پایین (۱۰۰٪ عرض) — جدول اجرایی یکپارچه (`Executive Action Roadmap`):**
  یک جدول تمیز (یا کارت‌های ساختارمند) شامل ۵ ستون دقیق مورد نظر صورت پروژه:
  1. **Finding (یافته)**
  2. **Interpretation (تفسیر)**
  3. **Actionable Recommendation (پیشنهاد عملیاتی)**
  4. **Owner (مسئول اقدام)**
  5. **Key Limitation / Risk (محدودیت و شرط احتیاط)**

| # | Finding | Interpretation | Recommendation | Action Owner | Limitation / Guardrail |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | Late deliveries (`8.11%`) average `2.57★` vs `4.29★` on-time; carrier transit (`9.36d`) is `3.3x` seller dispatch (`2.85d`). | Delivery promises fail mainly during carrier transit and regional shocks (e.g., Mar 2018 `21.4%`, NE states up to `23.4%`). | Renegotiate carrier SLAs in RJ & Northeast; switch to dynamic holiday-aware delivery promises. | **COO / Logistics Lead** | Observational link: faster delivery alone will not fix damaged or counterfeit products. |
| 2 | Voucher orders have **lower** GMV (`R$ 131.86` vs `R$ 161.72`, `p = 1.0`). | Current vouchers do not grow basket size and may partly reflect service-recovery coupons. | Enforce minimum basket rules (`>= R$ 150`) for promotional vouchers and separate recovery credits from marketing coupons in DB. | **CFO & CMO** | Cannot separate promotional vs refund vouchers without a coupon-type column. |
| 3 | Repeat buyer rate is `3.12%`; `Seg 4` (`27.9%`, `R$ 206.86`) has best repeat (`5.6%`) but worst dissatisfaction (`16.8%`). | Highest-value installment buyers purchase heavy/long-distance goods and face highest friction. | Launch VIP tracking & priority carrier tier for `Seg 4` and targeted retention campaigns for `Seg 0` (`4.27★`). | **Head of CRM** | `97%` single-order base limits classical RFM; track cohort retention post-2019. |
| 4 | TF-IDF + LR NLP achieves `PR-AUC 0.883`, `3.67x` top-decile lift (`90.8%` recall in top 30%). | Text reliably detects true dissatisfaction—even inside noisy 4–5★ ratings. | Deploy probability ranking (not raw score) to triage incoming support queues. | **Customer Support Lead** | Retest on labelled support tickets (domain shift); `57%` of reviews have no text. |
| 5 | Funnel sellers have lower dissatisfaction (`11.42%` vs `14.84%`, `p < 1e-9`), but `54.9%` (`462/842`) have 0 sales. | Acquired sellers perform well once active, yet onboarding activation and channel mix (`Email 3%` vs `Search ~12%`) leak ROI. | Shift acquisition budget to Paid/Organic Search; build a 30-day seller onboarding activation playbook outside SP. | **Head of Seller Growth** | Late-2018 won deals had limited time before the Aug 2018 data cutoff. |
| 6 | Pre-shipment delay ML yields modest future lift (`1.46x`, `PR-AUC 0.083`) vs `0.335` random split. | Unobserved external shocks (strikes, carrier disruptions, seller history) dominate lateness. | Use only as a soft weekly top-10% watchlist; integrate live carrier API & seller SLA history before automating interventions. | **Data Science & Ops** | Monitor weekly flagged share & retrain monthly; do not use fixed probability thresholds. |

---

## ۳. چک‌لیست سریع پیاده‌سازی در Power BI Desktop
1. **وارد کردن تم:** `View → Themes → Browse for themes` ← انتخاب [olist_executive_theme.json](file:///e:/Pycharm%20Project/quera/last_project/05_powerbi/olist_executive_theme.json).
2. **ساخت مدل ستاره‌ای:** طبق [powerbi_powerquery_cleaning_guide.md](file:///e:/Pycharm%20Project/quera/last_project/05_powerbi/powerbi_powerquery_cleaning_guide.md) هر ۱۱ جدول خام + ۲ جدول `enriched/` را در Power Query تمیز کنید و به همراه جداول سبک `powerbi_export_ml/*.csv` (برای صفحات ۵ و ۶) بارگذاری کنید.
3. **ساخت جدول `_Measures`:** `Enter Data` ← نام جدول `_Measures` ← کپی فرمول‌های [dax_measures.dax](file:///e:/Pycharm%20Project/quera/last_project/05_powerbi/dax_measures.dax) و پنهان کردن ستون پیش‌فرض `Column1`.
4. **ساخت قالب صفحه پایه (Template Page):** یک صفحه با نوار سبز سمت چپ (`#0D5C4B`)، Slicerها و ۶ دکمه ناوبری بسازید و قبل از طراحی بقیه صفحات، آن را ۵ بار `Duplicate` کنید تا فاصله‌ها، فونت‌ها و تراز صفحات ۱۰۰٪ یکسان باشند.
5. **بررسی نهایی انگلیسی بودن:** اطمینان حاصل کنید هیچ واژه پرتغالی (`boleto`, `perfumaria`, `cama_mesa_banho`, `são paulo`) یا فارسی در هیچ عنوان، اسلایسر، Tooltip یا محور نمودار باقی نمانده باشد.
