// Query Name: fnLoadSource
// Requires Parameters:
//   pSourceMode  (Text): "MySQL" or "CleanedCSV"
//   pProjectRoot (Text): e.g. E:\Pycharm Project\quera\last_project
(tableName as text) as table =>
let
    Result =
        if pSourceMode = "MySQL" then
            MySQL.Database("127.0.0.1:3306", "olist_db"){[Schema="olist_db", Item=tableName]}[Data]
        else
            Table.PromoteHeaders(
                Csv.Document(
                    File.Contents(pProjectRoot & "\cleaned\" & tableName & ".csv"),
                    [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
                ),
                [PromoteAllScalars=true]
            )
in
    Result
