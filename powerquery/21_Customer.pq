// Query name: Customer   (Dimension)
// Showcases: cleaning dirty text with a custom function, removing duplicates,
// GROUP BY on another query + MERGE (left outer join) to bring in each
// customer's first purchase date, and cohort columns derived from it.
let
    Source = fnReadCsv("dim_customer.csv"),
    Typed = Table.TransformColumnTypes(Source, {
        {"CustomerKey", Int64.Type}, {"CustomerName", type text}, {"Segment", type text},
        {"AgeGroup", type text}, {"LoyaltyTier", type text}, {"City", type text},
        {"Country", type text}, {"Region", type text}, {"SignupDate", type date}
    }, "en-US"),

    // Source has "consumer", " Consumer ", "CORPORATE", "new york  " etc.
    Cleaned = Table.TransformColumns(Typed, {
        {"Segment", fnCleanText, type text},
        {"City", fnCleanText, type text}
    }),
    // ~40 exact duplicate customer rows in the source
    Deduped = Table.Distinct(Cleaned, {"CustomerKey"}),
    Renamed = Table.RenameColumns(Deduped, {{"CustomerName", "Customer"}}),

    // First purchase per customer, computed from the Sales query
    FirstPurchase = Table.Group(Sales, {"CustomerKey"}, {
        {"First Purchase Date", each List.Min([OrderDate]), type date},
        {"Lifetime Orders", each List.Count(List.Distinct([OrderID])), Int64.Type}
    }),
    Merged = Table.NestedJoin(Renamed, {"CustomerKey"}, FirstPurchase, {"CustomerKey"},
                              "FP", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "FP",
                   {"First Purchase Date", "Lifetime Orders"}),

    AddCohortQuarter = Table.AddColumn(Expanded, "Cohort Quarter", each
        if [First Purchase Date] = null then "No Purchase"
        else Text.From(Date.Year([First Purchase Date])) & " Q"
             & Text.From(Date.QuarterOfYear([First Purchase Date])), type text),
    AddCohortSort = Table.AddColumn(AddCohortQuarter, "Cohort Quarter Sort", each
        if [First Purchase Date] = null then 99999
        else Date.Year([First Purchase Date]) * 10 + Date.QuarterOfYear([First Purchase Date]),
        Int64.Type),
    AddCustomerType = Table.AddColumn(AddCohortSort, "Purchase Frequency", each
        if [Lifetime Orders] = null then "No Purchase"
        else if [Lifetime Orders] = 1 then "One-time"
        else if [Lifetime Orders] <= 3 then "Occasional (2-3)"
        else "Loyal (4+)", type text)
in
    AddCustomerType
