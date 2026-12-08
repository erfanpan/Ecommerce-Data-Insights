# راهنمای قدم‌به‌قدم و صفر تا صد پیاده‌سازی داشبورد در Power BI Desktop

این راهنما طوری نوشته شده که بدون هیچ ابهامی، **کلیک به کلیک** از لحظه باز کردن یک فایل خالی در Power BI Desktop تا خروجی نهایی ۶ صفحه داشبورد انگلیسی (ساخته‌شده مستقیم از فایل‌های خام با Power Query و متصل به جداول ML و تحلیل آماری) را اجرا کنید.

> **تمام فایل‌های آماده که در این راهنما استفاده می‌کنید:**
> * تم آماده: `05_powerbi/olist_executive_theme.json`
> * کدهای آماده Power Query نسخه سریع دیتابیس (۱۲ فایل): `05_powerbi/powerquery_from_db/*.pq`
> * کدهای کمکی، تقویم و غنی‌سازی (۵ فایل): `05_powerbi/powerquery_scripts/` (`00_fnCleanCity`, `00_Ref_Brazil_States`, `12_Dim_Date`, `13_Dim_State_SocioEconomic`, `14_Dim_Holidays`)
> * فرمول‌های DAX: `05_powerbi/dax_measures.dax`
> * جداول خلاصه ML (۳۰ فایل): `05_powerbi/ml_tables/*.csv`
> * جداول آماده سگمنت‌ها، آمار و برنامه اقدام: `05_powerbi/tables_ready/*.csv`

---

## گام ۰: تنظیمات اولیه حیاتی و سرعت در Power BI Desktop (۲ دقیقه)
1. برنامه **Power BI Desktop** را باز کنید و یک گزارش جدید بسازید.
2. از منوی بالا بروید به: `File → Options and settings → Options`:
   * در `CURRENT FILE → Regional Settings`: گزینه Locale را حتماً روی **`English (United States)`** بگذارید *(برای خواندن صحیح ممیز نقطه‌ای قیمت‌ها و مختصات جغرافیایی برزیل)*.
   * در `CURRENT FILE → Data Load`: تیک **`Auto date/time`** را **بردارید** و تیک **`Enable parallel loading of tables`** را نیز **بردارید** *(از قفل شدن رم در بارگذاری اولیه جلوگیری می‌کند)*.
   * در `CURRENT FILE → Privacy`: گزینه **`Ignore the Privacy Levels and potentially improve performance`** را انتخاب کنید.
   * روی `OK` کلیک کنید.
3. **وارد کردن تم آماده (استایل METRICALIST + Karokasb):**
   * از منوی بالا بروید به: `View → Themes` (فلش کوچک کنار گالری تم‌ها) ← **`Browse for themes`**.
   * فایل `05_powerbi\olist_executive_theme.json` را انتخاب و `Open` کنید. پیام `Theme successfully imported` نمایش داده می‌شود.

---

