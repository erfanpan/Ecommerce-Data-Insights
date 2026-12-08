// Query Name: Fact_Closed_Deals
// Depends on: pProjectRoot
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\marketing-funnel\olist_closed_deals_dataset.csv"),
        [Delimiter=",", Columns=14, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"mql_id", type text},
        {"seller_id", type text},
        {"sdr_id", type text},
        {"sr_id", type text},
        {"won_date", type datetime},
        {"business_segment", type text},
        {"lead_type", type text},
        {"lead_behaviour_profile", type text},
        {"has_company", type logical},
        {"has_gtin", type logical},
        {"average_stock", type text},
        {"business_type", type text},
        {"declared_product_catalog_size", type number},
        {"declared_monthly_revenue", type number}
    }, "en-US"),
    FixedTypo = Table.ReplaceValue(Typed, "jewerly", "jewelry", Replacer.ReplaceValue, {"business_segment"}),
    AddedSegmentLabel = Table.AddColumn(
        FixedTypo,
        "business_segment_label",
        each if [business_segment] = null then "Unknown" else Text.Proper(Text.Replace([business_segment], "_", " ")),
        type text
    ),
    AddedWonDateOnly = Table.AddColumn(AddedSegmentLabel, "won_date_only", each DateTime.Date([won_date]), type date)
in
    AddedWonDateOnly
