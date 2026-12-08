// Query Name: Dim_Customers
let
    Source = fnLoadSource("customers"),
    Typed = Table.TransformColumnTypes(Source, {
        {"customer_id", type text},
        {"customer_unique_id", type text},
        {"zip_code_prefix", type text},
        {"customer_city", type text},
        {"customer_state", type text}
    }),
    Renamed = Table.RenameColumns(Typed, {{"customer_state", "customer_state_code"}}),
    Cleaned = Table.TransformColumns(Renamed, {
        {"zip_code_prefix", each Text.PadStart(Text.Trim(_), 5, "0"), type text},
        {"customer_city", each Text.Proper(Text.Trim(_)), type text},
        {"customer_state_code", each Text.Upper(Text.Trim(_)), type text}
    }),
    StatesBuf = Table.Buffer(Ref_Brazil_States),
    StateNameRec = Record.FromList(StatesBuf[state_name], StatesBuf[state_code]),
    RegionRec = Record.FromList(StatesBuf[region], StatesBuf[state_code]),
    AddedStateName = Table.AddColumn(Cleaned, "customer_state_name", each Record.FieldOrDefault(StateNameRec, [customer_state_code], null), type text),
    AddedRegion = Table.AddColumn(AddedStateName, "customer_region", each Record.FieldOrDefault(RegionRec, [customer_state_code], null), type text),
    AddedCountry = Table.AddColumn(AddedRegion, "customer_country", each "Brazil", type text)
in
    AddedCountry
