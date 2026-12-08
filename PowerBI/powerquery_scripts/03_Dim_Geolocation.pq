// Query Name: Dim_Geolocation
// Depends on: pProjectRoot, fnCleanCity, Ref_Brazil_States
// Optimized: groups 1M raw rows first, then cleans only the 19k unique zip rows.
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_geolocation_dataset.csv"),
        [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"geolocation_zip_code_prefix", type text},
        {"geolocation_lat", type number},
        {"geolocation_lng", type number},
        {"geolocation_city", type text},
        {"geolocation_state", type text}
    }, "en-US"),
    FilteredBrazil = Table.SelectRows(
        Typed,
        each [geolocation_lat] >= -34.0 and [geolocation_lat] <= 6.0
         and [geolocation_lng] >= -74.5 and [geolocation_lng] <= -34.0
    ),
    Grouped = Table.Group(
        FilteredBrazil,
        {"geolocation_zip_code_prefix"},
        {
            {"latitude", each Number.Round(List.Average([geolocation_lat]), 4), type number},
            {"longitude", each Number.Round(List.Average([geolocation_lng]), 4), type number},
            {"city_raw", each List.First([geolocation_city]), type text},
            {"state_code", each Text.Upper(Text.Trim(List.First([geolocation_state]))), type text}
        }
    ),
    Renamed = Table.RenameColumns(Grouped, {{"geolocation_zip_code_prefix", "zip_code_prefix"}}),
    PaddedZip = Table.TransformColumns(Renamed, {
        {"zip_code_prefix", each Text.PadStart(Text.Trim(_), 5, "0"), type text}
    }),
    AddedCity = Table.AddColumn(PaddedZip, "city", each fnCleanCity([city_raw]), type text),
    RemovedRaw = Table.RemoveColumns(AddedCity, {"city_raw"}),
    StatesBuf = Table.Buffer(Ref_Brazil_States),
    StateNameRec = Record.FromList(StatesBuf[state_name], StatesBuf[state_code]),
    RegionRec = Record.FromList(StatesBuf[region], StatesBuf[state_code]),
    AddedStateName = Table.AddColumn(RemovedRaw, "state_name", each Record.FieldOrDefault(StateNameRec, [state_code], null), type text),
    AddedRegion = Table.AddColumn(AddedStateName, "region", each Record.FieldOrDefault(RegionRec, [state_code], null), type text),
    AddedCountry = Table.AddColumn(AddedRegion, "country", each "Brazil", type text)
in
    AddedCountry
