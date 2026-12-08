// Query Name: Dim_Geolocation
// Reads 19,015 pre-aggregated zip rows from olist_db (80x faster than 1M-row raw CSV!)
let
    Source = fnLoadSource("geolocation"),
    Typed = Table.TransformColumnTypes(Source, {
        {"zip_code_prefix", type text},
        {"latitude", type number},
        {"longitude", type number},
        {"city", type text},
        {"state", type text}
    }, "en-US"),
    FilteredBrazil = Table.SelectRows(
        Typed,
        each [latitude] >= -34.0 and [latitude] <= 6.0 and [longitude] >= -74.5 and [longitude] <= -34.0
    ),
    Renamed = Table.RenameColumns(FilteredBrazil, {{"state", "state_code"}}),
    Cleaned = Table.TransformColumns(Renamed, {
        {"zip_code_prefix", each Text.PadStart(Text.Trim(_), 5, "0"), type text},
        {"city", each fnCleanCity(_), type text},
        {"state_code", each Text.Upper(Text.Trim(_)), type text}
    }),
    StatesBuf = Table.Buffer(Ref_Brazil_States),
    StateNameRec = Record.FromList(StatesBuf[state_name], StatesBuf[state_code]),
    RegionRec = Record.FromList(StatesBuf[region], StatesBuf[state_code]),
    AddedStateName = Table.AddColumn(Cleaned, "state_name", each Record.FieldOrDefault(StateNameRec, [state_code], null), type text),
    AddedRegion = Table.AddColumn(AddedStateName, "region", each Record.FieldOrDefault(RegionRec, [state_code], null), type text),
    AddedCountry = Table.AddColumn(AddedRegion, "country", each "Brazil", type text)
in
    AddedCountry
