// Query Name: Dim_Products
// Depends on: pProjectRoot, Dim_Product_Categories
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_products_dataset.csv"),
        [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"product_name_lenght", "product_name_length"},
        {"product_description_lenght", "product_description_length"},
        {"product_photos_qty", "product_photos_quantity"}
    }),
    Typed = Table.TransformColumnTypes(Renamed, {
        {"product_id", type text},
        {"product_category_name", type text},
        {"product_name_length", Int64.Type},
        {"product_description_length", Int64.Type},
        {"product_photos_quantity", Int64.Type},
        {"product_weight_g", type number},
        {"product_length_cm", type number},
        {"product_height_cm", type number},
        {"product_width_cm", type number}
    }, "en-US"),
    CatBuf = Table.Buffer(Dim_Product_Categories),
    MergedCat = Table.NestedJoin(Typed, {"product_category_name"}, CatBuf, {"category_name_pt"}, "Cat", JoinKind.LeftOuter),
    ExpandedCat = Table.ExpandTableColumn(MergedCat, "Cat", {"category_name_en", "category_label"}, {"category_name_en", "category_label"}),
    FilledUnknown = Table.ReplaceValue(
        Table.ReplaceValue(ExpandedCat, null, "uncategorized", Replacer.ReplaceValue, {"category_name_en"}),
        null, "Uncategorized", Replacer.ReplaceValue, {"category_label"}
    ),
    AddedVolume = Table.AddColumn(
        FilledUnknown,
        "product_volume_cm3",
        each if [product_length_cm] <> null and [product_height_cm] <> null and [product_width_cm] <> null
             then [product_length_cm] * [product_height_cm] * [product_width_cm]
             else null,
        type number
    ),
    RemovedPt = Table.RemoveColumns(AddedVolume, {"product_category_name"}),
    FinalRenamed = Table.RenameColumns(RemovedPt, {{"category_name_en", "product_category_name"}})
in
    FinalRenamed
