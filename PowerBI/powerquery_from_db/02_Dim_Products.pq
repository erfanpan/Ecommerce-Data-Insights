// Query Name: Dim_Products
// Fast O(1) Record lookup for English category names (zero NestedJoin stall)
let
    Source = fnLoadSource("products"),
    Typed = Table.TransformColumnTypes(Source, {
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
    CatEnRec = Record.FromList(CatBuf[category_name_en], CatBuf[category_name_pt]),
    CatLblRec = Record.FromList(CatBuf[category_label], CatBuf[category_name_pt]),
    AddedEn = Table.AddColumn(Typed, "category_en", each if [product_category_name] = null then "uncategorized" else Record.FieldOrDefault(CatEnRec, [product_category_name], "uncategorized"), type text),
    AddedLbl = Table.AddColumn(AddedEn, "category_label", each if [product_category_name] = null then "Uncategorized" else Record.FieldOrDefault(CatLblRec, [product_category_name], "Uncategorized"), type text),
    AddedVol = Table.AddColumn(AddedLbl, "product_volume_cm3", each if [product_length_cm] <> null and [product_height_cm] <> null and [product_width_cm] <> null then [product_length_cm] * [product_height_cm] * [product_width_cm] else null, type number),
    Final = Table.RenameColumns(Table.RemoveColumns(AddedVol, {"product_category_name"}), {{"category_en", "product_category_name"}})
in
    Final
