// Query Name: Dim_Marketing_Leads
let
    Source = fnLoadSource("marketing_leads"),
    Typed = Table.TransformColumnTypes(Source, {
        {"mql_id", type text},
        {"first_contact_date", type date},
        {"landing_page_id", type text},
        {"origin", type text}
    }, "en-US"),
    FilledOrigin = Table.TransformColumns(Typed, {
        {"origin", each if _ = null or Text.Trim(_) = "" then "unknown" else Text.Trim(_), type text}
    }),
    AddedOriginLabel = Table.AddColumn(FilledOrigin, "origin_label", each Text.Proper(Text.Replace([origin], "_", " ")), type text)
in
    AddedOriginLabel
