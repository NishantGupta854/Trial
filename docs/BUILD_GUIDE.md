# Build Guide

Step-by-step instructions to assemble the Aurora Outfitters report in Power BI Desktop.
Plan for **3 to 5 hours** the first time. Each step names the Power BI feature it demonstrates, so you can talk about it in interviews.

> **Tip:** Save as you go (`File > Save as > AuroraOutfitters.pbix`). If you want the project to be Git-friendly, use `File > Save as > Power BI project (.pbip)` instead.

---

## 0. Before you start

- **Power BI Desktop** (free, Windows only): install from the Microsoft Store.
- **This repo** cloned or downloaded, e.g. to `C:\Projects\Trial`.
- **Turn off auto date/time:** `File > Options and settings > Options > Current file > Data load` and untick **Auto date/time**. We build our own date table (best practice).
- **Turn on preview features you want** under `Options > Preview features` (visual calculations and TMDL view are GA in recent builds; enable them here if your build still lists them).

---

## 1. Power Query: load and clean the data

**Features shown:** parameters, custom functions, type handling with culture, null handling, text cleaning, de-duplication, conditional columns, Unpivot, Group By, Merge, query groups.

### 1.1 Create the queries

For each file in [`powerquery/`](../powerquery), in order:

1. `Home > Transform data` to open Power Query Editor.
2. `Home > New source > Blank query`.
3. `Home > Advanced editor`, paste the file contents, click **Done**.
4. Rename the query to the name in the file's first comment line (e.g. `Sales`).

| File | Query name | What it demonstrates |
|---|---|---|
| `00_DataFolder.pq` | `DataFolder` | Parameter. **Edit the path to your data folder.** |
| `01_fnCleanText.pq` | `fnCleanText` | Custom function (trim, clean, proper case) |
| `02_fnReadCsv.pq` | `fnReadCsv` | Custom function that centralises the data source |
| `10_Sales.pq` | `Sales` | Types with culture, null replacement, calculated columns |
| `11_Returns.pq` | `Returns` | Blank handling, conditional column |
| `12_Targets.pq` | `Targets` | **Unpivot** wide months into rows |
| `20_Product.pq` | `Product` | Text cleanup, price-band bucketing, sort key |
| `21_Customer.pq` | `Customer` | Custom function on columns, **remove duplicates**, **Group By + Merge** |
| `22_Store.pq` | `Store` | Labelling nulls for online stores |
| `23_SalesRep.pq` | `SalesRep` | Dimension used for dynamic RLS |
| `30_Date.pq` | `Date` | Date table generated from the data range, fiscal columns |

> If you see a privacy-level prompt, choose **Ignore privacy levels** for this local file project (or set all sources to *Organizational*).

### 1.2 Organise the queries

Right-click in the Queries pane > **New group**:

- `Parameters & Functions`: DataFolder, fnCleanText, fnReadCsv
- `Facts`: Sales, Returns, Targets
- `Dimensions`: Product, Customer, Store, SalesRep, Date

Functions and parameters do not load to the model automatically. Click **Close & Apply**.

### 1.3 Optional: incremental refresh

See [`powerquery/90_Optional_IncrementalRefresh.pq`](../powerquery/90_Optional_IncrementalRefresh.pq). Worth one line on your resume even if you only configure it.

---

## 2. Data model

**Features shown:** star schema, active and inactive relationships, role-playing dates, date table, sort-by-column, hierarchies, data categories, hiding technical fields.

### 2.1 Relationships

Go to **Model view**. Delete any relationship Power BI auto-detected that is not in this table, then create these (`Manage relationships > New`). All are **many-to-one, single direction**.

| From (many side) | To (one side) | Active |
|---|---|---|
| `Sales[OrderDate]` | `Date[Date]` | Yes |
| `Sales[ShipDate]` | `Date[Date]` | **No** (used by `USERELATIONSHIP`) |
| `Sales[ProductKey]` | `Product[ProductKey]` | Yes |
| `Sales[CustomerKey]` | `Customer[CustomerKey]` | Yes |
| `Sales[StoreKey]` | `Store[StoreKey]` | Yes |
| `Sales[SalesRepKey]` | `SalesRep[SalesRepKey]` | Yes |
| `Returns[ReturnDate]` | `Date[Date]` | Yes |
| `Returns[ProductKey]` | `Product[ProductKey]` | Yes |
| `Returns[CustomerKey]` | `Customer[CustomerKey]` | Yes |
| `Returns[StoreKey]` | `Store[StoreKey]` | Yes |
| `Returns[SalesRepKey]` | `SalesRep[SalesRepKey]` | Yes |
| `Targets[Date]` | `Date[Date]` | Yes |

