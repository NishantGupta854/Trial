// Query name: Product   (Dimension)
// Showcases: invoking a custom function on a column, conditional column (price band),
// a numeric sort-key column for "Sort by column" in the model.
let
    Source = fnReadCsv("dim_product.csv"),
    Typed = Table.TransformColumnTypes(Source, {
        {"ProductKey", Int64.Type}, {"ProductName", type text}, {"Subcategory", type text},
        {"Category", type text}, {"Brand", type text}, {"UnitCost", Currency.Type},
        {"ListPrice", Currency.Type}, {"LaunchDate", type date}
    }, "en-US"),
    // Product names have stray / double spaces in the source. Text.Proper would
    // mangle "2.0" style model names, so only trim + collapse spaces here.
    CleanNames = Table.TransformColumns(Typed, {{"ProductName", each
        Text.Combine(List.Select(Text.Split(Text.Trim(_), " "), each _ <> ""), " "), type text}}),
    Renamed = Table.RenameColumns(CleanNames, {{"ProductName", "Product"}}),
    AddPriceBand = Table.AddColumn(Renamed, "Price Band", each
        if [ListPrice] < 50 then "Budget (<$50)"
        else if [ListPrice] < 150 then "Mid ($50-149)"
        else if [ListPrice] < 500 then "Premium ($150-499)"
        else "Luxury ($500+)", type text),
    AddPriceBandSort = Table.AddColumn(AddPriceBand, "Price Band Sort", each
        if [ListPrice] < 50 then 1 else if [ListPrice] < 150 then 2
        else if [ListPrice] < 500 then 3 else 4, Int64.Type),
    AddMarginPct = Table.AddColumn(AddPriceBandSort, "List Margin %",
        each Number.Round(1 - [UnitCost] / [ListPrice], 3), Percentage.Type)
in
    AddMarginPct
