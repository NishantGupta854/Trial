"""
Single source of truth for every DAX measure in the Aurora Outfitters report.

Running this script regenerates three files from the MEASURES list below:

    dax/01_measures.tmdl       TMDL script for Power BI Desktop's TMDL view.
                               Creates the _Measures table, the What-if parameter
                               tables and every measure with format + display folder.
    dax/measures_fallback.dax  The same measures as a DAX query (DEFINE MEASURE ...)
                               for DAX query view > "Update model with changes".
    docs/MEASURES.md           Human-readable catalog of all measures.

Usage:
    python scripts/build_measures.py
"""

from __future__ import annotations

from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parent.parent
MEASURE_TABLE = "_Measures"

CUR = r"\$#,0"
CUR2 = r"\$#,0.00"
CUR_DELTA = r"+\$#,0;-\$#,0;\$#,0"
PCT = "0.0%"
PCT_DELTA = "+0.0%;-0.0%;0.0%"
INT = "#,0"


def m(name, folder, expr, fmt=None, desc="", fsd=None, param=False):
    """Define a measure. fsd = dynamic format string expression. param = lives on a
    What-if parameter table when built via the UI (excluded from the DAX fallback)."""
    return dict(name=name, folder=folder, expr=dedent(expr).strip(), fmt=fmt,
                desc=desc, fsd=fsd, param=param)


F1 = "1. Core Sales"
F2 = "2. Time Intelligence"
F3 = "3. Ranking and Top N"
F4 = "4. Customers"
F5 = "5. Returns"
F6 = "6. Targets"
F7 = "7. What-If Scenario"
F8 = "8. Dynamic Labels and Colors"
F9 = "9. Window Functions"

