# Resume Bullets and Interview Prep

## Resume entry

**Aurora Outfitters Sales Analytics | Power BI, DAX, Power Query (M)**  · [github.com/NishantGupta854/Trial](https://github.com/NishantGupta854/Trial)

Pick 3 or 4 bullets. Replace bracketed numbers with your own once the report is built.

- Built an 8-page Power BI report on a 46K-row retail dataset, modelled as a star schema (3 fact tables, 5 dimensions) with role-playing dates and virtual relationships via `TREATAS`.
- Wrote 70+ DAX measures covering time intelligence (YTD, PY, YoY, rolling 12M), Pareto/ABC classification, cohort retention and new-vs-returning customers; reduced repeated logic with a calculation group.
- Cleaned and reshaped raw CSVs in Power Query with custom M functions (text standardisation, de-duplication, unpivot, group-by/merge), making the pipeline reproducible from one folder parameter.
- Implemented static and dynamic row-level security (`USERPRINCIPALNAME`, manager lookups) so each sales rep and regional manager sees only their own data.
- Added self-service features (field parameters, what-if discount simulator, drillthrough, report-page tooltips, bookmarks) and AI visuals (key influencers, decomposition tree, anomaly detection).
- Surfaced insights such as online revenue nearly doubling while retail grew ~11%, and footwear returns driven by sizing, suggesting a sizing guide to cut returns.

## 60-second walkthrough script

1. **Problem:** "A retailer wants one place to track sales vs target, product mix, customer retention and returns."
2. **Data:** "Messy CSVs: inconsistent text, duplicates, blank discounts and a wide target sheet. I cleaned them in Power Query with reusable functions."
3. **Model:** "Star schema. Targets are at a coarser grain, so instead of a many-to-many relationship I used TREATAS in the measure."
4. **DAX:** "Show the calculation-group matrix: one click gives YTD, PY and YoY for any measure."
5. **Self-service:** "Field parameters let users pick the metric and dimension; the what-if slider shows that deeper discounts lose margin."
6. **Security:** "Switch to 'View as Sales Rep' to show dynamic RLS."
7. **Insight:** "Finish with one business recommendation."

## Likely interview questions (and where your answer lives)

| Question | Your answer, in short | Show them |
|---|---|---|
| Why a star schema? | Simpler filter paths, faster VertiPaq compression, predictable DAX. | Model diagram |
| Calculated column vs measure? | Columns are computed at refresh and stored (row context). Measures are computed at query time (filter context). I did row-level math in Power Query and aggregations as measures. | `Sales` query, `_Measures` |
| What does CALCULATE do? | Evaluates an expression in a modified filter context; also triggers context transition inside iterators. | `Net Sales PY`, `New Customers` |
| ALL vs ALLSELECTED vs REMOVEFILTERS? | ALL ignores all filters, ALLSELECTED keeps outside-the-visual filters (slicers), REMOVEFILTERS is ALL used only as a CALCULATE modifier. | `% of Grand Total`, `% of Category` |
| How do you handle two date columns? | One active relationship, one inactive, and `USERELATIONSHIP` in a measure. | `Net Sales by Ship Date` |
| Why a calculation group? | Avoids writing YTD/PY/YoY versions of every measure. 9 items x N measures with no duplication. | Page 2 matrix |
| How does dynamic RLS work? | A role filter `[Email] = USERPRINCIPALNAME()` on the rep table propagates to facts through relationships. | `View as` screenshot |
| How did you check performance? | Performance Analyzer to find the slowest visual, DAX query view to test measures, avoided bi-directional filters. | Performance Analyzer screenshot |
| What's the difference between Import and DirectQuery? | Import caches data in memory (fast, needs refresh); DirectQuery queries the source live (fresh, slower, DAX limits). This project uses Import. | |

## Next-level extensions (if you want to keep going)

- Point `DataFolder` at SharePoint and set up scheduled refresh in the Service.
- Save as **PBIP** and commit the folder so reviewers can diff the model and report in Git.
- Add a **Deployment pipeline** (Dev, Test, Prod) if you have Premium/PPU or Fabric capacity.
- Rebuild the source in a Fabric Lakehouse and switch the model to **Direct Lake**.
