# Retail Executive Scorecard | Power BI Analytics Suite

A three-page Power BI reporting suite for exploring retail performance across **category, product, supplier, region, and time**. The report combines operational detail with an executive quarterly scorecard, supported by a multi-dimensional retail data model and reusable DAX measures.

> **Project context:** MBA Business Analytics — Business Analytics & Data Visualization, Semester III  
> **Role:** Group Leader & Lead Power BI Developer — Harshad Malgonde  
> **Data:** Retail benchmark warehouse covering 2010–2012 (USD); no proprietary client data or personal information.

---

---

## Executive Impact & Contribution Highlights

- **Built** a 3-page Executive Retail Scorecard in Power BI backed by a star-schema data model and custom DAX measures (`YoY %`, `Gross Margin %`, `Category Contribution`, `Top-N Ranking`) to surface revenue concentration and margin leakage.
- **Translated** static `.pbix` reporting into an interactive **Streamlit Executive Scorecard** (`streamlit_app.py`) with dynamic regional/category filtering so stakeholders can stress-test sales mix and profitability live.
- **Visualized** management KPIs, category performance, product mix, and schema architecture directly in the repository for instant recruiter review.

### Dashboard & Data Model Screenshots
![Management Scorecard](assets/Management%20Scorecard.png)
![Category Performance](assets/Category%20Performance.png)
![Product Performance](assets/Product%20Performance.png)
![Data Model Schema](assets/Data%20Model%20Schema.png)

---