MEASURES = [
    # ------------------------------------------------------------------ core
    m("Net Sales", F1, "SUM ( Sales[Net Sales] )", CUR,
      "Revenue after line discounts. The base measure most others build on."),
    m("Gross Sales", F1, "SUM ( Sales[Gross Sales] )", CUR, "Quantity x unit price, before discounts."),
    m("Discount Amount", F1, "[Gross Sales] - [Net Sales]", CUR, "Value given away through discounts."),
    m("Avg Discount %", F1, "DIVIDE ( [Discount Amount], [Gross Sales] )", PCT,
      "Effective discount rate. DIVIDE avoids divide-by-zero errors."),
    m("Total Cost", F1, "SUM ( Sales[Total Cost] )", CUR, "Cost of goods sold."),
    m("Gross Margin", F1, "[Net Sales] - [Total Cost]", CUR, "Net sales minus cost of goods sold."),
    m("Gross Margin %", F1, "DIVIDE ( [Gross Margin], [Net Sales] )", PCT, "Gross margin as a share of net sales."),
    m("Units Sold", F1, "SUM ( Sales[Quantity] )", INT, "Total units sold."),
    m("Orders", F1, "DISTINCTCOUNT ( Sales[OrderID] )", INT, "Number of distinct orders."),
    m("Avg Order Value", F1, "DIVIDE ( [Net Sales], [Orders] )", CUR2, "Average net sales per order (AOV)."),
    m("Avg Selling Price", F1, "DIVIDE ( [Net Sales], [Units Sold] )", CUR2, "Average net price per unit."),
    m("Net Sales (Iterator)", F1, """
        SUMX (
            Sales,
            Sales[Quantity] * Sales[UnitPrice] * ( 1 - Sales[DiscountPct] )
        )""", CUR,
      "Same result as Net Sales, computed row by row with SUMX. Shows how iterators work."),
    m("Net Sales (Smart Format)", F1, "[Net Sales]", None,
      "Dynamic format string: shows $1.2M / $350.4K / $900 depending on size.",
      fsd=r'SWITCH ( TRUE (), ABS ( SELECTEDMEASURE () ) >= 1000000, "\$#,0.0,,\M", '
          r'ABS ( SELECTEDMEASURE () ) >= 1000, "\$#,0.0,\K", "\$#,0" )'),

    # ------------------------------------------------------ time intelligence
    m("Net Sales MTD", F2, "TOTALMTD ( [Net Sales], 'Date'[Date] )", CUR, "Month-to-date net sales."),
    m("Net Sales QTD", F2, "TOTALQTD ( [Net Sales], 'Date'[Date] )", CUR, "Quarter-to-date net sales."),
    m("Net Sales YTD", F2, "TOTALYTD ( [Net Sales], 'Date'[Date] )", CUR, "Calendar year-to-date net sales."),
    m("Net Sales Fiscal YTD", F2, 'TOTALYTD ( [Net Sales], \'Date\'[Date], "6-30" )', CUR,
      "Fiscal year-to-date. The fiscal year ends 30 June."),
    m("Net Sales PY", F2, "CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )", CUR,
      "Net sales for the same period last year."),
    m("Net Sales PY YTD", F2, "CALCULATE ( [Net Sales YTD], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )", CUR,
      "Last year's YTD at the same point in the year."),
    m("Net Sales YoY", F2, """
        VAR _py = [Net Sales PY]
        RETURN
            IF ( NOT ISBLANK ( _py ), [Net Sales] - _py )""", CUR_DELTA,
      "Absolute change vs last year. Blank when there is no prior-year data."),
    m("Net Sales YoY %", F2, """
        VAR _cur = [Net Sales]
        VAR _py = [Net Sales PY]
        RETURN
            DIVIDE ( _cur - _py, _py )""", PCT_DELTA, "Percentage growth vs last year."),
    m("Net Sales YTD YoY %", F2, "DIVIDE ( [Net Sales YTD] - [Net Sales PY YTD], [Net Sales PY YTD] )",
      PCT_DELTA, "YTD growth vs last year's YTD."),
    m("Net Sales PM", F2, "CALCULATE ( [Net Sales], DATEADD ( 'Date'[Date], -1, MONTH ) )", CUR,
      "Net sales for the previous month."),
    m("Net Sales MoM %", F2, "DIVIDE ( [Net Sales] - [Net Sales PM], [Net Sales PM] )", PCT_DELTA,
      "Month-over-month growth."),
    m("Net Sales Rolling 3M", F2, """
        CALCULATE (
            [Net Sales],
            DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
        )""", CUR, "Trailing three months of net sales."),
    m("Net Sales Rolling 12M", F2, """
        CALCULATE (
            [Net Sales],
            DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -12, MONTH )
        )""", CUR, "Trailing twelve months (TTM) of net sales. Smooths out seasonality."),
    m("Avg Daily Sales (30D)", F2, """
        VAR _window = DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -30, DAY )
        RETURN
            DIVIDE ( CALCULATE ( [Net Sales], _window ), 30 )""", CUR,
      "30-day moving average of daily sales. Good on a daily line chart."),
    m("Net Sales by Ship Date", F2, """
        CALCULATE (
            [Net Sales],
            USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] )
        )""", CUR, "Activates the INACTIVE Sales[ShipDate] relationship (role-playing date)."),
    m("Gross Margin % YoY", F2, """
        VAR _py = CALCULATE ( [Gross Margin %], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
        RETURN
            IF ( NOT ISBLANK ( _py ), [Gross Margin %] - _py )""", PCT_DELTA,
      "Change in margin %, in percentage points."),
    m("Orders YoY %", F2, """
        VAR _py = CALCULATE ( [Orders], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
        RETURN
            DIVIDE ( [Orders] - _py, _py )""", PCT_DELTA, "Order count growth vs last year."),
    m("Avg Days to Ship (Online)", F2, """
        CALCULATE (
            AVERAGE ( Sales[Days to Ship] ),
            KEEPFILTERS ( Store[Channel] = "Online" )
        )""", "0.0", "Online fulfilment speed. KEEPFILTERS respects a Retail slicer (returns blank)."),

    # ----------------------------------------------------------- ranking / top N
    m("Top N Value", F3, "SELECTEDVALUE ( 'Top N'[Top N], 10 )", "0",
      "Value picked on the Top N slicer (default 10).", param=True),
    m("Product Rank", F3, """
        IF (
            ISINSCOPE ( Product[Product] ),
            RANKX ( ALLSELECTED ( Product[Product] ), [Net Sales], , DESC, DENSE )
        )""", "0", "Rank of each product by net sales within the current selection."),
    m("Is Top N Product", F3, "IF ( [Product Rank] <= [Top N Value], 1, 0 )", "0",
      "Use as a visual-level filter (is 1) to show only the Top N products."),
    m("Top N Products Sales", F3, """
        VAR _topProducts =
            TOPN ( [Top N Value], ALLSELECTED ( Product[Product] ), [Net Sales], DESC )
        RETURN
            CALCULATE ( [Net Sales], KEEPFILTERS ( _topProducts ) )""", CUR,
      "Net sales of only the Top N products (TOPN + KEEPFILTERS)."),
    m("Top N Share %", F3, """
        DIVIDE (
            [Top N Products Sales],
            CALCULATE ( [Net Sales], ALLSELECTED ( Product[Product] ) )
        )""", PCT, "How much of revenue the Top N products generate."),
    m("% of Grand Total", F3, "DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED () ) )", PCT,
      "Share of the visible total (respects slicers via ALLSELECTED)."),
    m("% of Category", F3, """
        DIVIDE (
            [Net Sales],
            CALCULATE ( [Net Sales], REMOVEFILTERS ( Product ), VALUES ( Product[Category] ) )
        )""", PCT, "Share of the product's own category."),
    m("Pareto Cumulative %", F3, """
        VAR _current = [Net Sales]
        VAR _products =
            ADDCOLUMNS ( ALLSELECTED ( Product[Product] ), "@sales", [Net Sales] )
        VAR _cumulative =
            SUMX ( FILTER ( _products, [@sales] >= _current ), [@sales] )
        RETURN
            IF (
                ISINSCOPE ( Product[Product] ) && NOT ISBLANK ( _current ),
                DIVIDE ( _cumulative, SUMX ( _products, [@sales] ) )
            )""", PCT, "Running share of sales from the best product down (80/20 analysis)."),
    m("ABC Class", F3, """
        VAR _cum = [Pareto Cumulative %]
        RETURN
            IF (
                NOT ISBLANK ( _cum ),
                SWITCH ( TRUE (), _cum <= 0.8, "A", _cum <= 0.95, "B", "C" )
            )""", None, "A = top 80% of sales, B = next 15%, C = last 5%."),
    m("Product Rank (RANK)", F9, """
        IF (
            ISINSCOPE ( Product[Product] ),
            RANK ( DENSE, ALLSELECTED ( Product[Product] ), ORDERBY ( [Net Sales], DESC ) )
        )""", "0", "Same as Product Rank, using the newer RANK window function."),

    # ------------------------------------------------------------ customers
    m("Active Customers", F4, "DISTINCTCOUNT ( Sales[CustomerKey] )", INT,
      "Customers who bought at least once in the selected period."),
    m("New Customers", F4, """
        VAR _start = MIN ( 'Date'[Date] )
        VAR _end = MAX ( 'Date'[Date] )
        RETURN
            CALCULATE (
                [Active Customers],
                KEEPFILTERS (
                    Customer[First Purchase Date] >= _start
                        && Customer[First Purchase Date] <= _end
                )
            )""", INT, "Customers whose first-ever purchase falls in the selected period."),
    m("Returning Customers", F4, "[Active Customers] - [New Customers]", INT,
      "Active customers who had bought before the selected period."),
    m("New Customer %", F4, "DIVIDE ( [New Customers], [Active Customers] )", PCT,
      "Share of active customers who are new."),
    m("Net Sales per Customer", F4, "DIVIDE ( [Net Sales], [Active Customers] )", CUR2,
      "Average revenue per active customer."),
    m("Orders per Customer", F4, "DIVIDE ( [Orders], [Active Customers] )", "0.00",
      "Purchase frequency."),
    m("Cohort Size", F4, """
        CALCULATE (
            COUNTROWS ( Customer ),
            KEEPFILTERS ( Customer[Cohort Quarter] <> "No Purchase" )
        )""", INT, "Customers acquired in the cohort quarter on the matrix row."),
    m("Cohort Retention %", F4, "DIVIDE ( [Active Customers], [Cohort Size] )", PCT,
      "Share of a cohort that bought again in a later period. Use in a cohort matrix."),

    # -------------------------------------------------------------- returns
    m("Returned Units", F5, "SUM ( Returns[ReturnQty] )", INT, "Units returned (by return date)."),
    m("Return Amount", F5, "SUM ( Returns[ReturnAmount] )", CUR, "Value of returned goods."),
    m("Returned Lines", F5, "COUNTROWS ( Returns )", INT, "Number of returned order lines."),
    m("Return Rate %", F5, "DIVIDE ( [Returned Units], [Units Sold] )", PCT,
      "Returned units / units sold. Returns are dated by return date, sales by order date."),
    m("Net Sales After Returns", F5, "[Net Sales] - [Return Amount]", CUR, "Revenue net of refunds."),

    # -------------------------------------------------------------- targets
    m("Sales Target", F6, """
        CALCULATE (
            SUM ( Targets[Target] ),
            TREATAS ( VALUES ( Store[Region] ), Targets[Region] ),
            TREATAS ( VALUES ( Product[Category] ), Targets[Category] )
        )""", CUR,
      "Targets are set per Month x Region x Category. TREATAS creates virtual relationships "
      "to Store and Product without physical relationships."),
    m("Sales Target YTD", F6, "CALCULATE ( [Sales Target], DATESYTD ( 'Date'[Date] ) )", CUR,
      "Year-to-date target."),
    m("Target Variance", F6, "[Net Sales] - [Sales Target]", CUR_DELTA, "Actual minus target."),
    m("Target Achievement %", F6, "DIVIDE ( [Net Sales], [Sales Target] )", PCT, "Actual / target."),
    m("Target Status", F6, """
        VAR _a = [Target Achievement %]
        RETURN
            SWITCH (
                TRUE (),
                ISBLANK ( _a ), BLANK (),
                _a >= 1, "On Target",
                _a >= 0.9, "At Risk",
                "Behind"
            )""", None, "Traffic-light label for target achievement."),
    m("Target Status Color", F6, """
        VAR _a = [Target Achievement %]
        RETURN
            SWITCH (
                TRUE (),
                ISBLANK ( _a ), BLANK (),
                _a >= 1, "#1A7F5A",
                _a >= 0.9, "#B7791F",
                "#C4314B"
            )""", None, "Hex color for conditional formatting (Format > fx > Field value)."),

    # -------------------------------------------------------------- what-if
    m("Extra Discount Value", F7, "SELECTEDVALUE ( 'Extra Discount'[Extra Discount], 0 )", PCT,
      "Extra discount picked on the What-if slider (0% to 20%).", param=True),
    m("Projected Units", F7, """
        VAR _extra = [Extra Discount Value]
        VAR _elasticity = 1.8 -- assumption: each 1% extra discount lifts volume by 1.8%
        RETURN
            [Units Sold] * ( 1 + _elasticity * _extra )""", INT,
      "Units after applying the price elasticity assumption."),
    m("Projected Net Sales", F7, """
        VAR _extra = [Extra Discount Value]
        VAR _elasticity = 1.8
        VAR _discountedSales =
            SUMX (
                Sales,
                Sales[Gross Sales] * MAX ( 0, 1 - Sales[DiscountPct] - _extra )
            )
        RETURN
            _discountedSales * ( 1 + _elasticity * _extra )""", CUR,
      "Net sales if every line got the extra discount, including the volume uplift."),
    m("Projected Gross Margin", F7, """
        VAR _extra = [Extra Discount Value]
        VAR _elasticity = 1.8
        RETURN
            [Projected Net Sales] - [Total Cost] * ( 1 + _elasticity * _extra )""", CUR,
      "Margin under the scenario (more units also means more cost)."),
    m("Projected Margin Impact", F7, "[Projected Gross Margin] - [Gross Margin]", CUR_DELTA,
      "Margin gained or lost vs today. Usually negative: discounts rarely pay for themselves."),

    # ------------------------------------------------------- dynamic labels
    m("Report Title", F8, """
        VAR _region = SELECTEDVALUE ( Store[Region], "All Regions" )
        VAR _years =
            IF (
                ISFILTERED ( 'Date' ),
                CONCATENATEX ( VALUES ( 'Date'[Year] ), 'Date'[Year], ", ", 'Date'[Year], ASC ),
                "All Years"
            )
        RETURN
            "Aurora Outfitters  |  " & _region & "  |  " & _years""", None,
      "Dynamic page title that reacts to slicers. Bind it to a card or a visual title (fx)."),
    m("Selected Period", F8, """
        FORMAT ( MIN ( 'Date'[Date] ), "d mmm yyyy" ) & " to "
            & FORMAT ( MAX ( 'Date'[Date] ), "d mmm yyyy" )""", None,
      "Human-readable date range of the current selection."),
    m("Data As Of", F8, """
        "Data through "
            & FORMAT ( CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () ), "d mmm yyyy" )""",
      None, "Latest order date in the model, ignoring all filters."),
    m("YoY Indicator", F8, """
        VAR _yoy = [Net Sales YoY %]
        RETURN
            IF (
                NOT ISBLANK ( _yoy ),
                IF ( _yoy >= 0, UNICHAR ( 9650 ) & " ", UNICHAR ( 9660 ) & " " )
                    & FORMAT ( _yoy, "+0.0%;-0.0%" ) & " vs PY"
            )""", None, "Arrow + growth text for KPI card subtitles."),
    m("YoY Color", F8, """
        VAR _yoy = [Net Sales YoY %]
        RETURN
            IF ( NOT ISBLANK ( _yoy ), IF ( _yoy >= 0, "#1A7F5A", "#C4314B" ) )""", None,
      "Green / red hex color for growth (conditional formatting)."),
    m("Margin Color", F8, """
        VAR _m = [Gross Margin %]
        RETURN
            SWITCH ( TRUE (), ISBLANK ( _m ), BLANK (), _m >= 0.42, "#1A7F5A", _m >= 0.38, "#B7791F", "#C4314B" )""",
      None, "Hex color for margin health."),

    # ------------------------------------------------------- window functions
    m("Net Sales Prev Month (OFFSET)", F9, """
        CALCULATE (
            [Net Sales],
            OFFSET (
                -1,
                ALLSELECTED ( 'Date'[YearMonthKey], 'Date'[Month Year] ),
                ORDERBY ( 'Date'[YearMonthKey], ASC )
            )
        )""", CUR,
      "Previous visible month using OFFSET. Use with 'Date'[Month Year] on the axis."),
    m("Running Total (WINDOW)", F9, """
        CALCULATE (
            [Net Sales],
            WINDOW (
                1, ABS, 0, REL,
                ALLSELECTED ( 'Date'[YearMonthKey], 'Date'[Month Year] ),
                ORDERBY ( 'Date'[YearMonthKey], ASC )
            )
        )""", CUR, "Cumulative sales across the visible months using WINDOW."),
]