## گام ۱: ساخت پارامترها و توابع کمکی در Power Query (۳ دقیقه)
1. از تب `Home` روی **`Transform data`** کلیک کنید تا پنجره **Power Query Editor** باز شود.
2. **ساخت ۲ پارامتر (`Home → Manage Parameters → New Parameter`):**
   * **پارامتر اول:** `Name = pProjectRoot` | `Type = Text` | `Current Value = E:\Pycharm Project\quera\last_project` *(بدون `\` انتهایی)*
   * **پارامتر دوم:** `Name = pSourceMode` | `Type = Text` | `Current Value = MySQL`
     *(اگر MySQL Connector نصب نبود و خطا داد، فقط همین مقدار را به `CleanedCSV` تغییر دهید؛ تمام جداول در کمتر از ۱۵ ثانیه از `cleaned/` خوانده می‌شوند.)*
3. **ساخت ۳ کوئری کمکی (`New Query → Blank Query → Advanced Editor`):**
   * نام: **`fnLoadSource`** ← کد فایل `05_powerbi\powerquery_from_db\00_fnLoadSource.pq` *(تابع است؛ نیاز به Invoke ندارد)*
   * نام: **`fnCleanCity`** ← کد فایل `05_powerbi\powerquery_scripts\00_fnCleanCity.pq` *(تابع است؛ نیاز به Invoke ندارد)*
   * نام: **`Ref_Brazil_States`** ← کد فایل `05_powerbi\powerquery_scripts\00_Ref_Brazil_States.pq` ← روی نامش راست‌کلیک کرده تیک **`Enable load`** را **بردارید**.

---

## گام ۲: ساخت ۱۴ جدول Star Schema از دیتابیس + وارد کردن ۱۷ فایل سبک ML/آمار (۱۰ دقیقه)
دقیقاً به همین ترتیب برای هر ردیف یک `Blank Query` بسازید ← `Advanced Editor` ← کد فایل مربوطه را پیست کنید ← `Done` ← نام کوئری را دقیقاً مطابق ستون **نام جدول** بگذارید:

| ترتیب | نام جدول در Power Query | مسیر فایل `.pq` جهت کپی در Advanced Editor | نکته مهم |
| :-: | :--- | :--- | :--- |
| ۱ | `Dim_Product_Categories` | `powerquery_from_db\01_Dim_Product_Categories.pq` | تکمیل ۲ دسته جاافتاده + ۴ غلط املایی |
| ۲ | `Dim_Products` | `powerquery_from_db\02_Dim_Products.pq` | دسته‌بندی انگلیسی (`O(1)` سریع) + حجم محصول |
| ۳ | `Dim_Geolocation` | `powerquery_from_db\03_Dim_Geolocation.pq` | ۱۹,۰۱۵ کد پستی از دیتابیس + حذف ۱۱ پرت + شهر تمیز |
| ۴ | `Dim_Customers` | `powerquery_from_db\04_Dim_Customers.pq` | کد پستی ۵ رقمی Text + ایالت و منطقه انگلیسی |
| ۵ | `Fact_Closed_Deals` | `powerquery_from_db\11_Fact_Closed_Deals.pq` | *(قبل از `Dim_Sellers` ساخته شود!)* اصلاح `jewerly` |
| ۶ | `Dim_Sellers` | `powerquery_from_db\05_Dim_Sellers.pq` | بازیابی ۹ کد پستی مخدوش فروشنده + پرچم فانل |
| ۷ | `Fact_Orders` | `powerquery_from_db\06_Fact_Orders.pq` | زمان‌های تحویل، تاخیر و `is_late` (۱۰۰٪ مستقل و سریع) |
| ۸ | `Fact_Order_Items` | `powerquery_from_db\07_Fact_Order_Items.pq` | `item_gmv_brl` و استانداردسازی نام‌ها |
| ۹ | `Fact_Order_Payments` | `powerquery_from_db\08_Fact_Order_Payments.pq` | ترجمه `boleto` ← `bank_slip` + تفکیک واچر |
| ۱۰ | `Dim_Order_Reviews` | `powerquery_from_db\09_Dim_Order_Reviews.pq` | یکتاسازی به ازای هر `order_id` + پرچم `is_dissatisfied` |
| ۱۱ | `Dim_Marketing_Leads` | `powerquery_from_db\10_Dim_Marketing_Leads.pq` | پر کردن ۶۰ مقدار خالی `origin` با `unknown` |
| ۱۲ | `Dim_Holidays` | `powerquery_scripts\14_Dim_Holidays.pq` | *(قبل از `Dim_Date` ساخته شود!)* ۲۱۹ تعطیلی برزیل |
| ۱۳ | `Dim_Date` | `powerquery_scripts\12_Dim_Date.pq` | تقویم پیوسته + پرچم تعطیلی رسمی ملی |
| ۱۴ | `Dim_State_SocioEconomic` | `powerquery_scripts\13_Dim_State_SocioEconomic.pq` | داده‌های IBGE و Atlas Brasil (۲۰۱۶–۲۰۱۸) |

### وارد کردن ۱۷ فایل CSV آماده ML و آمار برای صفحات ۳، ۵ و ۶:
از تب `Home` روی `New Source → Text/CSV` کلیک کنید و این ۱۷ فایل سبک را مستقیم وارد کنید (`Use First Row as Headers` فعال باشد):
1. از پوشه `05_powerbi\tables_ready\`:
   * `dim_customer_segments.csv`، `executive_action_roadmap.csv`، `stats_hypothesis_summary.csv`
2. از پوشه `03_eda\tables\`:
   * `state_performance_socioeconomic.csv`
3. از پوشه `05_powerbi\ml_tables\`:
   * `q1_heatmap_zmean.csv`، `q1_segment_medians.csv`، `q1_segment_profile.csv`، `q1_baselines.csv`
   * `q2_final_test.csv`، `q2_lift_decile.csv`، `q2_top_words.csv`، `q2_flagged_by_score.csv`
   * `q3_final_test.csv`، `q3_random_vs_temporal.csv`، `q3_permutation_importance.csv`، `q3_monthly_test.csv`، `q3_late_rate_by_month.csv`

در پایان روی **`Home → Close & Apply`** بزنید و به محض تمام شدن بارگذاری (۳۱ جدول)، کلید **`Ctrl + S`** را بزنید.

---

## گام ۳: تنظیم مدل ستاره‌ای (Model View)، ستون کلید اقتصادی و مرتب‌سازی (۵ دقیقه)
1. در نوار چپ Power BI روی آیکون **Model view** کلیک کنید.
2. روی جدول **`Dim_Date`** کلیک کنید ← از منوی بالا `Table tools → Mark as date table` ← ستون `Date` را انتخاب و تایید کنید.
3. **مرتب‌سازی صحیح ماه‌ها:** در **Table view** جدول `Dim_Date` را باز کنید، ستون `Year_Month` را انتخاب کنید ← `Column tools → Sort by column` ← **`Year_Month_Sort`** را انتخاب کنید *(تا ماه‌ها به ترتیب `2016-09` تا `2018-10` مرتب شوند، نه الفبایی)*.
4. **بستن و پاک‌سازی روابط در Model view (`Home → Manage relationships`):**
   * **پاک‌سازی رابطه‌های اشتباه خودکار Power BI (حتماً اول این‌ها را `Delete` کنید):**
     * ❌ هر رابطه‌ای که به جدول مستقل `state_performance_socioeconomic` وصل شده (`Dim_Customers`، `Dim_Geolocation`، `Dim_Holidays`، `Dim_State_SocioEconomic`)
     * ❌ `Dim_Order_Reviews (review_score)` → `q2_flagged_by_score (review_score)`
     * ❌ `q3_final_test (model)` ↔ `q2_final_test (model)`
   * **فعال کردن رابطه حیاتی سفارش و اقلام:** چک کنید **`Fact_Order_Items (order_id)` → `Fact_Orders (order_id)`** حتماً **`Active`** باشد (اگر `Inactive` بود، `Edit` ← تیک `Make this relationship active` ← `Save`).
   * **ساخت ستون کلید اقتصادی روی `Fact_Orders`:** مطمئن شوید رابطه `Dim_Customers[customer_id]` ↔ `Fact_Orders[customer_id]` فعال است؛ سپس در **Table view** روی جدول **`Fact_Orders`** ← `Table tools → New column` این یک خط DAX را اضافه کنید:
     ```dax
     year_cust_state_key = YEAR(Fact_Orders[purchase_date]) & "-" & RELATED(Dim_Customers[customer_state_code])
     ```
   * **جدول نهایی ۱۵ رابطه استاندارد مدل (در `Manage relationships` چک کنید دقیقاً همین‌ها باشند):**

| جدول مبدا (سمت 1) | ستون | جدول مقصد (سمت *) | نوع رابطه | جهت فیلتر | نکته |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `Dim_Date` | `Date` | `Fact_Orders[purchase_date]` | `1 : *` | Single | فعال (خط پیوسته) |
| `Dim_Date` | `Date` | `Dim_Marketing_Leads[first_contact_date]` | `1 : *` | Single | فعال |
| `Dim_Date` | `Date` | `Fact_Closed_Deals[won_date_only]` | `1 : *` | Single | **غیرفعال (خط‌چین)** |
| `Dim_Customers` | `customer_id` | `Fact_Orders[customer_id]` | `1 : 1` | Both | خودکار `Both` در `1:1` |
| `Dim_Geolocation` | `zip_code_prefix` | `Dim_Customers[zip_code_prefix]` | `1 : *` | Single | فعال |
| `Dim_Geolocation` | `zip_code_prefix` | `Dim_Sellers[zip_code_prefix]` | `1 : *` | Single | **غیرفعال (خط‌چین)** *(جلوگیری از مسیر دایره‌ای)* |
| `Fact_Orders` | `order_id` | `Fact_Order_Items[order_id]` | `1 : *` | Single | فعال *(DAX با `CROSSFILTER` امتیاز را هم پشتیبانی می‌کند)* |
| `Fact_Orders` | `order_id` | `Fact_Order_Payments[order_id]` | `1 : *` | Single | فعال |
| `Fact_Orders` | `order_id` | `Dim_Order_Reviews[order_id]` | `1 : 1` | Both | خودکار `Both` در `1:1` |
| `Dim_Products` | `product_id` | `Fact_Order_Items[product_id]` | `1 : *` | Single | فعال |
| `Dim_Sellers` | `seller_id` | `Fact_Order_Items[seller_id]` | `1 : *` | Single | فعال |
| `Dim_Marketing_Leads` | `mql_id` | `Fact_Closed_Deals[mql_id]` | `1 : 1` | Both | خودکار `Both` در `1:1` |
| `Dim_State_SocioEconomic` | `year_state_key` | `Fact_Orders[year_cust_state_key]` | `1 : *` | Single | پس از ساخت ستون DAX بالا وصل شود |
| `dim_customer_segments` | `seg` | `q1_heatmap_zmean[segment]` | `1 : *` | Single | فعال |
| `dim_customer_segments` | `seg` | `q1_segment_profile[seg]` | `1 : 1` | Both | فعال |

5. **تنظیم Data Category برای نقشه‌های برزیل (خیلی مهم!):**
   * در `Dim_Customers`: ستون `customer_state_name` ← `Column tools → Data category → State or Province` و `customer_country` ← `Country/Region`.
   * در `Dim_Geolocation`: ستون `latitude` ← `Latitude`، `longitude` ← `Longitude`، `state_name` ← `State or Province` و `country` ← `Country/Region`.

---

## گام ۴: ساخت جدول `_Measures` و کپی کردن DAXها (۵ دقیقه)
1. در تب `Home` روی **`Enter data`** کلیک کنید ← نام جدول را **`_Measures`** بگذارید ← بدون وارد کردن داده روی `Load` کلیک کنید.
2. روی جدول `_Measures` راست‌کلیک کرده **`New measure`** را بزنید و فرمول‌های داخل فایل `05_powerbi\dax_measures.dax` را یکی‌یکی ایجاد کنید.
3. **فرمت‌دهی عددی هر Measure (`Measure tools → Format`):**
   * مبالغ ریالی/رئالی (`Total GMV`, `Item Revenue`, `Avg Order Value`, ...): فرمت Custom **`"R$ "#,##0.00`** یا برای کارت‌های میلیونی `Display units = Auto` با پیشوند `R$ `.
   * درصدها (`Late Delivery Rate`, `Repeat Buyer Rate`, `Funnel Conversion Rate`, `Dissatisfaction Rate`, ...): فرمت **`Percentage`** با **`2`** رقم اعشار.
   * امتیازها (`Avg Review Score`, ...): فرمت **`Decimal number`** با **`2`** رقم اعشار.
   * تعدادها (`Total Orders`, `Unique Customers`, `Total MQLs`, ...): فرمت **`Whole number`** با جداکننده هزارگان (`,`).
4. در پایان روی ستون پیش‌فرض `Column1` داخل `_Measures` راست‌کلیک کرده **`Hide`** را بزنید تا آیکون جدول به شکل ماشین‌حساب (Measure Table) درآید.

---

## گام ۵: ساخت قالب صفحه پایه (Sidebar Template) و کپی برای ۶ صفحه (۵ دقیقه)
قبل از کشیدن نمودارها، یک صفحه استاندارد بسازید و ۵ بار `Duplicate` کنید تا کل ۶ صفحه مثل یک داشبورد حرفه‌ای یکدست باشند:

1. نام `Page 1` را به **`01 | Executive Summary`** تغییر دهید.
2. **ساخت نوار سبز سمت چپ (سبک METRICALIST):**
   * از تب `Insert → Shapes → Rectangle` یک مستطیل بکشید و در پنل `Format → General → Properties` تنظیم کنید:
     * `Position`: `X = 0`, `Y = 0` | `Size`: `Width = 210`, `Height = 720`
     * `Style → Fill`: رنگ **`#0D5C4B`** | `Border`: `Off` | `Shadow`: `Off`
     * در تب `Format → Maintain layer order` را `On` کنید و این شکل را به عقب (`Send to back`) بفرستید.
3. **ساخت عنوان برند بالای Sidebar:**
   * `Insert → Text box` در `X = 12, Y = 14, W = 186, H = 64` (Background `Off`, Border `Off`):
     * خط ۱: **`OLIST BRAZIL`** (فونت `Segoe UI Bold`, سایز `16`, رنگ سفید `#FFFFFF`)
     * خط ۲: **`Executive Analytics (2016–2018)`** (فونت `Segoe UI`, سایز `9`, رنگ `#A7F3D0`)
4. **قرار دادن ۴ فیلتر سراسری داخل Sidebar (`Y = 90` تا `Y = 390`):**
   * ۴ ویژوال `Slicer` زیر هم اضافه کنید (با عرض `186` و `X = 12`):
     1. `Dim_Date[Year]` → در `Slicer settings → Style`: **`Tile`** (سه دکمه `2016 | 2017 | 2018`)
     2. `Dim_Customers[customer_region]` → Style: **`Dropdown`** (عنوان: `Customer Region`)
     3. `Fact_Orders[order_status]` → Style: **`Dropdown`** (عنوان: `Order Status`)
     4. `Dim_Products[category_label]` → Style: **`Dropdown`** (عنوان: `Product Category`)
5. **ساخت منوی ناوبری خودکار صفحات در پایین Sidebar (`Y = 430` تا `Y = 700`):**
   * از تب `Insert → Buttons → Navigator → Page navigator` اضافه کنید!
   * در `Format → Grid layout`: Orientation را روی **`Vertical`** بگذارید (`X = 12, Y = 435, W = 186, H = 265`).
   * رنگ دکمه `Default` را `#146C5A` با متن سفید، و رنگ حالت `Selected` را ذغالی **`#1E293B`** با متن سبز روشن `#5EEAD4` تنظیم کنید!
6. **تکثیر قالب پایه:** روی تب `01 | Executive Summary` راست‌کلیک کرده ۵ بار **`Duplicate Page`** بزنید و نام صفحات را به ترتیب بگذارید:
   * `02 | Logistics & Delays`
   * `03 | Commercial & Macro`
   * `04 | Seller Funnel`
   * `05 | Customer & NLP AI`
   * `06 | Delay Risk & Action Plan`
7. **همگام‌سازی Slicerها:** از تب `View → Sync slicers`، روی هر ۴ Slicer صفحه ۱ کلیک کنید و تیک Sync آن‌ها را برای صفحات ۱ تا ۴ روشن کنید *(روی صفحات ۵ و ۶ که جداول خلاصه ML هستند، به جای Slicerهای صفحه ۱ می‌توانید فیلترهای مربوط به سگمنت/مدل بگذارید یا صرفاً منوی ناوبری را نگه دارید)*.

---

## گام ۶: چیدن نمودارها در هر ۶ صفحه (کلیک به کلیک)

> در تمام صفحات، فضای کار اصلی از **`X = 225` تا `X = 1265`** (عرض `1040px`) و ارتفاع **`Y = 15` تا `Y = 705`** است:
> * **ردیف ۱ (کارت‌های KPI):** `Y = 15`, `H = 95`
> * **ردیف ۲ (نمودارهای اصلی):** `Y = 122`, `H = 285`
> * **ردیف ۳ (تفکیک + باکس Key Insights):** `Y = 420`, `H = 285`

### صفحه ۱: `01 | Executive Summary`
* **ردیف ۱ (۶ کارت KPI با ویژوال `Card (new)` یا `Card` کنار هم، هر کارت عرض `165px`):**
  1. `[Total GMV (BRL)]` — عنوان: `Total GMV (BRL)`
  2. `[Total Orders]` — عنوان: `Total Orders`
  3. `[Unique Customers]` — عنوان: `Unique Customers`
  4. `[Repeat Buyer Rate (%)]` — عنوان: `Repeat Buyer Rate (%)` *(رنگ عدد `#E85D75`)*
  5. `[Late Delivery Rate (%)]` — عنوان: `Late Delivery Rate (%)` *(رنگ عدد `#E85D75`)*
  6. `[Avg Review Score]` — عنوان: `Avg Review Score (1-5★)`
* **ردیف ۲:**
  * **چپ (`W = 670`) — `Line and clustered column chart`:**
    * `X-axis`: `Dim_Date[Year_Month]`
    * `Column y-axis`: `[Total Orders]` (رنگ `#00A88F`)
    * `Line y-axis`: `[Total GMV (BRL)]` (رنگ `#2D3436`، Markers `On`)
    * عنوان: `Monthly Orders & GMV (BRL) — Nov 2017 Peak & Post-Aug 2018 Cutoff`
  * **راست (`W = 355`) — `Donut chart`:**
    * `Legend`: `Fact_Order_Payments[payment_type_label]`
    * `Values`: `[Total Payment Value (BRL)]`
    * عنوان: `Payment Value Share by Method (BRL)` | Detail labels: `Category, percent of total`
* **ردیف ۳:**
  * **چپ (`W = 630`) — `Clustered bar chart`:**
    * `Y-axis`: `Dim_Products[category_label]` (در پنل Filters روی Top N = `10` بر اساس `[Item Revenue (BRL)]`)
    * `X-axis`: `[Item Revenue (BRL)]` (رنگ `#0D5C4B`، Data labels `On`)
    * عنوان: `Top 10 Product Categories by Item Revenue (BRL)`
  * **راست (`W = 395`) — `Text box` (باکس `Executive Summary & Key Priorities`):**
    * متن آماده انگلیسی داخل باکس را از بخش صفحه ۱ فایل `05_powerbi/dashboard_blueprint.md` کپی کنید.

---

### صفحه ۲: `02 | Logistics & Delays`
* **ردیف ۱ (۵ کارت KPI، هر کارت عرض `198px`):**
  1. `[Late Delivery Rate (%)]` (`#E85D75`)
  2. `[Avg Review Score (On-Time)]` (`#00A88F`)
  3. `[Avg Review Score (Late)]` (`#E85D75`)
  4. `[Avg Seller Dispatch Days]` (`#2563EB`)
  5. `[Avg Carrier Transit Days]` (`#E85D75`)
* **ردیف ۲:**
  * **چپ (`W = 560`) — `Line chart`:**
    * `X-axis`: `Dim_Date[Year_Month]` | `Y-axis`: `[Late Delivery Rate (%)]` (رنگ `#E85D75`)
    * در تب `Analytics` یک `Average line` خط‌چین خاکستری اضافه کنید (`8.11%`).
    * عنوان: `Monthly Late Delivery Rate (%) — External Shock Spikes`
  * **راست (`W = 465`) — `Clustered column chart`:**
    * `X-axis`: `Dim_Order_Reviews[review_score]`
    * `Legend`: `Fact_Orders[is_late]` (On-Time = `#00A88F`، Late = `#E85D75`)
    * `Y-axis`: `[Total Reviews]` ← روی فلش کنار فیلد کلیک کرده `Show value as → Percent of column total` (یا با DAX سهم درصدی هر گروه) را انتخاب کنید!
    * عنوان: `Review Score Mix (%): On-Time vs Late Deliveries (Cliff δ = -0.55)`
* **ردیف ۳:**
  * **چپ (`W = 350`) — `Filled map` (یا `Azure Map`):**
    * `Location`: `Dim_Customers[customer_state_name]` (به همراه `customer_country`)
    * `Color saturation` (`Conditional formatting` بر اساس `[Late Delivery Rate (%)]` از سبز `#00A88F` به قرمز `#E85D75`).
    * عنوان: `Late Delivery Rate (%) by State`
  * **وسط (`W = 350`) — `Clustered bar chart` (یا Scatter از `state_performance_socioeconomic`):**
    * `Y-axis`: `Dim_Customers[customer_state_code]` (Top 10 بیشترین کرایه) | `X-axis`: `[Avg Freight per Item (BRL)]`
    * زیرعنوان: `Distance vs Freight Spearman ρ = 0.585 (Weight-Controlled ρ = 0.658)`
  * **راست (`W = 315`) — `Text box`:**
    * توصیه عملیاتی COO + تذکر عدم یکسان‌سازی همبستگی با علیت (متن انگلیسی آماده از `dashboard_blueprint.md`).

---

### صفحه ۳: `03 | Commercial & Macro`
* **ردیف ۱ (۵ کارت KPI):**
  1. `[Avg GMV - Voucher Orders (BRL)]` (`#E85D75`)
  2. `[Avg GMV - Non-Voucher Orders (BRL)]` (`#00A88F`)
  3. `[Voucher Orders]`
  4. `[Voucher Payment (BRL)]`
  5. `[Avg Installments (Credit Card)]`
* **ردیف ۲:**
  * **چپ (`W = 430`) — `Clustered column chart` (پاسخ به Stats Q1):**
    * مقایسه `[Avg GMV - Voucher Orders (BRL)]` (`R$ 131.86`) و `[Avg GMV - Non-Voucher Orders (BRL)]` (`R$ 161.72`) با زیرعنوان `Mann-Whitney U p = 1.0 | 95% CI: [-R$35.71, -R$24.01]`.
  * **راست (`W = 595`) — `Scatter chart` (داده غنی‌سازی IBGE & Atlas Brasil):**
    * منبع: جدول **`state_performance_socioeconomic`**
    * `Values`: `state_code` | `X-axis`: `internet_usage_pct` (یا `idhm_2010`) | `Y-axis`: `orders_per_100k_pop` | `Size`: `gmv_brl` | `Legend`: `region` | `Category labels`: `On`
    * عنوان: `State E-Commerce Penetration vs Internet Usage (IBGE 2017) — r = 0.751 (IDHM r = 0.843)`
* **ردیف ۳:**
  * **چپ (`W = 680`) — `Table` با Data Bars:**
    * از `state_performance_socioeconomic`: ستون‌های `state_code`, `region`, `orders`, `gmv_brl`, `avg_freight`, `late_rate_pct`, `gdp_per_capita_brl`, `internet_usage_pct`, `idhm_2010`, `orders_per_100k_pop`.
  * **راست (`W = 345`) — `Text box`:**
    * تحلیل تجاری واچرها و استراتژی گسترش منطقه‌ای (CFO & CMO).

---

### صفحه ۴: `04 | Seller Funnel`
* **ردیف ۱ (۵ کارت KPI):**
  1. `[Total MQLs]` (`8,000`)
  2. `[Closed Deals]` (`842`)
  3. `[Funnel Conversion Rate (%)]` (`10.53%`)
  4. `[Active Funnel Sellers]` (`380`)
  5. `[Dissatisfaction Rate - Funnel Sellers (%)]` (`11.42%` با رنگ `#00A88F`)
* **ردیف ۲:**
  * **چپ (`W = 390`) — `Funnel` chart:**
    * مقادیر ۳ گام: `[Total MQLs]` (`8,000`) ← `[Closed Deals]` (`842`) ← `[Active Funnel Sellers]` (`380`).
    * عنوان: `Seller Acquisition & Activation Funnel`
  * **راست (`W = 635`) — `Clustered bar chart`:**
    * `Y-axis`: `Dim_Marketing_Leads[origin_label]` | `X-axis`: `[Funnel Conversion Rate (%)]` | `Tooltips`: `[Total MQLs]`, `[Closed Deals]`
    * عنوان: `MQL-to-Deal Conversion Rate (%) by Acquisition Channel`
* **ردیف ۳:**
  * **چپ (`W = 340`) — `Clustered column chart` (پاسخ به Stats Q5):**
    * `X-axis`: `Dim_Sellers[is_funnel_acquired_seller]` | `Y-axis`: `[Dissatisfaction Rate (%)]`
    * عنوان: `Customer Dissatisfaction: Funnel (11.42%) vs Other (14.84%)` | زیرعنوان: `Z = -6.28, p < 0.0001 | RR = 0.77x`
  * **وسط (`W = 365`) — `Clustered bar chart`:**
    * `Y-axis`: `Fact_Closed_Deals[business_segment_label]` (Top 10) | `X-axis`: `[Closed Deals]`
    * عنوان: `Top 10 Acquired Seller Business Segments`
  * **راست (`W = 310`) — `Text box`:**
    * توصیه‌های تیم رشد فروشندگان + محدودیت بازه زمانی قراردادهای اواخر ۲۰۱۸.

---

### صفحه ۵: `05 | Customer & NLP AI` (خروجی ML Q1 و Q2)
* **ردیف ۱ (۵ کارت KPI از جداول ML):**
  1. `Customer Segments`: `5` *(Sub: Test Silhouette `0.247` vs Rule `0.080`)*
  2. `Top Spend Segment`: `Seg 4 (27.9%)` *(Med `R$ 206.86` | `16.8%` Dissat.)*
  3. `NLP Test PR-AUC`: `0.883` *(ROC-AUC `0.961` | F1 `0.833`)*
  4. `Top-10% Ticket Lift`: `3.67x` *(`93.1%` Precision in Decile 1)*
  5. `Top-30% Queue Recall`: `90.8%` *(Catches 91% of complaints)*
* **ردیف ۲ (بخش‌بندی مشتریان — Q1):**
  * **چپ (`W = 570`) — `Table` از `dim_customer_segments`:**
    * ستون‌ها: `segment_name`, `share_pct`, `median_gmv_brl`, `median_distance_km`, `freight_share_pct`, `median_installments`, `avg_review_score`, `dissatisfaction_rate_pct`, `repeat_buyer_pct`.
    * روی `dissatisfaction_rate_pct` فرمت رنگی `Background color` (قرمز روی `16.8%`) بگذارید!
  * **راست (`W = 455`) — `Matrix` Heatmap از `q1_heatmap_zmean`:**
    * `Rows`: `dim_customer_segments[short_label]` | `Columns`: `q1_heatmap_zmean[feature]` | `Values`: `Average of mean_z_score`
    * در `Cell elements → Background color`: Diverging از آبی `#2563EB` (`-2`) ← سفید (`0`) ← مرجانی `#E85D75` (`+2`).
* **ردیف ۳ (تشخیص نارضایتی متنی — Q2):**
  * **چپ (`W = 360`) — `Line and clustered column chart` از `q2_lift_decile`:**
    * `X-axis`: `decile` | `Column`: `rate` (رنگ `#E85D75`) | `Line`: `cum_recall` (رنگ `#0D5C4B`)
    * عنوان: `Support Ticket Triage by Risk Decile (Lift & Cumulative Recall)`
  * **وسط (`W = 365`) — `Clustered bar chart` از `q2_top_words`:**
    * `Y-axis`: `term` | `X-axis`: `coef` | رنگ شرطی: مثبت `#E85D75` (نارضایتی)، منفی `#00A88F` (رضایت)
    * عنوان: `Top Predictive Portuguese Terms (TF-IDF + Logistic Regression)`
  * **راست (`W = 290`) — `Text box`:**
    * توصیه CRM و پشتیبانی + شرایط عدم اطمینان مدل NLP (Domain Shift تیکت، متن کوتاه/خالی، کنایه).

---

### صفحه ۶: `06 | Delay Risk & Action Plan` (خروجی ML Q3 + آمار + نقشه راه اجرایی)
* **ردیف ۱ (۴ کارت KPI از `q3_final_test` و `q3_random_vs_temporal`):**
  1. `Temporal Test PR-AUC`: `0.083` *(vs Base `0.053`)*
  2. `Random Split Illusion`: `0.335` *(4x Overstated — Avoided!)*
  3. `Top-10% Alert Lift`: `1.46x` *(95% CI: `1.17x – 1.74x`)*
  4. `Top Risk Predictor`: `Est. Lead Days` *(Perm. Imp. `+0.071`)*
* **ردیف ۲:**
  * **چپ (`W = 310`) — `Clustered column chart` از `q3_random_vs_temporal`:**
    * `X-axis`: `split` (`random` vs `temporal`) | `Y-axis`: `PR_AUC`
    * عنوان: `Honest Evaluation: Random vs Temporal Split`
  * **وسط (`W = 370`) — `Clustered bar chart` از `q3_permutation_importance`:**
    * `Y-axis`: `feature` | `X-axis`: `importance` (رنگ `#0D5C4B`)
    * عنوان: `Top Pre-Shipment Delay Predictors (Validation PR-AUC Drop)`
  * **راست (`W = 335`) — `Line and clustered column chart` از `q3_monthly_test`:**
    * `X-axis`: `month` | `Column`: `late_rate` | `Line`: `lift_at_threshold`
    * عنوان: `Test Window Drift (May–Aug 2018): Late Rate vs Lift`
* **ردیف ۳ (تمام عرض `W = 1040`) — `Table` از `executive_action_roadmap`:**
  * ستون‌ها: `priority`, `domain`, `finding`, `interpretation`, `recommendation`, `action_owner`, `limitation_and_guardrail`.
  * در `Format → Values → Text wrap` را **`On`** کنید تا تمام متن‌ها تمیز و خوانا نمایش داده شوند!
  * *(اختیاری: می‌توانید یک دکمه Bookmark به نام `Stats Detail` بگذارید که جدول `stats_hypothesis_summary` را با تمام Effect Sizeها و CIها نمایش دهد!)*

---

## گام ۷: چک‌لیست نهایی قبل از تحویل و ارائه (۳ دقیقه)
1. تمام ۶ صفحه را یک‌بار با فیلترهای مختلف (`2017`، `2018`، `Southeast`، `Northeast`) تست کنید که هیچ کارت خطای `NaN` یا `Infinity` ندهد.
2. مطمئن شوید **هیچ عبارت پرتغالی** (`boleto`, `perfumaria`, `são paulo`) یا **فارسی** در هیچ عنوان، محور، اسلایسر یا Tooltip وجود ندارد.
3. مطمئن شوید روی تمام نمودارهای مالی واحد **`BRL (R$)`** و روی نمودارهای مسافت/زمان **`km`** و **`Days`** درج شده است.
4. فایل را با نام **`Olist_Executive_Dashboard.pbix`** ذخیره کنید و همچنین از مسیر `File → Export → Export to PDF` یک خروجی PDF باکیفیت برای ضمیمه ارائه ذخیره نمایید.
