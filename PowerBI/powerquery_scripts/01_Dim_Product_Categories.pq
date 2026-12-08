// Query Name: Dim_Product_Categories
// Requires Parameter: pProjectRoot (e.g., E:\Pycharm Project\quera\last_project)
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\product_category_name_translation.csv"),
        [Delimiter=",", Columns=2, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Renamed = Table.RenameColumns(Promoted, {
        {"product_category_name", "category_name_pt"},
        {"product_category_name_english", "category_name_en"}
    }),
    AddedMissing = Table.Combine({
        Renamed,
        #table({"category_name_pt", "category_name_en"}, {
            {"pc_gamer", "gaming_pc"},
            {"portateis_cozinha_e_preparadores_de_alimentos", "portable_kitchen_and_food_preparers"}
        })
    }),
    FixedTypos = Table.TransformColumns(AddedMissing, {
        {"category_name_en", each
            if _ = "home_confort" then "home_comfort"
            else if _ = "costruction_tools_tools" then "construction_tools_tools"
            else if _ = "costruction_tools_garden" then "construction_tools_garden"
            else if _ = "fashio_female_clothing" then "fashion_female_clothing"
            else _, type text}
    }),
    AddedLabel = Table.AddColumn(
        FixedTypos,
        "category_label",
        each Text.Proper(Text.Replace([category_name_en], "_", " ")),
        type text
    ),
    Typed = Table.TransformColumnTypes(AddedLabel, {
        {"category_name_pt", type text},
        {"category_name_en", type text},
        {"category_label", type text}
    })
in
    Typed
