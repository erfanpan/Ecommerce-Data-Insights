// Query Name: Dim_Date
// Depends on: Dim_Holidays
// Note: After loading, select Dim_Date -> Table Tools -> Mark as Date Table (Date column).
let
    StartDate = #date(2016, 9, 1),
    EndDate = #date(2018, 12, 31),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    ToTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
    Typed = Table.TransformColumnTypes(ToTable, {{"Date", type date}}),
    AddedYear = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    AddedQuarter = Table.AddColumn(AddedYear, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
    AddedMonthNum = Table.AddColumn(AddedQuarter, "Month_Number", each Date.Month([Date]), Int64.Type),
    AddedMonthName = Table.AddColumn(AddedMonthNum, "Month_Name", each Date.MonthName([Date], "en-US"), type text),
    AddedYearMonth = Table.AddColumn(AddedMonthName, "Year_Month", each Date.ToText([Date], "yyyy-MM"), type text),
    AddedYearMonthSort = Table.AddColumn(AddedYearMonth, "Year_Month_Sort", each Date.Year([Date]) * 100 + Date.Month([Date]), Int64.Type),
    AddedDayOfWeek = Table.AddColumn(AddedYearMonthSort, "Day_of_Week", each Date.DayOfWeekName([Date], "en-US"), type text),
    AddedIsWeekend = Table.AddColumn(AddedDayOfWeek, "Is_Weekend", each Date.DayOfWeek([Date], Day.Monday) >= 5, type logical),
    // Join mandatory national holidays from Dim_Holidays
    NatHolidays = Table.Buffer(
        Table.Distinct(
            Table.SelectRows(Dim_Holidays, each [scope] = "national" and [is_mandatory] = true),
            {"date"}
        )
    ),
    MergedHol = Table.NestedJoin(AddedIsWeekend, {"Date"}, NatHolidays, {"date"}, "H", JoinKind.LeftOuter),
    ExpandedHol = Table.ExpandTableColumn(MergedHol, "H", {"holiday_name_en"}, {"National_Holiday_Name"}),
    AddedIsHol = Table.AddColumn(ExpandedHol, "Is_National_Holiday", each [National_Holiday_Name] <> null, type logical)
in
    AddedIsHol
