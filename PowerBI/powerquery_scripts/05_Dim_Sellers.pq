// Query Name: Dim_Sellers
// Depends on: pProjectRoot, fnCleanCity, Ref_Brazil_States, Fact_Closed_Deals
// Optimized: resolves the 9 malformed seller city zips inline so it never re-reads the 58MB geolocation CSV.
let
    Source = Csv.Document(
        File.Contents(pProjectRoot & "\raw data\olist\olist_sellers_dataset.csv"),
        [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
        {"seller_id", type text},
        {"seller_zip_code_prefix", type text},
        {"seller_city", type text},
        {"seller_state", type text}
    }),
    Renamed = Table.RenameColumns(Typed, {
        {"seller_zip_code_prefix", "zip_code_prefix"},
        {"seller_state", "seller_state_code"}
    }),
    Padded = Table.TransformColumns(Renamed, {
        {"zip_code_prefix", each Text.PadStart(Text.Trim(_), 5, "0"), type text},
        {"seller_state_code", each Text.Upper(Text.Trim(_)), type text}
    }),
    ZipOverrides = [
        #"03363" = "Sao Paulo",
        #"04776" = "Sao Paulo",
        #"05141" = "Sao Paulo",
        #"09726" = "Sao Bernardo do Campo",
        #"09861" = "Sao Bernardo do Campo",
        #"12903" = "Braganca Paulista",
        #"16021" = "Aracatuba",
        #"22790" = "Rio de Janeiro",
        #"87025" = "Maringa"
    ],
    AddedCleanCity = Table.AddColumn(
        Padded,
        "seller_city_final",
        each let
            raw = Text.Lower(Text.Trim([seller_city])),
            isBad = Text.Contains(raw, "@")
                or (try Number.FromText(raw) <> null otherwise false)
                or raw = "sp" or Text.StartsWith(raw, "sp /") or Text.StartsWith(raw, "sp/")
                or raw = "sbc" or Text.StartsWith(raw, "sbc/")
        in
            if isBad then Record.FieldOrDefault(ZipOverrides, [zip_code_prefix], fnCleanCity([seller_city]))
            else fnCleanCity([seller_city]),
        type text
    ),
    RemovedOld = Table.RemoveColumns(AddedCleanCity, {"seller_city"}),
    RenamedCity = Table.RenameColumns(RemovedOld, {{"seller_city_final", "seller_city"}}),
    StatesBuf = Table.Buffer(Ref_Brazil_States),
    StateNameRec = Record.FromList(StatesBuf[state_name], StatesBuf[state_code]),
    RegionRec = Record.FromList(StatesBuf[region], StatesBuf[state_code]),
    AddedStateName = Table.AddColumn(RenamedCity, "seller_state_name", each Record.FieldOrDefault(StateNameRec, [seller_state_code], null), type text),
    AddedRegion = Table.AddColumn(AddedStateName, "seller_region", each Record.FieldOrDefault(RegionRec, [seller_state_code], null), type text),
    AddedCountry = Table.AddColumn(AddedRegion, "seller_country", each "Brazil", type text),
    FunnelSellerList = List.Buffer(List.Distinct(Fact_Closed_Deals[seller_id])),
    AddedFunnelFlag = Table.AddColumn(
        AddedCountry,
        "is_funnel_acquired_seller",
        each List.Contains(FunnelSellerList, [seller_id]),
        type logical
    )
in
    AddedFunnelFlag