## Interactive Demo (Streamlit Community Cloud)
 [![Streamlit App](https://img.shields.io/badge/Streamlit_App-Live_Dashboard_-FF4B4B?logo=streamlit&logoColor=white)](https://retail-executive-scorecard-power-bi-suite.streamlit.app/)

Because **Power BI Publish-to-Web is disabled on the university student tenant** (and raw `.pbix` / warehouse data files are excluded via `.gitignore`), this repository includes an interactive Streamlit replica (`streamlit_app.py`) backed by an in-memory 2010–2012 star-schema dataset so reviewers can test all slicers, DAX `_Key Measures` (`Selected Metric`), and the `Monthly` / `Quarterly` bookmark toggle directly in the browser.

- **Live demo:** [Launch Retail Executive Scorecard (Streamlit Community Cloud)](https://retail-executive-scorecard-power-bi-suite.streamlit.app/)
- **Run locally:**

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

*Data note:* The `Electronics` / `South` slice is calibrated to match the verified Power BI report snapshot above; all other slices across 2010–2012 are synthetic demo records structured identically to `ITEM_CCTR_MNTH_SLS` and its 8 lookup dimensions.

---

## Dashboard at a glance

| Report page | What it answers | Main interactions |
|---|---|---|
| **Category Performance** | Which subcategories and suppliers contribute revenue and profit, and how do their margins compare? | Category and region slicers; cross-filtering |
| **Product Performance** | How do selected metrics vary by product subcategory and region over time? | Country, category, metric and product/region filters; monthly/quarterly bookmark toggle |
| **Management Scorecard** | How are revenue, profit, profit margin and units sold trending quarter by quarter? | Year selection across 2010–2012 |

**Core technologies:** Power BI Desktop · DAX · dimensional/star-schema modeling · disconnected parameter tables · `SWITCH` / `SELECTEDVALUE` · bookmarks · action buttons · `advancedSlicerVisual`

**Full report export:** [View the 3-page dashboard PDF](docs/Retail_Executive_Scorecard_Dashboard.pdf)

---

## Dashboard screenshots

### 1. Category Performance

The page combines a subcategory revenue-contribution bar chart, monthly revenue and profit trends, and two detail matrices for subcategory and supplier performance. Category and region slicers drive the view.

![Category Performance dashboard](assets/Category%20Performance.png)

*Illustrative selected view: Electronics category and South region.*

### 2. Product Performance

The page supports product and regional time-series exploration. A disconnected **Metric Selection** table drives the selected KPI, while bookmark controls switch the three analytical panels between monthly and quarterly views.

![Product Performance dashboard](assets/Product%20Performance.png)

*Illustrative selected view: USA, Books, Revenue; monthly view with selected subcategories and regions.*

### 3. Management Scorecard

The scorecard presents four quarterly trends — Revenue, Profit, Profit (%), and Units Sold — across 2010, 2011, and 2012, with a year selector.

![Management Scorecard dashboard](assets/Management%20Scorecard.png)

### 4. Data Model

The report model contains a central monthly item/cost-centre sales table, lookup dimensions for category, subcategory, supplier, geography and time, plus dedicated measure and metric-selection helper tables. The wider model also contains supporting fact and summary tables.

![Power BI data model schema](assets/Data%20Model%20Schema.png)

---

## Business problem

Retail category teams and leadership need to connect supplier profitability, product-line performance, regional trends and quarterly KPIs without relying on disconnected spreadsheet views.

This project addresses three reporting needs:

- **Category and supplier visibility:** Compare subcategory revenue contribution with profit, margin, units sold and total cost, and inspect supplier-level performance.
- **Flexible KPI and time-grain analysis:** Explore Revenue, Profit, Profit (%), Units Sold and Total Cost across monthly and quarterly views without creating separate report pages for each metric and time grain.
- **Executive performance tracking:** Review revenue, profit, margin and unit-volume trends over a consistent three-year quarterly horizon.

---

## Data and model

- **Reporting fact table:** `ITEM_CCTR_MNTH_SLS`
- **Eight principal lookup dimensions:** `LU_CATEGORY`, `LU_SUBCATEG`, `LU_SUPPLIER`, `LU_REGION`, `LU_COUNTRY`, `LU_MONTH`, `LU_QUARTER` and `LU_YEAR`
- **Helper tables:** `_Key Measures` and the disconnected `Metric Selection` table
- **Time coverage:** 2010–2012, with monthly and quarterly analysis

The wider Power BI model includes 30 tables, including `ORDER_FACT` and monthly/quarterly summary tables. The reporting pages are centered on `ITEM_CCTR_MNTH_SLS` and the dimensions listed above.

For the model relationships, visual inventory and interaction design, see [Data Model & UX Blueprint](docs/data_model_and_ux.md).

---

## DAX and interaction design

The `_Key Measures` table centralizes the report KPIs:

| Measure | Definition |
|---|---|
| `Revenue` | Sum of `ITEM_CCTR_MNTH_SLS[Revenue]` |
| `Profit` | Sum of `ITEM_CCTR_MNTH_SLS[Profit]` |
| `Total Cost` | Revenue minus Profit |
| `Profit(%)` | Profit divided by Revenue, using `DIVIDE` |
| `Units sold` | Sum of `ITEM_CCTR_MNTH_SLS[Units sold]` |
| `Selected Metric` | `SWITCH` measure controlled by the disconnected `Metric Selection` table |

The dynamic measure uses `SELECTEDVALUE` to read the chosen metric and `SWITCH` to return the corresponding KPI. This lets the Product Performance page reuse the same analytical design for different measures.

The Product Performance page also uses **Monthly view** and **Quarterly View** bookmarks with action buttons to switch the three analytical panels between time grains.

See the [standalone DAX measure library](dax/retail_scorecard_measures.dax) for the measure definitions.

---

## Example business snapshot

The following values are from the **Category Performance** page with **South** selected as the region and **Electronics** selected as the category:

| KPI | Value |
|---|---:|
| Revenue | **$3,741,752.65** |
| Profit | **$653,980.01** |
| Profit margin | **17.48%** |
| Units sold | **12,939** |
| Total cost | **$3,087,772.64** |

In this view, Cameras and Video Equipment contribute **21.04%** and **20.94%** of category revenue respectively. The supplier matrix also shows margin differences across suppliers, including ACS Innovations at **17.67%** and ATF Electronics at **15.97%**.

These are report-view examples, not claims of causal impact or realized business outcomes.


---

## Repository structure

```text
03-retail-executive-scorecard-powerbi/
├── assets/
│   ├── 01_category_performance.webp
│   ├── 02_product_performance.webp
│   ├── 03_management_scorecard.webp
│   └── 04_data_model_schema.webp
├── dax/
│   └── retail_scorecard_measures.dax
├── docs/
│   ├── Retail_Executive_Scorecard_Dashboard.pdf
│   ├── data_model_and_ux.md
│   └── gemini_notebook_upload_pack.md
├── .gitattributes
├── .gitignore
├── README.md
├── requirements.txt
└── streamlit_app.py
```

---

## Project documentation

- [3-page dashboard PDF](docs/Retail_Executive_Scorecard_Dashboard.pdf)
- [Data model, star schema and UX blueprint](docs/data_model_and_ux.md)
- [DAX measures](dax/retail_scorecard_measures.dax)
- [Gemini / NotebookLM upload pack](docs/gemini_notebook_upload_pack.md)

---

## CV / portfolio highlights

- Designed a **three-page Power BI reporting suite** covering category performance, product and regional analysis, and quarterly executive KPIs using a multi-dimensional retail data model.
- Implemented a **dynamic KPI selector** using a disconnected parameter table with `SWITCH` and `SELECTEDVALUE`, alongside monthly/quarterly bookmark navigation.
- Built category and supplier views to compare revenue contribution, profit, margin, units sold and total cost; the Electronics/South report view highlights subcategory concentration and supplier margin variation.

---

## Sharing notes and limitations

- The raw `.pbix` file is excluded from the repository by `.gitignore`. The project documentation and PDF export provide a reviewable representation of the report without publishing the original Power BI file.
- The screenshots in `assets/` are static exports and do not preserve slicer, bookmark or cross-filter interactions. Use the PDF for the complete page exports; use the Power BI report itself for interactive exploration where available.
- The Product Performance and Management Scorecard screenshots show the report states captured in the supplied images. They should be interpreted as examples of the report layout and selected filters.

---

**Author:** Harshad Malgonde  
**Project role:** Group Leader & Lead Power BI Developer