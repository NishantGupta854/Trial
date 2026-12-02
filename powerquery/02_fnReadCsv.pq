// Query name: fnReadCsv   (Custom function)
// Reads a UTF-8 CSV from the DataFolder parameter and promotes headers.
// Every table query calls this, so the source location lives in one place.
(fileName as text) as table =>
let
    Source   = Csv.Document(
                   File.Contents(DataFolder & fileName),
                   [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
               ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Promoted
