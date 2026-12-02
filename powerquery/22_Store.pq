// Query name: Store   (Dimension)
// Showcases: replacing nulls for online stores so slicers/maps stay readable.
let
    Source = fnReadCsv("dim_store.csv"),
    BlankToNull = Table.TransformColumns(Source,
        {{"City", each if _ = "" then null else _}, {"Country", each if _ = "" then null else _},
         {"Latitude", each if _ = "" then null else _}, {"Longitude", each if _ = "" then null else _},
         {"SquareFeet", each if _ = "" then null else _}}),
    Typed = Table.TransformColumnTypes(BlankToNull, {
        {"StoreKey", Int64.Type}, {"StoreName", type text}, {"Channel", type text},
        {"City", type text}, {"Country", type text}, {"Region", type text},
        {"Latitude", type number}, {"Longitude", type number},
        {"OpenDate", type date}, {"SquareFeet", Int64.Type}
    }, "en-US"),
    LabelOnline = Table.ReplaceValue(Typed, null, "Online", Replacer.ReplaceValue, {"City", "Country"}),
    Renamed = Table.RenameColumns(LabelOnline, {{"StoreName", "Store"}})
in
    Renamed