# --------------------------------------------------------------------------
# Writers
# --------------------------------------------------------------------------
def tmdl_name(name: str) -> str:
    simple = name.replace(" ", "").replace("_", "").isalnum() and " " not in name
    return name if simple else "'" + name.replace("'", "''") + "'"


def tmdl_measure(meas: dict, depth: int = 2) -> str:
    t = "\t"
    lines = [f"{t * depth}/// {meas['desc']}"] if meas["desc"] else []
    expr_lines = meas["expr"].splitlines()
    if len(expr_lines) == 1:
        lines.append(f"{t * depth}measure {tmdl_name(meas['name'])} = {expr_lines[0]}")
    else:
        lines.append(f"{t * depth}measure {tmdl_name(meas['name'])} =")
        lines += [f"{t * (depth + 2)}{ln}" if ln.strip() else "" for ln in expr_lines]
    if meas["fmt"]:
        lines.append(f"{t * (depth + 1)}formatString: {meas['fmt']}")
    lines.append(f"{t * (depth + 1)}displayFolder: {meas['folder']}")
    if meas["fsd"]:
        lines.append(f"{t * (depth + 1)}formatStringDefinition = {meas['fsd']}")
    return "\n".join(lines)


def build_tmdl() -> str:
    header = dedent("""\
        // =====================================================================
        // Aurora Outfitters | measures + What-if parameter tables
        // GENERATED by scripts/build_measures.py. Edit that file, not this one.
        //
        // How to use (Power BI Desktop, after loading the Power Query tables):
        //   1. Open TMDL view (left rail, the </> icon).
        //   2. Paste this whole file into the editor and click Apply.
        //   3. Done: a _Measures table with every measure, plus the
        //      'Top N' and 'Extra Discount' slicer tables, appear in the model.
        // =====================================================================
        createOrReplace

        """)
    body = [f"\ttable {MEASURE_TABLE}\n"]
    body += [tmdl_measure(x) + "\n" for x in MEASURES]
    body.append(TABLES_TAIL)
    return header + "\n".join(body)


