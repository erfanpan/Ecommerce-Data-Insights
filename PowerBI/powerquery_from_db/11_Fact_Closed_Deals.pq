// Query Name: Fact_Closed_Deals
let
    Source = fnLoadSource("closed_deals"),
    Typed = Table.TransformColumnTypes(Source, {
        {"mql_id", type text},
        {"seller_id", type text},
        {"sdr_id", type text},
        {"sr_id", type text},
        {"won_date", type datetime},
        {"business_segment", type text},
        {"lead_type", type text},
        {"lead_behaviour_profile", type text},
        {"has_company", type text},
        {"has_gtin", type text},
        {"average_stock", type text},
        {"business_type", type text},
        {"declared_product_catalog_size", type number},
        {"declared_monthly_revenue", type number}
    }, "en-US"),
    FixedTypo = Table.ReplaceValue(Typed, "jewerly", "jewelry", Replacer.ReplaceValue, {"business_segment"}),
    AddedSegmentLabel = Table.AddColumn(FixedTypo, "business_segment_label", each if [business_segment] = null then "Unknown" else Text.Proper(Text.Replace([business_segment], "_", " ")), type text),
    AddedWonDateOnly = Table.AddColumn(AddedSegmentLabel, "won_date_only", each DateTime.Date([won_date]), type date)
in
    AddedWonDateOnly
