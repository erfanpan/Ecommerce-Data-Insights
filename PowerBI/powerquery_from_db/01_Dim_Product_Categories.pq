// Query Name: Dim_Product_Categories
// Fast DB/Cleaned source + completes 2 missing English names + fixes 4 typos + adds label
let
    Source = fnLoadSource("product_categories"),
    Typed = Table.TransformColumnTypes(Source, {{"category_name", type text}, {"category_name_english", type text}}),
    Renamed = Table.RenameColumns(Typed, {
        {"category_name", "category_name_pt"},
        {"category_name_english", "category_name_en"}
    }),
    FilledMissing = Table.AddColumn(
        Renamed,
        "category_en_clean",
        each if [category_name_pt] = "pc_gamer" then "gaming_pc"
             else if [category_name_pt] = "portateis_cozinha_e_preparadores_de_alimentos" then "portable_kitchen_and_food_preparers"
             else if [category_name_en] = "home_confort" then "home_comfort"
             else if [category_name_en] = "costruction_tools_tools" then "construction_tools_tools"
             else if [category_name_en] = "costruction_tools_garden" then "construction_tools_garden"
             else if [category_name_en] = "fashio_female_clothing" then "fashion_female_clothing"
             else [category_name_en],
        type text
    ),
    Cleaned = Table.RenameColumns(Table.RemoveColumns(FilledMissing, {"category_name_en"}), {{"category_en_clean", "category_name_en"}}),
    AddedLabel = Table.AddColumn(Cleaned, "category_label", each Text.Proper(Text.Replace([category_name_en], "_", " ")), type text)
in
    AddedLabel
