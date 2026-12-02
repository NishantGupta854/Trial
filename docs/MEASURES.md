# Measure Catalog

All 73 measures live in the `_Measures` table, grouped into display folders.
Generated from `scripts/build_measures.py`.

## 1. Core Sales

### Net Sales

Revenue after line discounts. The base measure most others build on.  
**Format:** `\$#,0`

```dax
SUM ( Sales[Net Sales] )
```

### Gross Sales

Quantity x unit price, before discounts.  
**Format:** `\$#,0`

```dax
SUM ( Sales[Gross Sales] )
```

### Discount Amount

Value given away through discounts.  
**Format:** `\$#,0`

```dax
[Gross Sales] - [Net Sales]
```

### Avg Discount %

Effective discount rate. DIVIDE avoids divide-by-zero errors.  
**Format:** `0.0%`

```dax
DIVIDE ( [Discount Amount], [Gross Sales] )
```

### Total Cost

Cost of goods sold.  
**Format:** `\$#,0`

```dax
SUM ( Sales[Total Cost] )
```

### Gross Margin

Net sales minus cost of goods sold.  
**Format:** `\$#,0`

```dax
[Net Sales] - [Total Cost]
```

### Gross Margin %

Gross margin as a share of net sales.  
**Format:** `0.0%`

```dax
DIVIDE ( [Gross Margin], [Net Sales] )
```

### Units Sold

Total units sold.  
**Format:** `#,0`

```dax
SUM ( Sales[Quantity] )
```

### Orders

Number of distinct orders.  
**Format:** `#,0`

```dax
DISTINCTCOUNT ( Sales[OrderID] )
```

### Avg Order Value

Average net sales per order (AOV).  
**Format:** `\$#,0.00`

```dax
DIVIDE ( [Net Sales], [Orders] )
```

### Avg Selling Price

Average net price per unit.  
**Format:** `\$#,0.00`

```dax
DIVIDE ( [Net Sales], [Units Sold] )
```

### Net Sales (Iterator)

Same result as Net Sales, computed row by row with SUMX. Shows how iterators work.  
**Format:** `\$#,0`

```dax
SUMX (
    Sales,
    Sales[Quantity] * Sales[UnitPrice] * ( 1 - Sales[DiscountPct] )
)
```

### Net Sales (Smart Format)

Dynamic format string: shows $1.2M / $350.4K / $900 depending on size.  
**Format:** `dynamic`

```dax
[Net Sales]
```

## 2. Time Intelligence

### Net Sales MTD

Month-to-date net sales.  
**Format:** `\$#,0`

```dax
TOTALMTD ( [Net Sales], 'Date'[Date] )
```

### Net Sales QTD

Quarter-to-date net sales.  
**Format:** `\$#,0`

```dax
TOTALQTD ( [Net Sales], 'Date'[Date] )
```

### Net Sales YTD

Calendar year-to-date net sales.  
**Format:** `\$#,0`

```dax
TOTALYTD ( [Net Sales], 'Date'[Date] )
```

### Net Sales Fiscal YTD

Fiscal year-to-date. The fiscal year ends 30 June.  
**Format:** `\$#,0`

```dax
TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )
```

### Net Sales PY

Net sales for the same period last year.  
**Format:** `\$#,0`

```dax
CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

### Net Sales PY YTD

Last year's YTD at the same point in the year.  
**Format:** `\$#,0`

```dax
CALCULATE ( [Net Sales YTD], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
```

### Net Sales YoY

Absolute change vs last year. Blank when there is no prior-year data.  
**Format:** `+\$#,0;-\$#,0;\$#,0`

```dax
VAR _py = [Net Sales PY]
RETURN
    IF ( NOT ISBLANK ( _py ), [Net Sales] - _py )
```

### Net Sales YoY %

Percentage growth vs last year.  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
VAR _cur = [Net Sales]
VAR _py = [Net Sales PY]
RETURN
    DIVIDE ( _cur - _py, _py )
```

### Net Sales YTD YoY %

YTD growth vs last year's YTD.  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
DIVIDE ( [Net Sales YTD] - [Net Sales PY YTD], [Net Sales PY YTD] )
```

### Net Sales PM

Net sales for the previous month.  
**Format:** `\$#,0`

```dax
CALCULATE ( [Net Sales], DATEADD ( 'Date'[Date], -1, MONTH ) )
```

### Net Sales MoM %

