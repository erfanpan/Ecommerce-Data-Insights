# گزارش کامل مرحله چهارم: ساخت دیتافریم‌های آماده برای تحلیل آماری و یادگیری ماشین

## ۱. هدف و معماری این مرحله
پس از استانداردسازی داده‌ها (`localized/`)، غنی‌سازی با داده‌های بیرونی (`enriched/`) و انجام تحلیل اکتشافی (`03_eda/`)، تمام جداول در یک پایپ‌لاین مهندسی ویژگی یکپارچه به **۵ دیتافریم تحلیلی آماده** (ذخیره‌شده در پوشه `datasets_ready/`) تبدیل شدند تا هر تسک اصلی پروژه بدون تکرار عملیات Join، بدون باگ تجمیع و بدون نشت اطلاعات (Data Leakage) به صورت مستقیم و بازتولیدپذیر اجرا شود.

* **اسکریپت اجرایی:** `04_feature_engineering/build_task_datasets.py`
* **مسیر خروجی‌ها:** `datasets_ready/*.csv`

---

## ۲. دیتافریم‌های تولیدشده و شرح دقیق ویژگی‌ها

### ۱) `stats_orders.csv` — دیتافریم تحلیل آماری و آزمون‌های فرض
* **ابعاد:** `99,441` ردیف × `66` ستون (در سطح **یک ردیف به ازای هر سفارش / `order_id`**).
* **کاربرد:** پاسخ به ۳ سوال مستقیم مدیران و فرضیه‌های تکمیلی کسب‌وکاری در بخش تحلیل آماری.
* **گروه ویژگی‌های مهندسی‌شده:**
  * **درآمد و کد تخفیف (پاسخ به سوال مدیر درباره Voucher):**
    * `items_price_brl`: جمع قیمت کالاهای سفارش
    * `freight_value_brl`: جمع هزینه ارسال اقلام سفارش
    * `order_gmv_brl`: ارزش کل ناخالص سفارش (`items_price_brl + freight_value_brl`)
    * `total_payment_brl`: مجموع پرداخت ثبت‌شده
    * `voucher_payment_brl` و `non_voucher_payment_brl`: تفکیک سهم پرداخت‌شده از طریق کد تخفیف (`voucher`) از پرداخت نقدی/کارتی واقعی، برای بررسی دقیق‌تر تفاوت درآمد ناخالص و خالص
    * `has_voucher` (`3,866` سفارش دارای واچر در کل سفارش‌ها و `95,574` سفارش بدون واچر)، `has_credit_card`، `has_bank_slip`، `primary_payment_type`، `max_installments`
  * **فاصله جغرافیایی و لجستیک (پاسخ به سوال رابطه فاصله و هزینه حمل):**
    * `mean_distance_km` و `max_distance_km`: فاصله واقعی **Haversine** بر حسب کیلومتر بین مختصات مرکز کد پستی فروشنده و مشتری (با فیلتر کردن ۱۱ مختصات نامعتبر خارج از محدوده جغرافیایی برزیل)
    * `is_same_state` و `is_same_region`: پرچم هم‌استانی و هم‌منطقه‌ای بودن فروشنده و مشتری
    * `item_count`، `unique_sellers_count`، `unique_categories_count`، `total_weight_g`، `total_volume_cm3`، `freight_to_price_ratio`
  * **زمان‌بندی تحویل و رضایت مشتری (پاسخ به سوال تاخیر تحویل و امتیاز پایین):**
    * `approval_hours`: فاصله تایید پرداخت تا ثبت سفارش (ساعت)
    * `seller_dispatch_days`: زمان آماده‌سازی فروشنده تا تحویل به شرکت حمل (روز)
    * `carrier_transit_days`: زمان حمل‌ونقل شرکت پست/لجستیک تا تحویل به مشتری (روز)
    * `actual_delivery_days` و `estimated_lead_days`: کل زمان تحویل واقعی و تخمینی (روز)
    * `delay_days`: تفاضل تحویل واقعی از تاریخ تخمینی (مقدار مثبت = تاخیر، مقدار منفی = تحویل زودتر از موعد)
    * `is_late`: باینری (`1` اگر `delivered_customer_date > estimated_delivery_date`)
    * `review_score`، `is_dissatisfied` (`review_score <= 2`)، `has_review_text`
  * **متغیرهای غنی‌سازی‌شده (برای فرضیه‌های تکمیلی):**
    * `actual_transit_national_holidays`، `actual_transit_state_holidays`، `actual_transit_total_holidays`: تعداد تعطیلات رسمی اجباری (کشوری و استانی مقصد) که در بازه واقعی بین ثبت تا تحویل سفارش افتاده‌اند (میانگین `0.476` تعطیلی به ازای هر سفارش تحویل‌شده).
    * `expected_window_total_holidays`: تعداد تعطیلات اجباری در بازه برآوردشده تحویل.
    * `is_funnel_acquired_seller`: پرچم فروشندگان جذب‌شده از فانل بازاریابی (`closed_deals`؛ `4,455` سفارش).
    * شاخص‌های اجتماعی-اقتصادی ایالت مشتری در سال سفارش (`cust_state_population`, `cust_state_gdp_per_capita_brl`, `cust_state_gini_index`, `cust_state_internet_usage_pct`, `cust_state_unemployment_pct`, `cust_state_idhm_2010`).

---

### ۲) `ml_customer_segmentation.csv` — دیتافریم بخش‌بندی مشتریان (ML1)
* **ابعاد:** `94,990` ردیف × `32` ستون (در سطح **یک ردیف به ازای هر مشتری واقعی / `customer_unique_id`**).
* **سیاست فیلتر و تجمیع:**
  * سفارش‌های `canceled` و `unavailable` کنار گذاشته شدند تا رفتار خرید واقعی مشتریان مدل شود (در این مجموعه `2,888` مشتری معادل `3.04%` تکرار خرید داشته‌اند).
  * تاریخ اسنپ‌شات `RFM` برابر با یک روز پس از آخرین سفارش معتبر مجموعه محاسبه شده است.
