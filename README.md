# Retail Category, Product & Executive Scorecard — Power BI Suite

> **Role & Project Context:** Academic Business Analytics & Data Visualization Project (MBA Business Analytics, Semester III) — **Group Leader & Lead Power BI Developer** (Harshad Malgonde).  
> **Data Notice:** Built on a multi-year retail BI benchmark data warehouse (2010–2012, USD) with zero proprietary client data or PII.

---

## Overview

A **3-page executive Power BI reporting suite** built on a multi-dimensional retail star schema (`ITEM_CCTR_MNTH_SLS` + 8 lookup dimensions) that connects **category & supplier profitability**, **dynamic product/regional time-series exploration**, and a **C-suite quarterly Management Scorecard** into one cohesive BI product.

**Core Stack:** Power BI Desktop · Star-Schema Data Modeling · DAX (`DIVIDE`, `SWITCH`, `SELECTEDVALUE`) · Disconnected Parameter Tables · Bookmarks & Action Buttons · `advancedSlicerVisual`

**Full 3-Page Visual Export (GitHub Inline Viewer):** [docs/Retail_Executive_Scorecard_Dashboard.pdf](docs/Retail_Executive_Scorecard_Dashboard.pdf)

---

## Business Problem

Retail category managers and executives often juggle disconnected spreadsheets for supplier margins, product-line trends, and quarterly KPI reviews:
- **Category & Supplier Visibility:** Needed a single view to compare subcategory revenue share against unit volume, total cost, and supplier-level profit margins.
- **Flexible Granularity & KPI Exploration:** Product analysts needed to inspect Revenue, Profit, Profit %, Units Sold, and Total Cost across both **Monthly** and **Quarterly** horizons without cluttering the canvas with duplicate pages.
- **Executive Quarterly Tracking:** Leadership needed a clean 3-year (2010–2012) scorecard tracking top-line revenue, bottom-line profit, margin %, and units sold side-by-side.

---

## Scope & Data Summary

- **Schema:** Retail warehouse model centered on `ITEM_CCTR_MNTH_SLS` linked to `LU_CATEGORY`, `LU_SUBCATEG`, `LU_SUPPLIER`, `LU_REGION`, `LU_COUNTRY`, `LU_MONTH`, `LU_QUARTER`, and `LU_YEAR`, plus dedicated `_Key Measures` and disconnected `Metric Selection` tables.
- **Time Horizon:** 3 years (**2010–2012**, Monthly & Quarterly hierarchies).
- **Verified Snapshot Example (Page 1 — South Region, Electronics Category):**
  - Total Revenue: **$3,741,752.65** · Total Profit: **$653,980.01** · Profit Margin: **17.48%** · Units Sold: **12,939** · Total Cost: **$3,087,772.64**.
  - Top subcategories: **Cameras** (`21.04%` share, `$787.2K` revenue, `17.67%` margin) and **Video Equipment** (`20.94%` share, `$783.4K` revenue, `18.04%` margin).
  - Supplier margin spread: **ACS Innovations** (`17.67%` on `$787.2K`) vs. **ATF Electronics** (`15.97%` on `$242.3K`).

---

## Methodology & 3-Page Dashboard Architecture

Full ER diagram and visual/bookmark breakdown: [docs/data_model_and_ux.md](docs/data_model_and_ux.md) · Standalone DAX library: [dax/retail_scorecard_measures.dax](dax/retail_scorecard_measures.dax)

1. **Page 1 — Category Performance (`7 visuals`):**
   - Region & Category slicers driving Subcategory Performance and Supplier Analysis matrices (Revenue, Profit, Profit %, Units Sold, Total Cost), Monthly Revenue vs. Profit area chart, and Revenue Contribution by Subcategory horizontal bar chart.
   <!-- Optional PNG once exported: ![Category Performance](assets/01_category_performance.png) -->
2. **Page 2 — Product Performance (`45 visuals`, `2 Bookmarks` + `6 Action Buttons`):**
   - Disconnected `Metric Selection` table powering `Selected Metric` (`SWITCH(SELECTEDVALUE(...))`) across Revenue, Product, and Regional stacked area charts.
   - Interactive **`Monthly view` ↔ `Quarterly View`** bookmark toggle buttons switching all 3 analytical panels cleanly between monthly and quarterly grain.
   <!-- Optional PNG once exported: ![Product Performance](assets/02_product_performance.png) -->
3. **Page 3 — Management Scorecard (`6 visuals`):**
   - Executive 2×2 quarterly trend grid tracking **Revenue**, **Profit**, **Profit (%)**, and **Units Sold** across Q1–Q4 (2010–2012) with an `advancedSlicerVisual` year selector.
   <!-- Optional PNG once exported: ![Management Scorecard](assets/03_management_scorecard.png) -->

---

## Repository Structure

```text
03-retail-executive-scorecard-powerbi/
├── dax/
│   └── retail_scorecard_measures.dax              # Core KPIs + SWITCH() dynamic metric switcher
├── docs/
│   ├── Retail_Executive_Scorecard_Dashboard.pdf   # Clean 3-page visual PDF export
│   ├── data_model_and_ux.md                       # Mermaid star schema, bookmark map & polish notes
│   └── gemini_notebook_upload_pack.md             # Grounded interview/review upload pack
├── .gitignore                                     # Excludes raw *.pbix & *.xlsx files
└── README.md
```

---

## Resume / CV & LinkedIn Bullets

- **Retail Star-Schema BI Suite:** Designed a 3-page Power BI executive reporting suite (Category Performance, Product Performance, Management Scorecard) on an 8-dimension retail star schema tracking multi-year Revenue, Profit, Margin %, Cost, and Units Sold.
- **Dynamic Self-Service UX:** Built a disconnected `Metric Selection` parameter table (`SWITCH`/`SELECTEDVALUE` DAX) paired with **`Monthly view` ↔ `Quarterly View`** bookmark toggle buttons across 6 stacked area charts, enabling seamless KPI and granularity switching.
- **Commercial & Supplier Insights:** Surfaced subcategory revenue concentration (e.g., Cameras & Video Equipment driving `42%` of South Electronics revenue) and supplier margin variance (`15.97%`–`17.67%`) to support category and vendor negotiations.

---

## Limitations & Polish Notes

- **Raw `.pbix` Excluded:** The 10.4 MB `.pbix` is excluded via `.gitignore` (contains Power BI Service `Connections` GUIDs); export a clean `.pbit` template if sharing the live model structure.
- **Minor Visual Polish Noted:** Before exporting standalone PNGs, widen the Page 3 chart title (`"Profit(%) by Year and Quar"` → `"Profit (%) by Year and Quarter"`) and abbreviate Page 2 monthly x-axis labels for crisper readability.
- **Attribution:** **Harshad Malgonde** — Group Leader & Lead Power BI Developer (*Business Analytics & Data Visualization*, MBA Semester III).
