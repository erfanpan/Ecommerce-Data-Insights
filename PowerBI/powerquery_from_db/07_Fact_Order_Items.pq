// Query Name: Fact_Order_Items
let
    Source = fnLoadSource("order_items"),
    Typed = Table.TransformColumnTypes(Source, {
        {"order_id", type text},
        {"item_number", Int64.Type},
        {"product_id", type text},
        {"seller_id", type text},
        {"shipping_limit_date", type datetime},
        {"price", type number},
        {"freight_value", type number}
    }, "en-US"),
    AddedGMV = Table.AddColumn(Typed, "item_gmv_brl", each [price] + [freight_value], type number)
in
    AddedGMV
