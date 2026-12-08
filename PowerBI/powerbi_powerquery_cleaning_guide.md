# راهنمای کامل پاک‌سازی داده‌های خام و ساخت مدل ستاره‌ای (Star Schema) در Power BI / Power Query

این راهنما دقیقاً تمام کارهایی را که در مراحل قبلی (تبدیل داده‌های خام `raw data/` به `cleaned/`، ترجمه و بومی‌سازی `localized/`، غنی‌سازی بیرونی `enriched/` و مهندسی ویژگی `datasets_ready/`) انجام دادیم، به صورت **ستون به ستون و جدول به جدول** توضیح می‌دهد تا بتوانید عیناً همان پاک‌سازی را در **Power Query Editor (زبان M)** داخل Power BI از روی فایل‌های خام انجام دهید.

> **هشدار حیاتی در ابتدای ورود فایل‌های CSV به Power BI:**
> Power BI به‌صورت پیش‌فرض در مرحله *Changed Type* خودکار، ستون‌های کد پستی (`zip_code_prefix`) را به عدد صحیح (`Int64`) تبدیل می‌کند و **صفر ابتدایی کدهای پستی برزیل** (مثلاً `01001` ← `1001`) را حذف می‌کند! بلافاصله پس از `Promoted Headers`، نوع ستون کد پستی را روی **`Text`** بگذارید و با `Text.PadStart(_, 5, "0")` آن را ۵ رقمی نگه دارید. همچنین در تنظیمات Region پاور بی‌آی یا هنگام خواندن فایل‌های CSV، جداکننده اعشار را **نقطه (`en-US`)** و انکودینگ را **`UTF-8 (65001)`** انتخاب کنید تا مختصات و قیمت‌ها خراب نشوند.

---

## بخش اول: پاک‌سازی و استانداردسازی تک‌تک فایل‌های خام (۱۱ جدول اصلی)

### ۱. جدول دسته‌بندی محصولات (`product_category_name_translation.csv` ← `Dim_Product_Categories`)
* **فایل خام:** `raw data/olist/product_category_name_translation.csv` (`71` ردیف، `2` ستون)
* **مشکلات فایل خام:**
  1. ۲ دسته‌بندی موجود در جدول محصولات (`pc_gamer` و `portateis_cozinha_e_preparadores_de_alimentos`) در این فایل وجود ندارند.
  2. ۴ ترجمه انگلیسی دارای غلط املایی هستند (`home_confort`, `costruction_tools_tools`, `costruction_tools_garden`, `fashio_female_clothing`).
* **اقدامات روی هر ستون:**
  * **`product_category_name` ← تغییر نام به `category_name_pt`** (نوع: `Text`)
  * **`product_category_name_english` ← تغییر نام به `category_name_en`** (نوع: `Text`)
  * **افزودن ۲ سطر جاافتاده** (در Power Query با `#table` و `Table.Combine`):
    * `pc_gamer` ← `gaming_pc`
    * `portateis_cozinha_e_preparadores_de_alimentos` ← `portable_kitchen_and_food_preparers`
  * **اصلاح ۴ غلط املایی (`Table.ReplaceValue`):**
    * `home_confort` ← `home_comfort`
    * `costruction_tools_tools` ← `construction_tools_tools`
    * `costruction_tools_garden` ← `construction_tools_garden`
    * `fashio_female_clothing` ← `fashion_female_clothing`
  * **ستون جدید `category_label`** (برای نمایش خوانا در نمودارها):
    * جایگزینی `_` با فاصله و تبدیل به Title Case:
      `Text.Proper(Text.Replace([category_name_en], "_", " "))`
