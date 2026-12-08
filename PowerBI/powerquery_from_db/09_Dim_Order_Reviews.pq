// Query Name: Dim_Order_Reviews
// Drops review_message/review_title from Power BI if you want an even lighter model;
// here keeps clean flags + review_score for instant loading (1:1 per order_id).
let
    Source = fnLoadSource("order_reviews"),
    Typed = Table.TransformColumnTypes(Source, {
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
    AddedFlags = Table.AddColumn(
        Table.AddColumn(DedupedPerOrder, "is_dissatisfied", each [review_score] <= 2, type logical),
        "has_review_text",
        each ([review_title] <> null and [review_title] <> "") or ([review_message] <> null and [review_message] <> ""),
        type logical
    ),
    // Keep lightweight columns needed for Power BI (NLP text is already scored in q2_* tables)
    SelectedCols = Table.SelectColumns(AddedFlags, {"review_key", "review_id", "order_id", "review_score", "review_creation_date", "is_dissatisfied", "has_review_text"})
in
    SelectedCols
