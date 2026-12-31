# Retail Executive Scorecard — Power BI Analytics Suite & Interactive Replica

[![Streamlit App](https://img.shields.io/badge/Streamlit_App-Live_Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://retail-executive-scorecard-power-bi-suite.streamlit.app/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Star%20Schema%20%7C%20DAX%20%7C%20Bookmarks-F2C811?logo=powerbi&logoColor=black)](#6-dashboard-screenshots--visual-highlights)
[![PDF Export](https://img.shields.io/badge/Report%20PDF-3--Page%20Export-0D9488.svg)](docs/Retail_Executive_Scorecard_Dashboard.pdf)
[![Domain](https://img.shields.io/badge/Domain-Retail%20Commercial%20BI-1F6BB3.svg)](#)

> **Live Interactive Dashboard:** [Retail Executive Scorecard (Streamlit Replica)](https://retail-executive-scorecard-power-bi-suite.streamlit.app/)

A three-page **Retail Business Intelligence Suite** designed to help category managers and leadership track revenue, profit margin, unit volume, and supplier economics across **category, subcategory, supplier, region, and time (2010–2012, USD)**. Backed by a clean multi-dimensional star schema (`ITEM_CCTR_MNTH_SLS` + 8 lookup dimensions) and dynamic DAX `_Key Measures`, the suite is paired with a live in-memory **Streamlit replica** (`streamlit_app.py`) so anyone can test all slicers, dynamic KPI switching, and `Monthly / Quarterly` toggles directly in the browser.

| Project Snapshot | Details |
|---|---|
| **Business Domain** | Retail Commercial Performance, Category & Supplier Margin Analytics |
| **Model & Time Scope** | 2010–2012 retail warehouse (USD) · 1 central reporting fact table + 8 lookup dimensions + disconnected KPI switcher |
| **Core Tools** | Power BI Desktop, DAX (`SWITCH`, `SELECTEDVALUE`, `DIVIDE`), Star-Schema Modeling, Bookmarks, Python (`streamlit`, `plotly`, `pandas`) |
| **Primary Deliverable** | 3-page Power BI suite + PDF export, standalone DAX library, and an interactive 4-tab Streamlit replica |
| **Example Verified Slice** | **Electronics / South:** **`$3.74M` Revenue**, **`$654K` Profit (`17.48%` margin)**, `12,939` units; Cameras (`21.04%`) & Video Equipment (`20.94%`) lead revenue |

---

## 1. Business Context & Problem Statement

Retail category teams and executives often struggle to connect **supplier margin differences**, **subcategory sales concentration**, and **quarterly performance trends** when reports live in separate spreadsheets. Building separate dashboard pages for every KPI (Revenue, Profit, Margin %, Units, Cost) and every time grain (Monthly vs. Quarterly) also clutters reports and slows adoption.

This suite solves three practical management needs:
1. **Category & Supplier Visibility:** Compare subcategory revenue share against profit margin and supplier performance on one screen.
2. **Flexible KPI & Time-Grain Switching:** Let managers toggle between 5 KPIs and switch between Monthly and Quarterly views on the same page without report bloat.
3. **Executive Quarterly Tracking:** Provide a clean 3-year quarterly scorecard (`2010–2012`) highlighting seasonal patterns and margin consistency.

---

## 2. What I Did, How I Did It & Business Impact

- **Modeled a multi-dimensional retail star schema:** Connected the monthly fact table (`ITEM_CCTR_MNTH_SLS`) to 8 lookup dimensions (`LU_CATEGORY`, `LU_SUBCATEG`, `LU_SUPPLIER`, `LU_REGION`, `LU_COUNTRY`, `LU_MONTH`, `LU_QUARTER`, `LU_YEAR`) and centralized KPIs inside a dedicated `_Key Measures` table.
- **Engineered a dynamic KPI switcher & time-grain toggle in DAX:** Implemented a disconnected `Metric Selection` parameter table paired with `SWITCH(SELECTEDVALUE(...))` ([dax/retail_scorecard_measures.dax](dax/retail_scorecard_measures.dax)) and **Monthly / Quarterly bookmarks**, allowing executives to inspect 5 different KPIs across 2 time grains without duplicating visuals.
- **Surfaced subcategory concentration & supplier margin spreads:** In the verified **Electronics / South** view (`$3,741,752.65` revenue, `$653,980.01` profit, `17.48%` margin), highlighted that **Cameras (`21.04%`)** and **Video Equipment (`20.94%`)** drive ~42% of category revenue, while supplier margins vary noticeably (**ACS Innovations `17.67%`** vs. **ATF Electronics `15.97%`**)—supporting targeted vendor negotiations.
- **Built a browser-accessible Streamlit replica:** Because Power BI Publish-to-Web is disabled on student tenants and raw `.pbix` files are excluded, engineered `streamlit_app.py` with an in-memory 2010–2012 star-schema warehouse calibrated to match the verified Electronics / South snapshot exactly.

---

## 3. End-to-End Analytical Workflow

```mermaid
flowchart LR
    A["1. Retail Warehouse<br/>Fact: ITEM_CCTR_MNTH_SLS<br/>+ 8 Lookup Dimensions"] --> B["2. Star-Schema Model<br/>Clean 1-to-Many Keys<br/>2010–2012 (USD)"]
    B --> C["3. DAX _Key Measures<br/>Revenue, Profit, Margin %<br/>SWITCH / SELECTEDVALUE"]
    C --> D["4. 3-Page Power BI UX<br/>Category · Product · Scorecard<br/>Monthly/Quarterly Bookmarks"]
    D --> E["5. Accessible Delivery<br/>3-Page PDF Export +<br/>4-Tab Streamlit Replica"]
```

1. **Star-Schema Modeling:** Linked monthly item/cost-center sales to product, supplier, geography, and calendar lookup tables.
2. **Centralized DAX Library:** Defined additive totals (`Revenue`, `Profit`, `Units sold`, `Total Cost`), safe ratio division (`DIVIDE([Profit], [Revenue], 0)`), and the dynamic `Selected Metric` measure.
3. **Interactive UX Design:** Paired category/region slicers with `Monthly` / `Quarterly` bookmark action buttons across 3 focused report pages.
4. **Portfolio Delivery:** Exported the full 3-page PDF ([docs/Retail_Executive_Scorecard_Dashboard.pdf](docs/Retail_Executive_Scorecard_Dashboard.pdf)), documented the schema ([docs/data_model_and_ux.md](docs/data_model_and_ux.md)), and deployed `streamlit_app.py`.

---

## 4. Key Concepts Explained Simply

- **Star-Schema Data Model:** Places sales transactions in one central *Fact* table surrounded by clean *Dimension* lookup tables (Category, Supplier, Region, Calendar) so filters run fast and avoid double-counting.
- **Disconnected Parameter Table (`Metric Selection`):** A small standalone table listing KPI names that lets users switch which metric a chart displays (`Revenue`, `Profit`, `Margin %`, `Units`, `Cost`) with a single click.
- **DAX `SWITCH` + `SELECTEDVALUE`:** Reads whichever KPI the user clicked in the slicer and dynamically routes the right formula into every chart on the page.
- **Safe Ratio Division (`DIVIDE`):** Calculates `Profit (%)` as total profit divided by total revenue—preventing divide-by-zero errors and ensuring weighted-average margins stay accurate across filters.
- **Bookmarks & Action Buttons:** Save alternate page states (such as Monthly vs. Quarterly charts) so executives can flip time grains smoothly without leaving the page.

---

## 5. Verified Report Snapshot (Electronics / South, 2010–2012)

| KPI | Verified Report Value | Business Observation |
|---|---:|---|
| **Revenue** | **$3,741,752.65** | Cameras (`21.04%`) & Video Equipment (`20.94%`) contribute ~42% of category revenue |
| **Profit** | **$653,980.01** | Healthy absolute profit contribution in South Electronics |
| **Profit Margin (`Profit %`)** | **17.48%** | Supplier margins range from `17.67%` (ACS Innovations) to `15.97%` (ATF Electronics) |
| **Units Sold** | **12,939** | Balanced volume across 6 Electronics subcategories |
| **Total Cost** | **$3,087,772.64** | Derived directly via `[Revenue] - [Profit]` |

---

## 6. Dashboard Screenshots & Visual Highlights

### 1. Management Scorecard (Quarterly KPIs, 2010–2012)
![Management Scorecard](assets/Management%20Scorecard.png)
*Tracks Revenue, Profit, Profit Margin (%), and Units Sold across 12 consecutive quarters with a clean year selector.*

### 2. Category Performance (Subcategory & Supplier Margins)
![Category Performance](assets/Category%20Performance.png)
*Combines subcategory revenue share, monthly trends, and detailed subcategory/supplier profitability matrices.*

### 3. Product Performance (Dynamic KPI & Monthly/Quarterly Toggle)
![Product Performance](assets/Product%20Performance.png)
*Powered by `Selected Metric` (`SWITCH` / `SELECTEDVALUE`) and bookmark action buttons for seamless time-grain switching.*

### 4. Power BI Star-Schema Data Model
![Data Model Schema](assets/Data%20Model%20Schema.png)
*Illustrates the central `ITEM_CCTR_MNTH_SLS` fact table connected to category, supplier, geography, and calendar dimensions.*

---

## 7. Repository Structure & Quick Start

```text
Retail Executive Scorecard Power BI Suite/
├── assets/
│   ├── Category Performance.png             # Page 1 screenshot (Electronics / South)
│   ├── Product Performance.png              # Page 2 screenshot (Dynamic Metric & Time Toggle)
│   ├── Management Scorecard.png             # Page 3 screenshot (Quarterly 2010–2012)
│   └── Data Model Schema.png                # Star-schema relationship diagram
├── dax/
│   └── retail_scorecard_measures.dax        # Standalone _Key Measures DAX library
├── docs/
│   ├── Retail_Executive_Scorecard_Dashboard.pdf
│   └── data_model_and_ux.md                 # Star-schema & UX architecture blueprint
├── gemini_notebook_upload_pack.md           # Grounded project context pack
├── streamlit_app.py                         # 4-tab interactive Streamlit replica
├── requirements.txt
├── .gitattributes
├── .gitignore
└── README.md
```

### Quick Start (Run Streamlit Replica Locally)
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

---

## 8. Role Attribution & Limitations

- **Role:** **Group Leader & Lead Power BI Developer** (MBA Business Analytics & Data Visualization).
- **Data & Scope Note:** Uses a 2010–2012 retail benchmark warehouse (USD) with zero proprietary client data or PII. The raw `.pbix` file is excluded via `.gitignore`; in `streamlit_app.py`, the `Electronics / South` slice matches the verified Power BI report snapshot exactly while all other slices are deterministic synthetic demo records following the identical star schema.
