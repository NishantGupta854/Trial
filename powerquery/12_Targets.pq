// Query name: Targets   (Fact table at Month x Region x Category grain)
// Showcases: UNPIVOT (wide months -> long rows), building a date from text parts.
// Source layout: Year | Region | Category | Jan | Feb | ... | Dec
let
    Source = fnReadCsv("targets_wide.csv"),
    Unpivoted = Table.UnpivotOtherColumns(Source, {"Year", "Region", "Category"}, "Month", "Target"),
    // Turn "2024" + "Mar" into the first day of the month (2024-03-01)
    AddDate = Table.AddColumn(Unpivoted, "Date", each
        Date.FromText("01 " & [Month] & " " & [Year], [Format = "dd MMM yyyy", Culture = "en-US"]),
        type date),
    Typed = Table.TransformColumnTypes(AddDate, {
        {"Region", type text}, {"Category", type text}, {"Target", Currency.Type}
    }, "en-US"),
    Final = Table.SelectColumns(Typed, {"Date", "Region", "Category", "Target"})
in
    Final