`Targets` is deliberately **not** related to Store or Product. It is at a coarser grain (Region x Category), so the `[Sales Target]` measure uses `TREATAS` instead. That is a great interview talking point.

Arrange the diagram as a star: facts in the middle, dimensions around them. Screenshot it for the README.

### 2.2 Date table

- Select the `Date` table > `Table tools > Mark as date table` > choose `Date[Date]`.
- **Sort by column** (select the column > `Column tools > Sort by column`):

| Column | Sort by |
|---|---|
| `Date[Month]` | `Month Number` |
| `Date[Month Year]` | `YearMonthKey` |
| `Date[Year Quarter]` | `YearQuarterKey` |
| `Date[Day Name]` | `Day of Week Number` |
| `Date[Fiscal Quarter]` | `Fiscal Month Number` |
| `Product[Price Band]` | `Price Band Sort` |
| `Customer[Cohort Quarter]` | `Cohort Quarter Sort` |

### 2.3 Hierarchies

Right-click the top field > **Create hierarchy**, then drag the others in:

- **Calendar**: `Year > Quarter > Month > Date`
- **Product Hierarchy**: `Category > Subcategory > Product`
- **Customer Geography**: `Region > Country > City` (in Customer)
- **Store Geography**: `Region > Country > Store` (in Store)

### 2.4 Data categories and formatting

- `Customer[City]` = **City**, `Customer[Country]` = **Country/Region**
- `Store[Latitude]` = **Latitude**, `Store[Longitude]` = **Longitude**
- Set `Summarization = Don't summarize` on all key and year columns.

### 2.5 Hide technical fields

Hide (right-click > **Hide in report view**) every `...Key` column on fact tables, all `...Sort`/`...Key` helper columns in `Date`, and raw numeric columns you will only use through measures (`Sales[Net Sales]`, `Sales[Gross Sales]`, etc.). Report builders should only see clean dimensions plus measures.

---

## 3. DAX: measures, calculation group, field parameters, security

**Features shown:** 70+ measures, TMDL view, display folders, dynamic format strings, calculation groups, What-if parameters, field parameters, static and dynamic RLS.

### 3.1 Measures (one paste)

1. Open **TMDL view** (the `</>` icon on the left rail).
2. Paste the whole of [`dax/01_measures.tmdl`](../dax/01_measures.tmdl) and click **Apply**.
3. You now have a `_Measures` table with every measure (in display folders, with formats), plus the `Top N` and `Extra Discount` slicer tables.

If TMDL view is not available in your build, use [`dax/measures_fallback.dax`](../dax/measures_fallback.dax) in **DAX query view** (instructions at the top of that file).

Browse [`docs/MEASURES.md`](MEASURES.md) to see what each measure does.

### 3.2 Calculation group

Paste [`dax/02_calculation_group.tmdl`](../dax/02_calculation_group.tmdl) into TMDL view and **Apply**. This adds `Time Intelligence[Time Calculation]` with items Current, MTD, QTD, YTD, PY, PY YTD, YoY, YoY %, Rolling 3M.

### 3.3 Field parameters

`Modeling > New parameter > Fields`. Build the two parameters in [`dax/03_field_parameters.dax`](../dax/03_field_parameters.dax) (`Metric Selector`, `Dimension Selector`), then add the `Metric Chart Title` measure from the same file.

### 3.4 Row-level security

`Modeling > Manage roles`. Create the three roles in [`dax/04_rls_roles.dax`](../dax/04_rls_roles.dax). Test each with `Modeling > View as`. Take a screenshot of the "Viewing as" banner for your portfolio.

### 3.5 Theme

