// Query Name: Dim_Order_Reviews
// Depends on: pProjectRoot
// Optimized: skips heavy 99k-row full-text sort and only strips newlines when present.
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_order_reviews_dataset.csv"),
        [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    AddedKey = Table.AddIndexColumn(Promoted, "review_key", 1, 1, Int64.Type),
    Renamed = Table.RenameColumns(AddedKey, {
        {"review_comment_title", "review_title"},
        {"review_comment_message", "review_message"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {
        {"review_key", Int64.Type},
        {"review_id", type text},
        {"order_id", type text},
        {"review_score", Int64.Type},
        {"review_title", type text},
        {"review_message", type text},
        {"review_creation_date", type datetime},
        {"review_answer_timestamp", type datetime}
    }, "en-US"),
    DedupedPerOrder = Table.Distinct(Typed, {"order_id"}),
    CleanText = Table.TransformColumns(DedupedPerOrder, {
        {"review_title", each if _ = null or _ = "" then null else if Text.Contains(_, "#(lf)") or Text.Contains(_, "#(cr)") then Text.Trim(Text.Replace(Text.Replace(_, "#(cr)", " "), "#(lf)", " ")) else Text.Trim(_), type text},
        {"review_message", each if _ = null or _ = "" then null else if Text.Contains(_, "#(lf)") or Text.Contains(_, "#(cr)") then Text.Trim(Text.Replace(Text.Replace(_, "#(cr)", " "), "#(lf)", " ")) else Text.Trim(_), type text}
    }),
    AddedFlags = Table.AddColumn(
        Table.AddColumn(CleanText, "is_dissatisfied", each [review_score] <= 2, type logical),
        "has_review_text",
        each [review_title] <> null or [review_message] <> null,
        type logical
    )
in
    AddedFlags
