// OPTIONAL: incremental refresh demo (needs Power BI Pro/PPU/Premium to take effect in the Service)
//
// 1) Create two parameters (Home > Manage Parameters), both of type Date/Time:
//        RangeStart = #datetime(2023, 1, 1, 0, 0, 0)
//        RangeEnd   = #datetime(2026, 1, 1, 0, 0, 0)
// 2) In the Sales query, add this step right after "Typed" and point the next step at it:
//
//    IncrementalFilter = Table.SelectRows(Typed, each
//        DateTime.From([OrderDate]) >= RangeStart and DateTime.From([OrderDate]) < RangeEnd),
//
// 3) In the model: right-click Sales > Incremental refresh > archive 3 years, refresh last 10 days.
//
// Note: CSV sources do not "fold", so this is a design demo. Against SQL Server the filter
// folds into a WHERE clause and only new partitions are refreshed.
