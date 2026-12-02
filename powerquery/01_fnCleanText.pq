// Query name: fnCleanText   (Custom function)
// Showcases: custom M functions, null-safe logic, reuse across queries.
// Trims, removes non-printing characters, collapses double spaces and applies Proper Case.
(input as nullable text) as nullable text =>
let
    Cleaned   = if input = null then null else Text.Clean(Text.Trim(input)),
    Collapsed = if Cleaned = null then null
                else Text.Combine(List.Select(Text.Split(Cleaned, " "), each _ <> ""), " "),
    Result    = if Collapsed = null or Collapsed = "" then null else Text.Proper(Collapsed)
in
    Result