Month-over-month growth.  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
DIVIDE ( [Net Sales] - [Net Sales PM], [Net Sales PM] )
```

### Net Sales Rolling 3M

Trailing three months of net sales.  
**Format:** `\$#,0`

```dax
CALCULATE (
    [Net Sales],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -3, MONTH )
)
```

### Net Sales Rolling 12M

Trailing twelve months (TTM) of net sales. Smooths out seasonality.  
**Format:** `\$#,0`

```dax
CALCULATE (
    [Net Sales],
    DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -12, MONTH )
)
```

### Avg Daily Sales (30D)

30-day moving average of daily sales. Good on a daily line chart.  
**Format:** `\$#,0`

```dax
VAR _window = DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -30, DAY )
RETURN
    DIVIDE ( CALCULATE ( [Net Sales], _window ), 30 )
```

### Net Sales by Ship Date

Activates the INACTIVE Sales[ShipDate] relationship (role-playing date).  
**Format:** `\$#,0`

```dax
CALCULATE (
    [Net Sales],
    USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] )
)
```

### Gross Margin % YoY

Change in margin %, in percentage points.  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
VAR _py = CALCULATE ( [Gross Margin %], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN
    IF ( NOT ISBLANK ( _py ), [Gross Margin %] - _py )
```

### Orders YoY %

Order count growth vs last year.  
**Format:** `+0.0%;-0.0%;0.0%`

```dax
VAR _py = CALCULATE ( [Orders], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
RETURN
    DIVIDE ( [Orders] - _py, _py )
```

### Avg Days to Ship (Online)

Online fulfilment speed. KEEPFILTERS respects a Retail slicer (returns blank).  
**Format:** `0.0`

```dax
CALCULATE (
    AVERAGE ( Sales[Days to Ship] ),
    KEEPFILTERS ( Store[Channel] = "Online" )
)
```

## 3. Ranking and Top N

### Top N Value

Value picked on the Top N slicer (default 10).  
**Format:** `0`

```dax
SELECTEDVALUE ( 'Top N'[Top N], 10 )
```

### Product Rank

Rank of each product by net sales within the current selection.  
**Format:** `0`

```dax
IF (
    ISINSCOPE ( Product[Product] ),
    RANKX ( ALLSELECTED ( Product[Product] ), [Net Sales], , DESC, DENSE )
)
```

### Is Top N Product

Use as a visual-level filter (is 1) to show only the Top N products.  
**Format:** `0`

```dax
IF ( [Product Rank] <= [Top N Value], 1, 0 )
```

### Top N Products Sales

Net sales of only the Top N products (TOPN + KEEPFILTERS).  
**Format:** `\$#,0`

```dax
VAR _topProducts =
    TOPN ( [Top N Value], ALLSELECTED ( Product[Product] ), [Net Sales], DESC )
RETURN
    CALCULATE ( [Net Sales], KEEPFILTERS ( _topProducts ) )
```

### Top N Share %

How much of revenue the Top N products generate.  
**Format:** `0.0%`

```dax
DIVIDE (
    [Top N Products Sales],
    CALCULATE ( [Net Sales], ALLSELECTED ( Product[Product] ) )
)
```

### % of Grand Total

Share of the visible total (respects slicers via ALLSELECTED).  
**Format:** `0.0%`

```dax
DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED () ) )
```

### % of Category

Share of the product's own category.  
**Format:** `0.0%`

```dax
DIVIDE (
    [Net Sales],
    CALCULATE ( [Net Sales], REMOVEFILTERS ( Product ), VALUES ( Product[Category] ) )
)
```

### Pareto Cumulative %

Running share of sales from the best product down (80/20 analysis).  
**Format:** `0.0%`

```dax
VAR _current = [Net Sales]
VAR _products =
    ADDCOLUMNS ( ALLSELECTED ( Product[Product] ), "@sales", [Net Sales] )
VAR _cumulative =
    SUMX ( FILTER ( _products, [@sales] >= _current ), [@sales] )
RETURN
    IF (
        ISINSCOPE ( Product[Product] ) && NOT ISBLANK ( _current ),
        DIVIDE ( _cumulative, SUMX ( _products, [@sales] ) )
    )
```

### ABC Class

A = top 80% of sales, B = next 15%, C = last 5%.  
**Format:** `text`

```dax
VAR _cum = [Pareto Cumulative %]
RETURN
    IF (
        NOT ISBLANK ( _cum ),
        SWITCH ( TRUE (), _cum <= 0.8, "A", _cum <= 0.95, "B", "C" )
    )
```

## 4. Customers

### Active Customers

Customers who bought at least once in the selected period.  
**Format:** `#,0`

```dax
DISTINCTCOUNT ( Sales[CustomerKey] )
```

### New Customers

Customers whose first-ever purchase falls in the selected period.  
**Format:** `#,0`

```dax
VAR _start = MIN ( 'Date'[Date] )
VAR _end = MAX ( 'Date'[Date] )
RETURN
    CALCULATE (
        [Active Customers],
        KEEPFILTERS (
            Customer[First Purchase Date] >= _start
                && Customer[First Purchase Date] <= _end
        )
    )
```

### Returning Customers

Active customers who had bought before the selected period.  
**Format:** `#,0`

```dax
[Active Customers] - [New Customers]
```

### New Customer %

Share of active customers who are new.  
**Format:** `0.0%`

```dax
DIVIDE ( [New Customers], [Active Customers] )
```

### Net Sales per Customer

Average revenue per active customer.  
**Format:** `\$#,0.00`

```dax
DIVIDE ( [Net Sales], [Active Customers] )
```

### Orders per Customer

Purchase frequency.  
**Format:** `0.00`

```dax
DIVIDE ( [Orders], [Active Customers] )
```

### Cohort Size

Customers acquired in the cohort quarter on the matrix row.  
**Format:** `#,0`

```dax
CALCULATE (
    COUNTROWS ( Customer ),
    KEEPFILTERS ( Customer[Cohort Quarter] <> "No Purchase" )
)
```

### Cohort Retention %

Share of a cohort that bought again in a later period. Use in a cohort matrix.  
**Format:** `0.0%`

```dax
DIVIDE ( [Active Customers], [Cohort Size] )
```

## 5. Returns

### Returned Units

Units returned (by return date).  
**Format:** `#,0`

```dax
SUM ( Returns[ReturnQty] )
```

### Return Amount

Value of returned goods.  
**Format:** `\$#,0`

```dax
SUM ( Returns[ReturnAmount] )
```

### Returned Lines

Number of returned order lines.  
**Format:** `#,0`

```dax
COUNTROWS ( Returns )
```

### Return Rate %

Returned units / units sold. Returns are dated by return date, sales by order date.  
**Format:** `0.0%`

```dax
DIVIDE ( [Returned Units], [Units Sold] )
```

### Net Sales After Returns

Revenue net of refunds.  
**Format:** `\$#,0`

```dax
[Net Sales] - [Return Amount]
```

## 6. Targets

### Sales Target

Targets are set per Month x Region x Category. TREATAS creates virtual relationships to Store and Product without physical relationships.  
**Format:** `\$#,0`

```dax
CALCULATE (
    SUM ( Targets[Target] ),
    TREATAS ( VALUES ( Store[Region] ), Targets[Region] ),
    TREATAS ( VALUES ( Product[Category] ), Targets[Category] )
)
```

### Sales Target YTD

Year-to-date target.  
**Format:** `\$#,0`

```dax
CALCULATE ( [Sales Target], DATESYTD ( 'Date'[Date] ) )
```

### Target Variance

Actual minus target.  
**Format:** `+\$#,0;-\$#,0;\$#,0`

```dax
[Net Sales] - [Sales Target]
```

### Target Achievement %

Actual / target.  
**Format:** `0.0%`

```dax
DIVIDE ( [Net Sales], [Sales Target] )
```

### Target Status

Traffic-light label for target achievement.  
**Format:** `text`

```dax
VAR _a = [Target Achievement %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( _a ), BLANK (),
        _a >= 1, "On Target",
        _a >= 0.9, "At Risk",
        "Behind"
    )
```

### Target Status Color

Hex color for conditional formatting (Format > fx > Field value).  
**Format:** `text`

```dax
VAR _a = [Target Achievement %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( _a ), BLANK (),
        _a >= 1, "#1A7F5A",
        _a >= 0.9, "#B7791F",
        "#C4314B"
    )
```

## 7. What-If Scenario

### Extra Discount Value

Extra discount picked on the What-if slider (0% to 20%).  
**Format:** `0.0%`

```dax
SELECTEDVALUE ( 'Extra Discount'[Extra Discount], 0 )
```

### Projected Units

Units after applying the price elasticity assumption.  
**Format:** `#,0`

```dax
VAR _extra = [Extra Discount Value]
VAR _elasticity = 1.8 -- assumption: each 1% extra discount lifts volume by 1.8%
RETURN
    [Units Sold] * ( 1 + _elasticity * _extra )
```

### Projected Net Sales

Net sales if every line got the extra discount, including the volume uplift.  
**Format:** `\$#,0`

```dax
VAR _extra = [Extra Discount Value]
VAR _elasticity = 1.8
VAR _discountedSales =
    SUMX (
        Sales,
        Sales[Gross Sales] * MAX ( 0, 1 - Sales[DiscountPct] - _extra )
    )
RETURN
    _discountedSales * ( 1 + _elasticity * _extra )
```

### Projected Gross Margin

Margin under the scenario (more units also means more cost).  
**Format:** `\$#,0`

```dax
VAR _extra = [Extra Discount Value]
VAR _elasticity = 1.8
RETURN
    [Projected Net Sales] - [Total Cost] * ( 1 + _elasticity * _extra )
```

### Projected Margin Impact

Margin gained or lost vs today. Usually negative: discounts rarely pay for themselves.  
**Format:** `+\$#,0;-\$#,0;\$#,0`

```dax
[Projected Gross Margin] - [Gross Margin]
```

## 8. Dynamic Labels and Colors

### Report Title

Dynamic page title that reacts to slicers. Bind it to a card or a visual title (fx).  
**Format:** `text`

```dax
VAR _region = SELECTEDVALUE ( Store[Region], "All Regions" )
VAR _years =
    IF (
        ISFILTERED ( 'Date' ),
        CONCATENATEX ( VALUES ( 'Date'[Year] ), 'Date'[Year], ", ", 'Date'[Year], ASC ),
        "All Years"
    )
RETURN
    "Aurora Outfitters  |  " & _region & "  |  " & _years
```

### Selected Period

Human-readable date range of the current selection.  
**Format:** `text`

```dax
FORMAT ( MIN ( 'Date'[Date] ), "d mmm yyyy" ) & " to "
    & FORMAT ( MAX ( 'Date'[Date] ), "d mmm yyyy" )
```

### Data As Of

Latest order date in the model, ignoring all filters.  
**Format:** `text`

```dax
"Data through "
    & FORMAT ( CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () ), "d mmm yyyy" )
```

### YoY Indicator

Arrow + growth text for KPI card subtitles.  
**Format:** `text`

```dax
VAR _yoy = [Net Sales YoY %]
RETURN
    IF (
        NOT ISBLANK ( _yoy ),
        IF ( _yoy >= 0, UNICHAR ( 9650 ) & " ", UNICHAR ( 9660 ) & " " )
            & FORMAT ( _yoy, "+0.0%;-0.0%" ) & " vs PY"
    )
```

### YoY Color

Green / red hex color for growth (conditional formatting).  
**Format:** `text`

```dax
VAR _yoy = [Net Sales YoY %]
RETURN
    IF ( NOT ISBLANK ( _yoy ), IF ( _yoy >= 0, "#1A7F5A", "#C4314B" ) )
```

### Margin Color

Hex color for margin health.  
**Format:** `text`

```dax
VAR _m = [Gross Margin %]
RETURN
    SWITCH ( TRUE (), ISBLANK ( _m ), BLANK (), _m >= 0.42, "#1A7F5A", _m >= 0.38, "#B7791F", "#C4314B" )
```

## 9. Window Functions

### Product Rank (RANK)

Same as Product Rank, using the newer RANK window function.  
**Format:** `0`

```dax
IF (
    ISINSCOPE ( Product[Product] ),
    RANK ( DENSE, ALLSELECTED ( Product[Product] ), ORDERBY ( [Net Sales], DESC ) )
)
```

### Net Sales Prev Month (OFFSET)

Previous visible month using OFFSET. Use with 'Date'[Month Year] on the axis.  
**Format:** `\$#,0`

```dax
CALCULATE (
    [Net Sales],
    OFFSET (
        -1,
        ALLSELECTED ( 'Date'[YearMonthKey], 'Date'[Month Year] ),
        ORDERBY ( 'Date'[YearMonthKey], ASC )
    )
)
```

### Running Total (WINDOW)

Cumulative sales across the visible months using WINDOW.  
**Format:** `\$#,0`

```dax
CALCULATE (
    [Net Sales],
    WINDOW (
        1, ABS, 0, REL,
        ALLSELECTED ( 'Date'[YearMonthKey], 'Date'[Month Year] ),
        ORDERBY ( 'Date'[YearMonthKey], ASC )
    )
)
```