* **ویژگی‌های اصلی:**
  * **معیارهای RFM و ماندگاری:** `recency_days`, `frequency_orders`, `monetary_gmv_brl`, `monetary_items_brl`, `avg_order_gmv_brl`, `tenure_days`, `is_repeat_buyer`
  * **سبد و تنوع کالا:** `total_items`, `avg_items_per_order`, `distinct_categories`, `avg_weight_g`, `total_freight_brl`, `freight_share_of_gmv`
  * **الگوی پرداخت:** `voucher_order_share`, `credit_card_order_share`, `bank_slip_order_share`, `total_voucher_brl`, `avg_max_installments`
  * **تجربه لجستیک و رضایت:** `avg_distance_km`, `same_state_order_share`, `late_delivery_rate`, `avg_delay_days`, `avg_review_score`, `dissatisfied_order_rate`
  * **زمینه جغرافیایی و اقتصادی:** `customer_state_code`, `customer_region`, `cust_state_gdp_per_capita_brl`, `cust_state_internet_usage_pct`, `cust_state_idhm_2010`

---

### ۳) `ml_review_dissatisfaction.csv` — دیتافریم تشخیص نارضایتی از متن نظرات (ML2 - NLP)
* **ابعاد:** `99,224` ردیف × `16` ستون (در سطح **یک ردیف به ازای هر نظر / `review_key`**).
* **متغیر هدف:** `is_dissatisfied` (`1` برای `review_score <= 2` شامل `14,575` ردیف معادل `14.69%`؛ و `0` برای امتیاز ۳ تا ۵).
* **سیاست جلوگیری از نشت اطلاعات (Leakage Prevention):**
  * از اضافه کردن متغیرهای پسینی یا خود امتیاز به عنوان ویژگی خودداری شده است.
  * ستون `purchase_timestamp` و `review_creation_date` برای تقسیم‌بندی زمانی (Time-based Split) آموزش/اعتبارسنجی/آزمون گنجانده شده‌اند تا مدل با داده‌های آینده تست نشود.
* **ویژگی‌های متنی و ساختاری:**
  * `review_title` (`11,566` غیرخالی)، `review_message` (`40,950` غیرخالی)، `combined_text` (`42,687` رکورد دارای متن ترکیبی؛ `56,537` رکورد کاملاً بدون متن)
  * `has_title`, `has_message`, `has_any_text`, `text_char_len`, `text_word_len`
  * حفظ زبان اصلی پرتغالی برای بردارسازی دقیق با **TF-IDF** و پردازش ایست‌واژه‌های پرتغالی.

---

### ۴) `ml_delivery_delay_prediction.csv` — دیتافریم پیش‌بینی ریسک تاخیر تحویل (ML3 - کاربردی عملیات)
* **ابعاد:** `96,456` ردیف × `31` ستون (سفارش‌های `delivered` دارای تاریخ واقعی تحویل، تخمینی و تایید پرداخت).
* **متغیر هدف:** `is_late` (`1` برای تحویل با تاخیر شامل `7,826` سفارش معادل `8.11%`؛ و `delay_days` برای تحلیل تکمیلی/رگرسیون).
* **سیاست سخت‌گیرانه عدم نشت اطلاعات:**
  * این مدل قرار است **در لحظه تایید سفارش** به تیم عملیات هشدار ریسک تاخیر بدهد؛ بنابراین **هیچ ویژگی پسا-ارسالی** (مانند `delivered_carrier_date`, `seller_dispatch_days`, `carrier_transit_days`, یا `review_score`) در آن قرار داده **نشده است**.
  * تمام ویژگی‌ها در زمان خرید و تایید قابل محاسبه‌اند: `purchase_month`, `purchase_dow`, `purchase_hour`, `approval_hours`, `estimated_lead_days`, `expected_window_total_holidays` (تعطیلات رسمی در پنجره تخمینی تحویل)، `mean_distance_km`, `max_distance_km`, `is_same_state`, `is_same_region`, `item_count`, `items_price_brl`, `freight_value_brl`, `freight_to_price_ratio`, `total_weight_g`, `total_volume_cm3`, `primary_category`, `primary_payment_type`, `customer_state_code`, `seller_state_code`, `is_funnel_acquired_seller` و شاخص‌های ایالتی `IBGE`.

---

### ۵) `ml_funnel_conversion.csv` — دیتافریم پیش‌بینی تبدیل سرنخ در فانل بازاریابی (ML3 - گزینه مکمل فروش)
* **ابعاد:** `8,000` ردیف × `9` ستون (در سطح **یک ردیف به ازای هر سرنخ / `mql_id`**).
* **متغیر هدف:** `is_converted` (`1` برای سرنخ‌هایی که به `closed_deals` تبدیل شده‌اند شامل `842` مورد معادل `10.53%`).
* **ویژگی‌های پیش از تبدیل (بدون نشت):** فقط اطلاعات موجود در لحظه ثبت سرنخ (`first_contact_date`, `contact_year`, `contact_month`, `contact_dow`, `origin`, `landing_page_id`, `landing_page_mql_volume`) حفظ شده‌اند و ستون‌های پسا-تبدیل (`won_date`, `sdr_id`, `sr_id`, `business_segment`) حذف شده‌اند.

---

## ۳. نحوه بازتولید
```powershell
C:\Users\ASUS\AppData\Local\Programs\Python\Python310\python.exe 04_feature_engineering/build_task_datasets.py
```