TABLES_TAIL = ("""\
        \t\tcolumn Value
        \t\t\tdataType: int64
        \t\t\tisHidden
        \t\t\tsummarizeBy: none
        \t\t\tisNameInferred
        \t\t\tsourceColumn: [Value]

        \t\tpartition _Measures = calculated
        \t\t\tmode: import
        \t\t\tsource = ROW ( "Value", 0 )

        \t/// What-if parameter for the Top N slicer (1 to 25)
        \ttable 'Top N'

        \t\tcolumn 'Top N'
        \t\t\tdataType: int64
        \t\t\tformatString: 0
        \t\t\tsummarizeBy: none
        \t\t\tisNameInferred
        \t\t\tsourceColumn: [Top N]

        \t\tpartition 'Top N' = calculated
        \t\t\tmode: import
        \t\t\tsource = SELECTCOLUMNS ( GENERATESERIES ( 1, 25, 1 ), "Top N", [Value] )

        \t/// What-if parameter for the discount scenario slider (0% to 20%)
        \ttable 'Extra Discount'

        \t\tcolumn 'Extra Discount'
        \t\t\tdataType: double
        \t\t\tformatString: 0%
        \t\t\tsummarizeBy: none
        \t\t\tisNameInferred
        \t\t\tsourceColumn: [Extra Discount]

        \t\tpartition 'Extra Discount' = calculated
        \t\t\tmode: import
        \t\t\tsource = SELECTCOLUMNS ( GENERATESERIES ( 0, 0.2, 0.01 ), "Extra Discount", [Value] )
        """)
