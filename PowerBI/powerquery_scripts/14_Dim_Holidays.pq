// Query Name: Dim_Holidays
// Depends on: pProjectRoot (loads enriched/brazil_holidays_2016_2018.csv)
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\enriched\brazil_holidays_2016_2018.csv"),
        [Delimiter=",", Columns=8, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"date", type date},
        {"year", Int64.Type},
        {"scope", type text},
        {"state_code", type text},
        {"holiday_name_pt", type text},
        {"holiday_name_en", type text},
        {"is_mandatory", type logical},
        {"source", type text}
    }, "en-US")
in
    Typed
