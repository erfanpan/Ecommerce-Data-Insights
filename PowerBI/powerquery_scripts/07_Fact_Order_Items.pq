// Query Name: Fact_Order_Items
// Depends on: pProjectRoot
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_order_items_dataset.csv"),
        [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {{"order_item_id", "item_number"}}),
    Typed = Table.TransformColumnTypes(Renamed, {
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