# Strip only the 8-space source indentation, keep the tabs that TMDL needs
TABLES_TAIL = "\n".join(line[8:] if line.startswith(" " * 8) else line for line in TABLES_TAIL.splitlines()) + "\n"


def build_dax_fallback() -> str:
    out = [dedent(f"""\
        // =====================================================================
        // FALLBACK: use this only if the TMDL script did not work for you.
        // GENERATED by scripts/build_measures.py. Edit that file, not this one.
        //
        //   1. Home > Enter data > name the table "{MEASURE_TABLE}" > Load.
        //   2. Modeling > New parameter > Numeric range:
        //        "Top N"          0..25 step 1, default 10
        //        "Extra Discount" 0..0.2 step 0.01, default 0
        //      (these create the 'Top N Value' and 'Extra Discount Value' measures)
        //   3. Open DAX query view, paste this file, click "Update model with changes".
        //   4. Set format strings / display folders using docs/MEASURES.md.
        // =====================================================================
        DEFINE
        """)]
    for x in MEASURES:
        if x["param"]:
            continue
        expr = x["expr"].replace("\n", "\n\t\t")
        out.append(f"\tMEASURE '{MEASURE_TABLE}'[{x['name']}] =\n\t\t{expr}\n")
    out.append(dedent("""\
        EVALUATE
            SUMMARIZECOLUMNS (
                'Date'[Year],
                "Net Sales", [Net Sales],
                "YoY %", [Net Sales YoY %],
                "Gross Margin %", [Gross Margin %]
            )
        """))
    return "\n".join(out)