`View > Themes > Browse for themes` > [`theme/aurora-theme.json`](../theme/aurora-theme.json).

---

## 4. Report pages

**Canvas:** keep the default 16:9 (1280 x 720). Use a consistent layout on every page:

```
+--------+-------------------------------------------------------+
|        |  Title (Report Title measure)          Data As Of     |
|  Nav   +-------------------------------------------------------+
|  rail  |  Slicer bar: Year | Region | Channel | ...            |
| (page  +-------------------------------------------------------+
|  navi- |  KPI cards                                            |
| gator) +---------------------------+---------------------------+
|        |  Main visual              |  Secondary visual         |
|        +---------------------------+---------------------------+
|        |  Detail visual            |  Detail visual            |
+--------+-------------------------------------------------------+
```

Create the first page fully, then **duplicate** it for the others so the nav rail, title and slicers stay identical.

### Page 1: Executive Overview

| Visual | Fields | Feature shown |
|---|---|---|
| Card (new card visual, multiple cards) | `Net Sales`, `Gross Margin %`, `Orders`, `Avg Order Value`, `Active Customers`, `Return Rate %` | New card visual. Add **reference label** `YoY Indicator` under Net Sales, color it with `fx > Field value > YoY Color`. |
| Line and clustered column chart | X: `Date[Month Year]`; columns: `Net Sales`; line: `Net Sales PY` | Combo chart, PY comparison |
| KPI | Value: `Net Sales`; Target: `Sales Target`; Trend axis: `Date[Month Year]` | KPI visual with goal |
| Map (or Azure Map) | Location: `Customer[City]`; Bubble size: `Net Sales`; Tooltips: `Gross Margin %` | Geo visual, data categories |
| Clustered bar | Y: `Product[Category]`; X: `Net Sales`; data labels on | Basic ranking |
| Donut | Legend: `Store[Channel]`; Values: `Net Sales` | Part-to-whole |
| Slicers | `Date[Year]` (button/tile slicer), `Store[Region]` (dropdown), `Store[Channel]` (button slicer) | New button slicer, dropdown slicer |
| Card / text box | `Report Title`, `Data As Of` | Dynamic text |

### Page 2: Sales Trends

| Visual | Fields | Feature shown |
|---|---|---|
| Line chart | X: `Date[Date]` (continuous); Y: `Net Sales`, `Avg Daily Sales (30D)` | Moving average |
| Line chart | X: `Date[Month Year]` as continuous (use `Date[Date]` with Month level); Y: `Net Sales`. **Analytics pane:** Forecast (6 months, 95% CI), Trend line. **Format:** Find anomalies on. | Forecasting, anomaly detection |
| Matrix | Rows: Calendar hierarchy; Columns: `Time Intelligence[Time Calculation]`; Values: `Net Sales` | **Calculation group**, drill down (+/- buttons) |
| Waterfall | Category: `Date[Year]`; Breakdown: `Product[Category]`; Y: `Net Sales` | Contribution to change |
| Ribbon chart | X: `Date[Year Quarter]`; Legend: `Product[Category]`; Y: `Net Sales` | Rank changes over time |
| Line chart with small multiples | X: `Date[Month]`; Y: `Net Sales`; Legend: `Date[Year]`; Small multiples: `Store[Region]` | Small multiples, seasonality |
| Clustered bar + 2 slicers | Slicers on `Metric Selector` and `Dimension Selector`; bar Y = `Dimension Selector`, X = `Metric Selector`; title `fx > Metric Chart Title` | **Field parameters**, dynamic title |
| Matrix with visual calculation | Rows: `Date[Month Year]`; Values: `Net Sales`. Then `Home > New visual calculation`: `Running Total = RUNNINGSUM([Net Sales])` and `vs Prev = [Net Sales] - PREVIOUS([Net Sales])` | **Visual calculations** |

### Page 3: Product Performance

