// Query name: Returns   (Fact table, one row per returned order line)
// Showcases: replacing blanks with a default label, conditional (bucket) column.
let
    Source = fnReadCsv("fact_returns.csv"),
    Typed = Table.TransformColumnTypes(Source, {
        {"ReturnID", type text}, {"OrderID", type text}, {"OrderLine", Int64.Type},
        {"ReturnDate", type date}, {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type},
        {"StoreKey", Int64.Type}, {"SalesRepKey", Int64.Type}, {"ReturnReason", type text},
        {"ReturnQty", Int64.Type}, {"ReturnAmount", Currency.Type}
    }, "en-US"),
    BlankToNull  = Table.ReplaceValue(Typed, "", null, Replacer.ReplaceValue, {"ReturnReason"}),
    ReasonFilled = Table.ReplaceValue(BlankToNull, null, "Not Specified", Replacer.ReplaceValue, {"ReturnReason"}),
    AddReasonGroup = Table.AddColumn(ReasonFilled, "Reason Group", each
        if List.Contains({"Defective", "Arrived Late"}, [ReturnReason]) then "Operational"
        else if List.Contains({"Wrong Size", "Not as Described"}, [ReturnReason]) then "Product Fit / Info"
        else "Customer Preference", type text)
in
    AddReasonGroup