def build_catalog() -> str:
    lines = [
        "# Measure Catalog",
        "",
        f"All {len(MEASURES)} measures live in the `{MEASURE_TABLE}` table, grouped into display folders.",
        "Generated from `scripts/build_measures.py`.",
        "",
    ]
    folders = []
    for x in MEASURES:
        if x["folder"] not in folders:
            folders.append(x["folder"])
    for folder in sorted(folders):
        lines += [f"## {folder}", ""]
        for x in [y for y in MEASURES if y["folder"] == folder]:
            fmt = "dynamic" if x["fsd"] else (x["fmt"] or "text")
            lines += [
                f"### {x['name']}",
                "",
                f"{x['desc']}  ",
                f"**Format:** `{fmt}`",
                "",
                "```dax",
                x["expr"],
                "```",
                "",
            ]
    return "\n".join(lines)


def main() -> None:
    (ROOT / "dax").mkdir(exist_ok=True)
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "dax" / "01_measures.tmdl").write_text(build_tmdl(), encoding="utf-8")
    (ROOT / "dax" / "measures_fallback.dax").write_text(build_dax_fallback(), encoding="utf-8")
    (ROOT / "docs" / "MEASURES.md").write_text(build_catalog(), encoding="utf-8")
    print(f"Wrote {len(MEASURES)} measures to dax/01_measures.tmdl, dax/measures_fallback.dax, docs/MEASURES.md")


if __name__ == "__main__":
    main()
