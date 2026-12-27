# FlowChain — Power BI redesign

The original PBIX, Excel source and report definition are unchanged in this development branch.

**Proposed theme:** `FlowChain_Petroleum_Copper.json` uses the same petroleum green, copper and ivory identity as the web application. In Power BI Desktop, use View → Themes → Browse for themes, select the JSON, and save a new copy of the report. Existing individually formatted visuals may need to be reset to theme defaults.

## Recommended report layout

| Page | Content |
|---|---|
| Operations Overview | Four KPIs: distinct assets, average efficiency, total recorded downtime, average risk. Downtime by site and month. |
| Asset Reliability | Asset category and site filters, observed risk, efficiency, downtime and latest observation detail. |
| Supply & Cost Intelligence | Recorded repair cost and loss by site/category; reported stock as an observation, not a current inventory total. |
| Site Performance | Comparative site efficiency and downtime, observation count and date filters. |

Use consistent 16:9 pages, a left navigation rail, four white KPI tiles where applicable, muted grid lines and calm green/copper visual accents. Do not use the current sample supplier or work-order records as if they were in the historical Excel data.

**Validation:** JSON syntax checked. Power BI Desktop was not available in the build environment; import and visual-level styling must be reviewed in Desktop. No PBIX file was edited.