* **کد M آماده (نمونه گام‌های کلیدی):**
```powerquery
AddedMissing = Table.Combine({
    RenamedCols,
    #table({"category_name_pt", "category_name_en"}, {
        {"pc_gamer", "gaming_pc"},
        {"portateis_cozinha_e_preparadores_de_alimentos", "portable_kitchen_and_food_preparers"}
    })
}),
FixedTypos = Table.TransformColumns(AddedMissing, {
    {"category_name_en", each
        if _ = "home_confort" then "home_comfort"
        else if _ = "costruction_tools_tools" then "construction_tools_tools"
        else if _ = "costruction_tools_garden" then "construction_tools_garden"
        else if _ = "fashio_female_clothing" then "fashion_female_clothing"
        else _, type text}
}),
AddedLabel = Table.AddColumn(FixedTypos, "category_label", each Text.Proper(Text.Replace([category_name_en], "_", " ")), type text)
```

---

### ۲. جدول محصولات (`olist_products_dataset.csv` ← `Dim_Products`)
* **فایل خام:** `raw data/olist/olist_products_dataset.csv` (`32,951` ردیف، `9` ستون)
* **مشکلات فایل خام:**
  1. غلط املایی در نام ۳ ستون (`lenght` به جای `length`، `qty` به جای `quantity`).
  2. ستون `product_category_name` به زبان پرتغالی است و `610` محصول دسته‌بندی `null` دارند.
  3. `2` محصول فاقد وزن و ابعاد (`null`) هستند.
* **اقدامات ستون به ستون:**
  * `product_id`: نوع `Text` (کلید اصلی، `32,951` مقدار یکتا).
  * `product_category_name`:
    * **Merge (Left Outer Join)** با جدول `Dim_Product_Categories` روی `product_category_name = category_name_pt` و Expand ستون‌های `category_name_en` و `category_label`.
    * جایگزینی `null` در ۶۱۰ ردیف فاقد دسته با `"uncategorized"` (یا در `category_label` مقدار `"Uncategorized"`) تا اسلایسرهای داشبورد گزینه Blank نمایش ندهند.
    * حذف ستون پرتغالی `product_category_name` پس از اطمینان از ترجمه کامل (یا تغییر نام `category_name_en` به `product_category_name`).
  * `product_name_lenght` ← تغییر نام به **`product_name_length`** (نوع: `Int64.Type`)
  * `product_description_lenght` ← تغییر نام به **`product_description_length`** (نوع: `Int64.Type`)
  * `product_photos_qty` ← تغییر نام به **`product_photos_quantity`** (نوع: `Int64.Type`)
  * `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm`: نوع `Decimal Number` (`type number`)؛ حفظ `2` مقدار گمشده به صورت `null` (عدم جایگزینی با صفر برای جلوگیری از انحراف میانگین).
  * **ستون محاسباتی جدید `product_volume_cm3`** (درجهت تحلیل هزینه حمل):
    `[product_length_cm] * [product_height_cm] * [product_width_cm]`

---

### ۳. جدول موقعیت جغرافیایی (`olist_geolocation_dataset.csv` ← `Dim_Geolocation`)
* **فایل خام:** `raw data/olist/olist_geolocation_dataset.csv` (`1,000,163` ردیف، `5` ستون)
* **مشکلات فایل خام:**
  1. به ازای هر کد پستی ده‌ها مختصات تکراری وجود دارد (۱ میلیون سطر به جای ۱۹,۰۱۵ کد پستی یکتا) که در صورت Join مستقیم باعث **انفجار ردیف‌ها (Many-to-Many)** و چندبرابر شدن اشتباه فروش می‌شود!
  2. `11` کد پستی دارای مختصات پرت خارج از مرز برزیل هستند (مثلاً عرض جغرافیایی `42.18` یا طول جغرافیایی `121.10`).
  3. نام شهرها در **۵۶۴ شهر** دارای اعراب و کاراکترهای ترکیبی پرتغالی هستند (`são paulo`, `são paulo`, `carapicuíba`) که شهر واحد را دوگانه می‌کنند.
  4. کدهای پستی کمتر از ۵ رقم در تبدیل عددی صفر ابتدایی را از دست می‌دهند.
