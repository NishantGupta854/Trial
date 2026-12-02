// Query name: Date   (Date dimension, generated in M)
// Showcases: List.Dates, dynamic range driven by the data, calendar + fiscal
// attributes, numeric sort keys. Fiscal year starts 1 July (FY26 = Jul-2025..Jun-2026).
// After loading: Table tools > Mark as date table > 'Date'[Date].
let
    FirstYear = Date.Year(List.Min(Sales[OrderDate])),
    LastYear  = Date.Year(List.Max(Sales[OrderDate])),
    StartDate = #date(FirstYear, 1, 1),
    EndDate   = #date(LastYear, 12, 31),
    DayCount  = Duration.Days(EndDate - StartDate) + 1,

    Dates   = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    AsTable = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed   = Table.TransformColumnTypes(AsTable, {{"Date", type date}}),

    AddCols = Table.AddColumn(Typed, "Attrs", each
        let
            d  = [Date],
            y  = Date.Year(d),
            m  = Date.Month(d),
            q  = Date.QuarterOfYear(d),
            fy = if m >= 7 then y + 1 else y,
            fm = if m >= 7 then m - 6 else m + 6
        in [
            Year              = y,
            Quarter           = "Q" & Text.From(q),
            #"Year Quarter"   = Text.From(y) & " Q" & Text.From(q),
            YearQuarterKey    = y * 10 + q,
            #"Month Number"   = m,
            Month             = Date.ToText(d, [Format = "MMM", Culture = "en-US"]),
            #"Month Year"     = Date.ToText(d, [Format = "MMM yyyy", Culture = "en-US"]),
            YearMonthKey      = y * 100 + m,
            #"Week of Year"   = Date.WeekOfYear(d, Day.Monday),
            #"Day of Week Number" = Date.DayOfWeek(d, Day.Monday) + 1,
            #"Day Name"       = Date.ToText(d, [Format = "ddd", Culture = "en-US"]),
            #"Is Weekend"     = Date.DayOfWeek(d, Day.Monday) >= 5,
            #"Fiscal Year"    = "FY" & Text.End(Text.From(fy), 2),
            #"Fiscal Quarter" = "FQ" & Text.From(Number.RoundUp(fm / 3)),
            #"Fiscal Month Number" = fm
        ]),
    Expanded = Table.ExpandRecordColumn(AddCols, "Attrs", {
        "Year", "Quarter", "Year Quarter", "YearQuarterKey", "Month Number", "Month",
        "Month Year", "YearMonthKey", "Week of Year", "Day of Week Number", "Day Name",
        "Is Weekend", "Fiscal Year", "Fiscal Quarter", "Fiscal Month Number"}),
    Final = Table.TransformColumnTypes(Expanded, {
        {"Year", Int64.Type}, {"Quarter", type text}, {"Year Quarter", type text},
        {"YearQuarterKey", Int64.Type}, {"Month Number", Int64.Type}, {"Month", type text},
        {"Month Year", type text}, {"YearMonthKey", Int64.Type}, {"Week of Year", Int64.Type},
        {"Day of Week Number", Int64.Type}, {"Day Name", type text}, {"Is Weekend", type logical},
        {"Fiscal Year", type text}, {"Fiscal Quarter", type text}, {"Fiscal Month Number", Int64.Type}
    })
in
    Final
