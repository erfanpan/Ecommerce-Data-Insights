// Query Name: Dim_State_SocioEconomic
// Depends on: pProjectRoot (loads enriched/brazil_state_socioeconomic_2016_2018.csv)
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\enriched\brazil_state_socioeconomic_2016_2018.csv"),
        [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"year", Int64.Type},
        {"state_code", type text},
        {"state_name", type text},
        {"region", type text},
        {"population", Int64.Type},
        {"gdp_million_brl", type number},
        {"gdp_per_capita_brl", type number},
        {"gini_index", type number},
        {"internet_usage_pct", type number},
        {"unemployment_rate_pct", type number},
        {"idhm_2010", type number}
    }, "en-US"),
    AddedKey = Table.AddColumn(
        Typed,
        "year_state_key",
        each Text.From([year]) & "-" & [state_code],
        type text
    )
in
    AddedKey
