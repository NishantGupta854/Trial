// Query name: SalesRep   (Dimension, also drives dynamic row-level security)
let
    Source = fnReadCsv("dim_salesrep.csv"),
    Typed = Table.TransformColumnTypes(Source, {
        {"SalesRepKey", Int64.Type}, {"SalesRepName", type text}, {"Email", type text},
        {"Region", type text}, {"Title", type text}, {"ManagerName", type text}
    }, "en-US"),
    // Regional managers have no manager: blank text -> null
    ManagerNull = Table.ReplaceValue(Typed, "", null, Replacer.ReplaceValue, {"ManagerName"}),
    Renamed = Table.RenameColumns(ManagerNull, {{"SalesRepName", "Sales Rep"}, {"Region", "Rep Region"}})
in
    Renamed
