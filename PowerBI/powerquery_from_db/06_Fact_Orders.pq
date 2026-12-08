// Query Name: Fact_Orders
let
    Source = fnLoadSource("orders"),
    Typed = Table.TransformColumnTypes(Source, {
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
    AddedActualDays = Table.AddColumn(AddedPurchaseDate, "actual_delivery_days", each if [delivered_customer_date] <> null then Duration.TotalDays([delivered_customer_date] - [purchase_timestamp]) else null, type number),
    AddedEstDays = Table.AddColumn(AddedActualDays, "estimated_lead_days", each if [estimated_delivery_date] <> null then Duration.TotalDays([estimated_delivery_date] - [purchase_timestamp]) else null, type number),
    AddedSellerDays = Table.AddColumn(AddedEstDays, "seller_dispatch_days", each if [delivered_carrier_date] <> null and [approved_at] <> null then Duration.TotalDays([delivered_carrier_date] - [approved_at]) else null, type number),
    AddedCarrierDays = Table.AddColumn(AddedSellerDays, "carrier_transit_days", each if [delivered_customer_date] <> null and [delivered_carrier_date] <> null then Duration.TotalDays([delivered_customer_date] - [delivered_carrier_date]) else null, type number),
    AddedDelayDays = Table.AddColumn(AddedCarrierDays, "delay_days", each if [delivered_customer_date] <> null and [estimated_delivery_date] <> null then Duration.TotalDays([delivered_customer_date] - [estimated_delivery_date]) else null, type number),
    AddedIsLate = Table.AddColumn(AddedDelayDays, "is_late", each if [delivered_customer_date] <> null and [estimated_delivery_date] <> null then [delivered_customer_date] > [estimated_delivery_date] else null, type logical)
in
    AddedIsLate
