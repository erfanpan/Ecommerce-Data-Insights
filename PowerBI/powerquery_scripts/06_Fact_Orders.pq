// Query Name: Fact_Orders
// Depends on: pProjectRoot (100% independent of Dim_Customers for fast loading!)
// Note: After loading into Power BI, if you need year_cust_state_key to join Dim_State_SocioEconomic,
//       add a 1-line DAX Calculated Column on Fact_Orders:
//       year_cust_state_key = YEAR(Fact_Orders[purchase_date]) & "-" & RELATED(Dim_Customers[customer_state_code])
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_orders_dataset.csv"),
        [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"order_purchase_timestamp", "purchase_timestamp"},
        {"order_approved_at", "approved_at"},
        {"order_delivered_carrier_date", "delivered_carrier_date"},
        {"order_delivered_customer_date", "delivered_customer_date"},
        {"order_estimated_delivery_date", "estimated_delivery_date"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {
        {"order_id", type text},
        {"customer_id", type text},
        {"order_status", type text},
        {"purchase_timestamp", type datetime},
        {"approved_at", type datetime},
        {"delivered_carrier_date", type datetime},
        {"delivered_customer_date", type datetime},
        {"estimated_delivery_date", type datetime}
    }, "en-US"),
    AddedPurchaseDate = Table.AddColumn(Typed, "purchase_date", each DateTime.Date([purchase_timestamp]), type date),
    AddedActualDays = Table.AddColumn(
        AddedPurchaseDate,
        "actual_delivery_days",
        each if [delivered_customer_date] <> null then Duration.TotalDays([delivered_customer_date] - [purchase_timestamp]) else null,
        type number
    ),
    AddedEstDays = Table.AddColumn(
        AddedActualDays,
        "estimated_lead_days",
        each if [estimated_delivery_date] <> null then Duration.TotalDays([estimated_delivery_date] - [purchase_timestamp]) else null,
        type number
    ),
    AddedSellerDays = Table.AddColumn(
        AddedEstDays,
        "seller_dispatch_days",
        each if [delivered_carrier_date] <> null and [approved_at] <> null
             then Duration.TotalDays([delivered_carrier_date] - [approved_at]) else null,
        type number
    ),
    AddedCarrierDays = Table.AddColumn(
        AddedSellerDays,
        "carrier_transit_days",
        each if [delivered_customer_date] <> null and [delivered_carrier_date] <> null
             then Duration.TotalDays([delivered_customer_date] - [delivered_carrier_date]) else null,
        type number
    ),
    AddedDelayDays = Table.AddColumn(
        AddedCarrierDays,
        "delay_days",
        each if [delivered_customer_date] <> null and [estimated_delivery_date] <> null
             then Duration.TotalDays([delivered_customer_date] - [estimated_delivery_date]) else null,
        type number
    ),
    AddedIsLate = Table.AddColumn(
        AddedDelayDays,
        "is_late",
        each if [delivered_customer_date] <> null and [estimated_delivery_date] <> null
             then [delivered_customer_date] > [estimated_delivery_date] else null,
        type logical
    )
in
    AddedIsLate
