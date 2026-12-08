// Query Name: Dim_Marketing_Leads
// Depends on: pProjectRoot
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\marketing-funnel\olist_marketing_qualified_leads_dataset.csv"),
        [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"mql_id", type text},
        {"first_contact_date", type date},
        {"landing_page_id", type text},
        {"origin", type text}
    }, "en-US"),
    FilledOrigin = Table.TransformColumns(Typed, {
        {"origin", each if _ = null or Text.Trim(_) = "" then "unknown" else Text.Trim(_), type text}
    }),
    AddedOriginLabel = Table.AddColumn(
        FilledOrigin,
        "origin_label",
        each Text.Proper(Text.Replace([origin], "_", " ")),
        type text
    )
in
    AddedOriginLabel