* **اقدامات ستون به ستون:**
  * `geolocation_zip_code_prefix` ← تغییر نام به **`zip_code_prefix`**، نوع `Text` و اجرای:
    `Text.PadStart(Text.Trim(_), 5, "0")`
  * `geolocation_lat` ← تغییر نام به **`latitude`** (نوع `type number`)
  * `geolocation_lng` ← تغییر نام به **`longitude`** (نوع `type number`)
  * **حذف ۱۱ مختصات پرت خارج از برزیل** (پیش از میانگین‌گیری یا پس از آن؛ توصیه می‌شود **پیش از Group By** فیلتر شود تا مختصات اشتباه میانگین کد پستی را خراب نکند):
    * فیلتر `latitude` بین `-34.0` تا `6.0`
    * فیلتر `longitude` بین `-74.5` تا `-34.0`
  * **تجمیع (Group By `zip_code_prefix`)** برای رسیدن به **۱ ردیف به ازای هر پیش‌شماره کد پستی** (`~19,015` ردیف):
    * `latitude` = `List.Average([geolocation_lat])` (و سپس گرد کردن به ۴ رقم اعشار با `Number.Round(_, 4)`)
    * `longitude` = `List.Average([geolocation_lng])` (گرد به ۴ رقم اعشار)
    * `city_raw` = `List.First([geolocation_city])`
    * `state_code` = `Text.Upper(Text.Trim(List.First([geolocation_state])))`
  * **پاک‌سازی نام شهر (`city`):**
    * حذف اعراب پرتغالی (معادل ASCII)، یکسان‌سازی آپاستروف (`´` و `` ` `` ← `'`)، حذف متن بعد از `/`، `\`، `,` و پرانتزها، و تبدیل به Title Case.
    * *نکته عملی در Power Query (M):* چون M تابع مستقیم `NFKD` ندارد، می‌توانید با یک تابع کمکی M تمام کاراکترهای پرتغالی (`áàâãä`, `éèêë`, `íìîï`, `óòôõö`, `úùûü`, `ç`, `ñ`) را جایگزین کنید:
```powerquery
CleanCity = (txt as nullable text) as nullable text =>
let
    s0 = if txt = null then null else Text.Lower(Text.Trim(txt)),
    pairs = {
        {"á","a"},{"à","a"},{"â","a"},{"ã","a"},{"ä","a"},
        {"é","e"},{"è","e"},{"ê","e"},{"ë","e"},
        {"í","i"},{"ì","i"},{"î","i"},{"ï","i"},
        {"ó","o"},{"ò","o"},{"ô","o"},{"õ","o"},{"ö","o"},
        {"ú","u"},{"ù","u"},{"û","u"},{"ü","u"},
        {"ç","c"},{"ñ","n"},{"´","'"},{"`","'"}
    },
    s1 = if s0 = null then null else List.Accumulate(pairs, s0, (state, p) => Text.Replace(state, p{0}, p{1})),
    beforeParen = if s1 = null then null else Text.BeforeDelimiter(s1, "("),
    beforeSlash = if beforeParen = null then null else Text.BeforeDelimiter(beforeParen, "/"),
    beforeBack = if beforeSlash = null then null else Text.BeforeDelimiter(beforeSlash, "\"),
    beforeComma = if beforeBack = null then null else Text.BeforeDelimiter(beforeBack, ","),
    trimmed = if beforeComma = null then null else Text.Combine(List.Select(Text.Split(Text.Trim(beforeComma), " "), each _ <> ""), " "),
    titled = if trimmed = null or trimmed = "" then null else Text.Proper(trimmed)
in
    titled
```
  * **افزودن ستون‌های استاندارد ایالتی و کشوری** (بر اساس نگاشت ۲۷ واحد فدرال برزیل — جدول مرجع در بخش دوم همین فایل آمده است):
    * `state_name` (نام کامل انگلیسی مثل `Sao Paulo`, `Federal District`)
    * `region` (`North`, `Northeast`, `Central-West`, `Southeast`, `South`)
    * `country` (مقدار ثابت `"Brazil"`) — این کار جلوی اشتباه گرفتن `PA` یا `AL` یا `MA` با ایالت‌های آمریکا توسط نقشه Power BI را می‌گیرد.

---

### ۴. جدول مشتریان (`olist_customers_dataset.csv` ← `Dim_Customers`)
* **فایل خام:** `raw data/olist/olist_customers_dataset.csv` (`99,441` ردیف، `5` ستون)
* **اقدامات ستون به ستون:**
  * `customer_id`: نوع `Text` (کلید سطح سفارش).
  * `customer_unique_id`: نوع `Text` (هویت واقعی مشتری یکتا — `96,096` مشتری یکتا؛ برای محاسبه تکرار خرید و KPIهای مشتری حیاتی است).
  * `customer_zip_code_prefix` ← تغییر نام به **`zip_code_prefix`**، نوع `Text` و تبدیل به ۵ رقمی با `Text.PadStart(Text.Trim(_), 5, "0")`.
  * `customer_city`: اعمال همان تابع پاک‌سازی `CleanCity` برای یکپارچگی با `Dim_Geolocation` (`4,119` شهر یکتا).
  * `customer_state` ← تغییر نام به **`customer_state_code`** (`Text.Upper(Text.Trim(_))`).
  * **ستون‌های اضافه‌شده از جدول مرجع ۲۷ ایالت:** `customer_state_name`, `customer_region`, `customer_country = "Brazil"`.

---

### ۵. جدول فروشندگان (`olist_sellers_dataset.csv` ← `Dim_Sellers`)
* **فایل خام:** `raw data/olist/olist_sellers_dataset.csv` (`3,095` ردیف، `4` ستون)
* **مشکلات خاص فایل خام:**
  * در ستون `seller_city`، **۳۲ ردیف** نام شهر مخدوش، همراه با پسوند ایالت/کشور، یا مقادیر غیرشهری دارند؛ از جمله:
    * `sp`، `sp / sp`، `sbc`، `sbc/sp`
    * `04482255` (کد پستی به جای شهر)
    * `vendas@creditparts.com.br` (ایمیل به جای شهر)
    * `ribeirao preto / sao paulo`، `pinhais/pr`، `barbacena/ minas gerais`، `rio de janeiro \rio de janeiro`، `novo hamburgo, rio grande do sul, brasil`، `arraial d'ajuda (porto seguro)`
    * کاراکترهای ترکیبی یونی‌کد مثل `são paulo` و `santa barbara d´oeste`
* **اقدامات ستون به ستون:**
  * `seller_id`: نوع `Text` (کلید اصلی، `3,095` مقدار یکتا).
  * `seller_zip_code_prefix` ← تغییر نام به **`zip_code_prefix`**، نوع `Text` و `Text.PadStart(..., 5, "0")`.
  * `seller_city`:
    1. ابتدا مقادیر مخدوش (`@`، تماماً عدد، `sp`، `sp / ...`، `sbc`، `sbc/...`) را به `null` تبدیل کنید.
    2. روی بقیه ردیف‌ها تابع `CleanCity` را اجرا کنید (حذف اعراب، حذف `/...` و `\...` و `,...` و پرانتز، و Title Case).
    3. با `Dim_Geolocation` روی `zip_code_prefix` **Merge** بزنید و هر جا `seller_city` برابر `null` است، نام شهر را از `Dim_Geolocation[city]` بردارید (`03363` ← `Sao Paulo`، `12903` ← `Braganca Paulista`، `16021` ← `Aracatuba`، `09726`/`09861` ← `Sao Bernardo do Campo`، `87025` ← `Maringa`، `22790` ← `Rio de Janeiro`).
    4. نتیجه: کاهش شهرهای یکتا از `611` به `585` شهر کاملاً استاندارد و بدون خطا.
  * `seller_state` ← تغییر نام به **`seller_state_code`** + افزودن `seller_state_name`, `seller_region`, `seller_country = "Brazil"`.
  * **ستون غنی‌سازی توصیه‌شده برای داشبورد:** Merge با `closed_deals` روی `seller_id` و ساخت پرچم بولی **`is_funnel_acquired_seller`** (`true/false`).

---

### ۶. جدول سفارش‌ها (`olist_orders_dataset.csv` ← `Fact_Orders`)
* **فایل خام:** `raw data/olist/olist_orders_dataset.csv` (`99,441` ردیف، `8` ستون)
* **اقدامات ستون به ستون:**
  * `order_id`: نوع `Text` (کلید اصلی).
  * `customer_id`: نوع `Text` (کلید خارجی به `Dim_Customers`).
  * `order_status`: نوع `Text` (از قبل انگلیسی: `delivered`, `shipped`, `canceled`, `unavailable`, `invoiced`, `processing`, `approved`, `created`).
  * تغییر نام و تبدیل نوع ۵ ستون زمانی به **`DateTime`** (با فرمت ISO-8601):
    * `order_purchase_timestamp` ← **`purchase_timestamp`**
    * `order_approved_at` ← **`approved_at`** (`160` مقدار null حفظ شود)
    * `order_delivered_carrier_date` ← **`delivered_carrier_date`** (`1,783` مقدار null حفظ شود)
    * `order_delivered_customer_date` ← **`delivered_customer_date`** (`2,965` مقدار null حفظ شود)
    * `order_estimated_delivery_date` ← **`estimated_delivery_date`**
  * **ستون تاریخ برای اتصال به `Dim_Date`:**
    * `purchase_date` = `DateTime.Date([purchase_timestamp])` (نوع `Date`)
  * **ستون‌های محاسباتی لجستیک در Power Query (فقط برای سفارش‌های دارای تاریخ معتبر):**
    * `actual_delivery_days` = `Duration.TotalDays([delivered_customer_date] - [purchase_timestamp])`
    * `estimated_lead_days` = `Duration.TotalDays([estimated_delivery_date] - [purchase_timestamp])`
    * `delay_days` = `Duration.TotalDays([delivered_customer_date] - [estimated_delivery_date])`
    * `is_late` = `if [delivered_customer_date] <> null and [estimated_delivery_date] <> null then [delivered_customer_date] > [estimated_delivery_date] else null` (نوع `Logical`)

---

### ۷. جدول اقلام سفارش (`olist_order_items_dataset.csv` ← `Fact_Order_Items`)
* **فایل خام:** `raw data/olist/olist_order_items_dataset.csv` (`112,650` ردیف، `7` ستون)
* **اقدامات ستون به ستون:**
  * `order_id`: نوع `Text`
  * `order_item_id` ← تغییر نام به **`item_number`** (نوع `Int64.Type`)
  * `product_id`: نوع `Text`
  * `seller_id`: نوع `Text`
  * `shipping_limit_date`: نوع `DateTime`
  * `price`: نوع `Decimal Number` (`type number`, BRL)
  * `freight_value`: نوع `Decimal Number` (`type number`, BRL)
  * **ستون محاسباتی جدید `item_gmv_brl`:** `[price] + [freight_value]`
  * *(اختیاری برای نقشه و تحلیل فاصله در سطح قلم کالا)*: با Merge کردن مختصات `Dim_Customers` و `Dim_Sellers` از `Dim_Geolocation` می‌توانید ستون `distance_km` را با فرمول Haversine در Power Query یا DAX محاسبه کنید.

---

### ۸. جدول پرداخت‌های سفارش (`olist_order_payments_dataset.csv` ← `Fact_Order_Payments`)
* **فایل خام:** `raw data/olist/olist_order_payments_dataset.csv` (`103,886` ردیف، `5` ستون)
* **اقدامات ستون به ستون:**
  * `order_id`: نوع `Text`
  * `payment_sequential` ← تغییر نام به **`payment_sequence`** (نوع `Int64.Type`)
  * `payment_type`: نوع `Text` — **ترجمه مقدار پرتغالی `boleto` به `bank_slip`** (`19,784` ردیف) با `Table.ReplaceValue`:
    `Table.ReplaceValue(..., "boleto", "bank_slip", Replacer.ReplaceValue, {"payment_type"})`
  * `payment_installments` ← تغییر نام به **`installments`** (نوع `Int64.Type`)
  * `payment_value`: نوع `Decimal Number` (`type number`, BRL)
  * **ستون‌های کمکی برای تفکیک درآمد واچر از غیرواچر (سوال مدیر ۱):**
    * `voucher_payment_brl` = `if [payment_type] = "voucher" then [payment_value] else 0`
    * `non_voucher_payment_brl` = `if [payment_type] <> "voucher" then [payment_value] else 0`

---

### ۹. جدول نظرات و امتیازات (`olist_order_reviews_dataset.csv` ← `Dim_Order_Reviews` / اتصال به `Fact_Orders`)
* **فایل خام:** `raw data/olist/olist_order_reviews_dataset.csv` (`99,224` ردیف، `7` ستون)
* **مشکلات فایل خام:**
  * متن نظرات دارای شکست خط (`\r\n`) هستند که گاهی در جدول‌های داشبورد ظاهر را خراب می‌کنند.
  * برخی سفارش‌ها بیش از یک ردیف نظر دارند؛ اگر مستقیم به `Fact_Orders` وصل شوند باعث رابطه Many-to-Many می‌شوند.
* **اقدامات ستون به ستون:**
  * افزودن ستون شاخص `review_key` از `1` تا `99,224` (`Table.AddIndexColumn(..., "review_key", 1, 1, Int64.Type)`) برای داشتن کلید جایگزین یکتا.
  * `review_id`, `order_id`: نوع `Text`.
  * `review_score`: نوع `Int64.Type` (اعداد ۱ تا ۵).
  * `review_comment_title` ← تغییر نام به **`review_title`** (`Text`). پاک‌سازی شکست خط‌های توکار:
    `Text.Trim(Text.Replace(Text.Replace(_, "#(cr)", " "), "#(lf)", " "))`
  * `review_comment_message` ← تغییر نام به **`review_message`** (`Text`). اعمال همان پاک‌سازی شکست خط (حفظ متن پرتغالی برای شفافیت یا استفاده در بخش NLP).
  * `review_creation_date`, `review_answer_timestamp`: نوع `DateTime`.
  * **ستون‌های تحلیلی جدید:**
    * `is_dissatisfied` = `[review_score] <= 2` (نوع `Logical` برای KPI نرخ نارضایتی)
    * `has_review_text` = `[review_title] <> null or [review_message] <> null`
  * **برای اتصال ۱ به ۱ به `Fact_Orders` در Star Schema:** مرتب‌سازی نزولی بر اساس `review_creation_date` و `review_key` و سپس `Table.Distinct(..., {"order_id"})` تا برای هر سفارش آخرین نظر ثبت‌شده در `Fact_Orders` قرار بگیرد.

---

### ۱۰. جدول سرنخ‌های بازاریابی (`olist_marketing_qualified_leads_dataset.csv` ← `Dim_Marketing_Leads`)
* **فایل خام:** `raw data/marketing-funnel/olist_marketing_qualified_leads_dataset.csv` (`8,000` ردیف، `4` ستون)
* **اقدامات ستون به ستون:**
  * `mql_id`: نوع `Text` (کلید اصلی).
  * `first_contact_date`: نوع `Date` (یا `DateTime`).
  * `landing_page_id`: نوع `Text`.
  * `origin`: نوع `Text`؛ دارای `60` مقدار `null` (یا رشته خالی) که پیشنهاد می‌شود برای تمیزی نمودار قیف، `null`ها با `"unknown"` جایگزین شوند.

---

### ۱۱. جدول قراردادهای نهایی‌شده جذب فروشنده (`olist_closed_deals_dataset.csv` ← `Fact_Closed_Deals`)
* **فایل خام:** `raw data/marketing-funnel/olist_closed_deals_dataset.csv` (`842` ردیف، `14` ستون)
* **اقدامات ستون به ستون:**
  * `mql_id`, `seller_id`, `sdr_id`, `sr_id`: نوع `Text`.
  * `won_date`: نوع `DateTime` (و ساخت `won_date_only = DateTime.Date([won_date])` برای اتصال به `Dim_Date`).
  * `business_segment`: نوع `Text` — **اصلاح غلط املایی `jewerly` به `jewelry`** (`8` ردیف).
  * `lead_type`, `lead_behaviour_profile`, `average_stock`, `business_type`: نوع `Text`.
  * `has_company`, `has_gtin`: در فایل خام `True`/`False` و `null` هستند؛ تبدیل به `Int64.Type` (`1`/`0`/`null`) یا `Logical` برای تمیزی فیلترها.
  * `declared_product_catalog_size`: نوع `Decimal Number` یا `Int64.Type` (توجه: `773` ردیف `null` دارد).
  * `declared_monthly_revenue`: نوع `Decimal Number` (`type number`).

---

## بخش دوم: جدول مرجع ۲۷ ایالت برزیل (برای اضافه کردن به Power Query)
در Power Query یک کوئری جدید با نام `Ref_Brazil_States` بسازید (Blank Query) و کد زیر را قرار دهید تا `Dim_Geolocation`, `Dim_Customers` و `Dim_Sellers` به آن Merge شوند:

```powerquery
let
    Source = #table(
        {"state_code", "state_name", "region"},
        {
            {"AC","Acre","North"}, {"AL","Alagoas","Northeast"}, {"AP","Amapa","North"},
            {"AM","Amazonas","North"}, {"BA","Bahia","Northeast"}, {"CE","Ceara","Northeast"},
            {"DF","Federal District","Central-West"}, {"ES","Espirito Santo","Southeast"},
            {"GO","Goias","Central-West"}, {"MA","Maranhao","Northeast"},
            {"MT","Mato Grosso","Central-West"}, {"MS","Mato Grosso do Sul","Central-West"},
            {"MG","Minas Gerais","Southeast"}, {"PA","Para","North"},
            {"PB","Paraiba","Northeast"}, {"PR","Parana","South"},
            {"PE","Pernambuco","Northeast"}, {"PI","Piaui","Northeast"},
            {"RJ","Rio de Janeiro","Southeast"}, {"RN","Rio Grande do Norte","Northeast"},
            {"RS","Rio Grande do Sul","South"}, {"RO","Rondonia","North"},
            {"RR","Roraima","North"}, {"SC","Santa Catarina","South"},
            {"SP","Sao Paulo","Southeast"}, {"SE","Sergipe","Northeast"},
            {"TO","Tocantins","North"}
        }
    )
in
    Source
```

---

## بخش سوم: وارد کردن داده‌های غنی‌سازی‌شده و طراحی مدل ستاره‌ای (Star Schema) در Power BI

برای پوشش الزام مدل ستاره‌ای و استفاده از داده‌های امتیازی در داشبورد:

1. **بارگذاری فایل‌های غنی‌سازی‌شده (`enriched/`):**
   * `brazil_state_socioeconomic_2016_2018.csv` ← جدول **`Dim_State_SocioEconomic`** (ستون کلید ترکیبی بسازید: `Text.From([year]) & "-" & [state_code]` تا به `Fact_Orders` با کلید `Text.From(Date.Year([purchase_date])) & "-" & [customer_state_code]` یا از طریق پل ایالت-سال متصل شود).
   * `brazil_holidays_2016_2018.csv` ← جدول **`Dim_Holidays`** (`date` به نوع `Date`, `is_mandatory` به `Logical`).

2. **ساخت جدول تقویم یکپارچه (`Dim_Date`) در Power Query:**
   * یک جدول تاریخ پیوسته از `2016-09-01` تا `2018-12-31` بسازید با ستون‌های:
     `Date`, `Year`, `Quarter`, `Month_Number`, `Month_Name`, `Year_Month`, `Day_of_Week`, `Is_Weekend`.
   * با `Dim_Holidays` (فیلترشده روی `scope = "national"`) Left Join بزنید تا ستون `Is_National_Holiday` روی تقویم داشته باشید.

3. **روابط پیشنهادی Star Schema در Model View پاور بی‌آی (جهت فیلتر یک‌طرفه از Dimension به Fact):**
   * `Dim_Date[Date]` (1) ──▶ (*) `Fact_Orders[purchase_date]`
   * `Dim_Date[Date]` (1) ──▶ (*) `Dim_Marketing_Leads[first_contact_date]`
   * `Dim_Date[Date]` (1) ──▶ (*) `Fact_Closed_Deals[won_date_only]` *(یا رابطه غیرفعال برای مقایسه با تاریخ ثبت سرنخ)*
   * `Dim_Customers[customer_id]` (1) ──▶ (1 or *) `Fact_Orders[customer_id]`
   * `Dim_Geolocation[zip_code_prefix]` (1) ──▶ (*) `Dim_Customers[zip_code_prefix]`
   * `Dim_Geolocation[zip_code_prefix]` (1) ──▶ (*) `Dim_Sellers[zip_code_prefix]`
   * `Fact_Orders[order_id]` (1) ──▶ (*) `Fact_Order_Items[order_id]`
   * `Fact_Orders[order_id]` (1) ──▶ (*) `Fact_Order_Payments[order_id]`
   * `Dim_Products[product_id]` (1) ──▶ (*) `Fact_Order_Items[product_id]`
   * `Dim_Sellers[seller_id]` (1) ──▶ (*) `Fact_Order_Items[seller_id]`
   * `Dim_Marketing_Leads[mql_id]` (1) ──▶ (0..1) `Fact_Closed_Deals[mql_id]`
   * `Dim_Sellers[seller_id]` (1) ──▶ (0..1) `Fact_Closed_Deals[seller_id]` *(برای بررسی عملکرد فروشندگان جذب‌شده از فانل در فروش واقعی)*
   * `Dim_State_SocioEconomic[year_state_key]` (1) ──▶ (*) `Fact_Orders[year_cust_state_key]`

---

## چک‌لیست سریع قبل از بستن Power Query و ساخت نمودارها
1. همه `zip_code_prefix`ها در تمام جداول دقیقاً ۵ کاراکتر و از نوع **`Text`** هستند؟
2. جدول `Dim_Geolocation` فقط ۱ ردیف به ازای هر `zip_code_prefix` دارد (`19,015` یا `19,004` پس از حذف ۱۱ مختصات خارج از برزیل)؟
3. تمام دسته‌بندی‌های `Dim_Products` به انگلیسی ترجمه و ۶۱۰ ردیف خالی برچسب‌گذاری شده‌اند؟
4. در `Fact_Order_Payments` مقدار `boleto` به `bank_slip` تغییر یافته است؟
5. در `Dim_Sellers` هیچ ایمیل، کد پستی یا عبارت `sp / sp` در ستون شهر باقی نمانده است؟
6. در `Fact_Closed_Deals` مقدار `jewerly` به `jewelry` اصلاح شده است؟
7. تمام عنوان‌ها، برچسب‌ها و محورهای داشبورد به **زبان انگلیسی** تنظیم شده‌اند؟