| Visual | Fields | Feature shown |
|---|---|---|
| Slicer (single value / slider) | `Top N[Top N]` | What-if parameter |
| Clustered bar | Y: `Product[Product]`; X: `Net Sales`; visual filter `Is Top N Product = 1`; title shows `Top N Share %` | Dynamic Top N |
| Treemap | Category: `Product[Category]`, Details: `Product[Subcategory]`; Values: `Net Sales` | Hierarchical part-to-whole |
| Line and clustered column (Pareto) | X: `Product[Product]` sorted by Net Sales desc; columns: `Net Sales`; line: `Pareto Cumulative %` (secondary axis); constant line at 80% | **Pareto / ABC analysis** |
| Scatter | Values: `Product[Product]`; X: `Net Sales`; Y: `Gross Margin %`; Size: `Units Sold`; Legend: `Product[Category]`; **Play axis:** `Date[Year]` | Scatter with play axis, average lines from Analytics pane |
| Matrix | Rows: Product Hierarchy; Values: `Net Sales` (data bars), `Gross Margin %` (background `fx > Field value > Margin Color`), `Net Sales YoY %` (icons), `Net Sales` sparkline by `Date[Month]`, `ABC Class` | **Conditional formatting** (data bars, field-value colors, icons), **sparklines** |

**Bookmark toggle (chart vs table):** put the Top N bar chart and a table of the same data in the same spot. `View > Selection` to show/hide each. `View > Bookmarks > Add` "Chart view" and "Table view" (untick **Data** so slicers are not reset). Add two buttons (`Insert > Buttons > Blank`) and set their **Action** to each bookmark.

### Page 4: Customer Insights

| Visual | Fields | Feature shown |
|---|---|---|
| Cards | `Active Customers`, `New Customers`, `Returning Customers`, `Net Sales per Customer` | |
| Stacked column | X: `Date[Year Quarter]`; Y: `New Customers`, `Returning Customers` | New vs returning |
| Matrix (cohort heatmap) | Rows: `Customer[Cohort Quarter]`; Columns: `Date[Year Quarter]`; Values: `Cohort Retention %`; background color scale (white to blue) | **Cohort analysis** |
| Funnel | Category: `Customer[Purchase Frequency]`; Values: `Active Customers` | Funnel |
| Clustered column | X: `Customer[Segment]`; Legend: `Customer[LoyaltyTier]`; Y: `Net Sales` | |
| Decomposition tree | Analyze: `Net Sales`; Explain by: `Store[Region]`, `Customer[Segment]`, `Customer[AgeGroup]`, `Store[Channel]`, `Product[Category]` | **AI: decomposition tree** (use "High value" AI splits) |

### Page 5: Targets & What-If

| Visual | Fields | Feature shown |
|---|---|---|
| Cards | `Net Sales YTD`, `Sales Target YTD`, `Target Achievement %`, `Target Status` | |
| Gauge | Value: `Net Sales`; Target: `Sales Target` | Gauge |
| Line and clustered column | X: `Date[Month Year]`; columns: `Net Sales`; line: `Sales Target` | Actual vs target |
| Matrix | Rows: `Store[Region]`; Columns: `Product[Category]`; Values: `Target Achievement %` with background `fx > Field value > Target Status Color` | Traffic-light formatting, TREATAS |
| Clustered bar with error bars | Y: `Store[Region]`; X: `Net Sales`. **Analytics > Error bars:** Upper and Lower bound both = `Sales Target`, marker on | Error bars used as target markers |
| Slider slicer | `Extra Discount[Extra Discount]` | **What-if parameter** |
| Cards | `Projected Net Sales`, `Projected Gross Margin`, `Projected Margin Impact` | Scenario modelling |
| Clustered column | X: `Product[Category]`; Y: `Gross Margin`, `Projected Gross Margin` | Before vs after |

### Page 6: Returns & Operations

| Visual | Fields | Feature shown |
|---|---|---|
| Cards | `Return Rate %`, `Return Amount`, `Avg Days to Ship (Online)` | KEEPFILTERS demo |
| Clustered bar | Y: `Product[Subcategory]`; X: `Return Rate %`, sorted desc | |
| Donut | Legend: `Returns[ReturnReason]`; Values: `Returned Lines` | |
| Key influencers | Analyze: `Returns[Reason Group]`; Explain by: `Product[Category]`, `Product[Subcategory]`, `Store[Channel]`, `Customer[AgeGroup]`, `Product[Price Band]` | **AI: key influencers** (finds Apparel/Footwear and Online) |
| Line chart | X: `Date[Month Year]`; Y: `Net Sales`, `Net Sales by Ship Date` | **Inactive relationship** via USERELATIONSHIP |
| Q&A visual | Suggested questions: "net sales by region as a bar chart", "top 5 products by gross margin" | **Natural-language Q&A** |

