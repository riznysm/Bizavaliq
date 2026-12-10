# Design research and changes

| Reference | Application decision |
|---|---|
| [Power BI dashboard guidance](https://learn.microsoft.com/en-us/power-bi/create-reports/service-dashboards-design-tips) | Keep revenue, profit and expenses ahead of detailed analysis on the overview. |
| [Tableau dashboard guidance](https://help.tableau.com/current/pro/desktop/en-gb/dashboards_best_practices.htm) | Use a chronological revenue chart and keep exact values available in a table. |
| [Metabase dashboard guidance](https://www.metabase.com/learn/metabase-basics/querying-and-dashboards/dashboards/bi-dashboard-best-practices) | Keep product filters next to the product table, because they scope that table. |
| [Apache Superset dashboard workflow](https://superset.apache.org/docs/using-superset/creating-your-first-dashboard/) and [Looker dashboards](https://docs.cloud.google.com/looker/docs/creating-user-defined-dashboards) | Retain predictable dashboard-to-data-library navigation and clearly label analysis sources. |
| [Carbon data-table guidance](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines) | Keep a concise table heading, standard column labels and tabular numbers for comparisons. |
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | Check headings, controls, contrast, and document reflow at 320 CSS px. Allow tables to scroll within their own region when needed. |

The interface retains the forest green and emerald palette, IBM Plex Sans, two themes, and the original dashboard structure. Local variable fonts replace redundant font payloads without changing the type family. The release removes an external AI guide and the cloud answer picker. Reporting stays available and the default knowledge screen now describes the local answer source. Responsive and accessibility evidence is recorded in the release checklist.

The account menu now uses its visible name and a screen-reader label within the native disclosure. The forecast keeps the source and history length next to its heading, where they stay visible in a screenshot and when jumping to the forecast.
