// Query name: Sales   (Fact table, one row per order line)
// Showcases: typed columns with an explicit culture, null replacement,
// calculated columns in M, duration math, column reordering.
let
    Source = fnReadCsv("fact_sales.csv"),

    // "en-US" culture makes dates/decimals parse the same on every PC locale
    Typed = Table.TransformColumnTypes(Source, {
        {"OrderID", type text}, {"OrderLine", Int64.Type},
        {"OrderDate", type date}, {"ShipDate", type date},
        {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type},
        {"StoreKey", Int64.Type}, {"SalesRepKey", Int64.Type},
        {"Quantity", Int64.Type}, {"UnitPrice", Currency.Type},
        {"UnitCost", Currency.Type}, {"DiscountPct", type number}
    }, "en-US"),

    // ~1% of discounts are blank in the source: treat as "no discount"
    DiscountFilled = Table.ReplaceValue(Typed, null, 0, Replacer.ReplaceValue, {"DiscountPct"}),

    AddGross    = Table.AddColumn(DiscountFilled, "Gross Sales",
                      each [Quantity] * [UnitPrice], Currency.Type),
    AddNet      = Table.AddColumn(AddGross, "Net Sales",
                      each Number.Round([Gross Sales] * (1 - [DiscountPct]), 2), Currency.Type),
    AddCost     = Table.AddColumn(AddNet, "Total Cost",
                      each [Quantity] * [UnitCost], Currency.Type),
    AddShipDays = Table.AddColumn(AddCost, "Days to Ship",
                      each Duration.Days([ShipDate] - [OrderDate]), Int64.Type),

    Reordered = Table.ReorderColumns(AddShipDays, {
        "OrderID", "OrderLine", "OrderDate", "ShipDate", "CustomerKey", "ProductKey",
        "StoreKey", "SalesRepKey", "Quantity", "UnitPrice", "UnitCost", "DiscountPct",
        "Gross Sales", "Net Sales", "Total Cost", "Days to Ship"
    })
in
    Reordered