### Page 7 (hidden): Product Detail (drillthrough)

1. New page, name it `Product Detail`. Right-click the tab > **Hide page**.
2. In the Visualizations pane > **Drill through** well, add `Product[Product]`. Power BI adds a back button automatically.
3. Visuals: card with product name, cards for `Net Sales`, `Gross Margin %`, `Units Sold`, `Return Rate %`, `Product Rank`; line chart of `Net Sales` and `Net Sales PY` by month; bar of `Net Sales` by `Store[Region]`.
4. Test: on Page 3, right-click any product > **Drill through > Product Detail**.

### Page 8 (hidden): Region Tooltip (report page tooltip)

1. New page, `Format > Page information > Allow use as tooltip` on; `Canvas settings > Type > Tooltip`.
2. Add `Net Sales`, `Net Sales YoY %`, `Gross Margin %` cards and a small line chart by month.
3. Add `Store[Region]` to the **Tooltip** fields well. Hide the page.
4. On any visual that uses Region, set `Format > General > Tooltips > Type: Report page > Region Tooltip`.

---

## 5. Interactivity and navigation

- **Page navigator:** `Insert > Buttons > Navigator > Page navigator`, place it in the left rail, then copy it to every page. Hidden pages are excluded automatically.
- **Sync slicers:** `View > Sync slicers`. Sync Year and Region across all visible pages.
- **Edit interactions:** select the Category bar chart on Page 1, `Format > Edit interactions`, set the KPI visual to **None** so it always shows the total.
- **Reset button:** clear all slicers, add a bookmark "Reset" (Data ticked), add a button with that action.
- **Info overlay:** a shape + text box explaining how to use the page, hidden by default; two bookmarks ("Info on" / "Info off") toggle it from an `i` button.
- **Drill down:** on the combo chart, put the Calendar hierarchy on the X axis and use the drill arrows.

---

## 6. Polish (the stuff reviewers notice)

- **Alt text and tab order:** every visual > `Format > General > Alt text`; `View > Selection > Tab order`. Accessibility is a strong talking point.
- **Mobile layout:** `View > Mobile layout`, drag the KPI cards, slicers and 2 to 3 key visuals onto the phone canvas for Page 1.
- **Performance Analyzer:** `Optimize > Performance analyzer > Start recording > Refresh visuals`. Screenshot the result and note the slowest visual (probably the Pareto chart).
- **DAX query view:** run `EVALUATE SUMMARIZECOLUMNS('Date'[Year], "Net Sales", [Net Sales], "YoY", [Net Sales YoY %])` to show you can query the model directly.
- **Consistency:** same title font size, same card size, aligned grid (`View > Gridlines`, `Snap to grid`).

---

## 7. Publish and share (optional, needs a work or school Microsoft account)

1. `Home > Publish` to a workspace.
2. In the Service: add RLS members under `Dataset > Security`.
3. **Scheduled refresh:** local CSVs need an on-premises data gateway. Simpler: put the `data` folder in OneDrive/SharePoint and point `DataFolder` at it.
4. Create an **App** from the workspace, add a **subscription** to Page 1, set a **data alert** on the Net Sales card (pin it to a dashboard first).
5. **Portfolio link:** `File > Embed report > Publish to web (public)` creates a public URL. The data is fictional, so this is safe for this project, but your tenant admin must allow it. Never do this with real company data.

**No account?** Export to PDF (`File > Export > PDF`), record a 60 to 90 second screen walkthrough, and put screenshots in [`screenshots/`](../screenshots).

---

## 8. Finish the repo

- Save screenshots as `screenshots/01-executive-overview.png`, `02-sales-trends.png`, etc. The README already links them.
- Save the model diagram as `screenshots/model-diagram.png`.
- Commit your `.pbix` (or `.pbip` folder) to the repo so reviewers can download it.
