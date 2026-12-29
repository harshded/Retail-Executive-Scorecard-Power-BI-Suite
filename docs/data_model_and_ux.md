# Data Model, Star Schema & Interactive UX Blueprint

## 1. Enterprise Retail Star-Schema Architecture

The Power BI model sits on a multi-fact retail data warehouse (30 model tables including `ORDER_FACT` and monthly/quarterly summary tables) centered for dashboard reporting on **`ITEM_CCTR_MNTH_SLS`** joined to 8 lookup dimensions plus two modeling helper tables:

```mermaid
erDiagram
    ITEM_CCTR_MNTH_SLS {
        int ITEM_ID
        int MONTH_ID
        int CALL_CTR_ID
        decimal Revenue
        decimal Profit
        decimal TotalCost
        int UnitsSold
    }
    LU_CATEGORY {
        int CATEGORY_ID
        string CATEGORY_DESC
    }
    LU_SUBCATEG {
        int SUBCAT_ID
        string SUBCAT_DESC
    }
    LU_SUPPLIER {
        int SUPPLIER_ID
        string Supplier
    }
    LU_REGION {
        int REGION_ID
        string Region
    }
    LU_COUNTRY {
        int COUNTRY_ID
        string Country
    }
    LU_MONTH {
        int MONTH_ID
        date MONTH_DATE
    }
    LU_QUARTER {
        int QUARTER_ID
        date QuarterDate
    }
    LU_YEAR {
        int YEAR_ID
        date YearDate
    }

    LU_CATEGORY ||--o{ LU_SUBCATEG : "Category -> Subcategory"
    LU_SUBCATEG ||--o{ ITEM_CCTR_MNTH_SLS : "filters"
    LU_SUPPLIER ||--o{ ITEM_CCTR_MNTH_SLS : "filters"
    LU_COUNTRY ||--o{ LU_REGION : "Country -> Region"
    LU_REGION ||--o{ ITEM_CCTR_MNTH_SLS : "filters"
    LU_YEAR ||--o{ LU_QUARTER : "Year -> Quarter"
    LU_QUARTER ||--o{ LU_MONTH : "Quarter -> Month"
    LU_MONTH ||--o{ ITEM_CCTR_MNTH_SLS : "filters"
```

- **`_Key Measures`:** Dedicated measure container holding `Revenue`, `Profit`, `Profit(%)`, `Total Cost`, `Units sold`, and `Selected Metric`.
- **`Metric Selection`:** Disconnected parameter table enabling dynamic metric switching across all Page 2 charts without duplicating visuals.

---

## 2. 3-Page Visual & Bookmark Map (Verified from `Report/Layout`)

| Page | Visuals | Visual Types | Interactive Controls |
|---|---:|---|---|
| **1. Category Performance** | 7 | 2 matrices (`Subcategory Performance`, `Supplier Analysis`), 1 area chart (`Monthly Revenue Trends`), 1 bar chart (`Revenue Contribution by Subcategory`), 2 slicers (`Region`, `Category`), 1 header | Cross-filtering by Region & Category |
| **2. Product Performance** | 45 | 6 stacked area charts (3 Monthly + 3 Quarterly), 5 slicers (`Country`, `Category`, `Metric`, `Subcategory`, `Region`), 6 bookmark `actionButton` controls, 15 styling shapes, 13 textboxes | **2 Bookmarks (`Monthly view` ↔ `Quarterly View`)** + dynamic `Selected Metric` switcher |
| **3. Management Scorecard** | 6 | 4 quarterly trend line charts (`Revenue`, `Profit`, `Profit(%)`, `Units sold` across 2010–2012), 1 `advancedSlicerVisual` (`Year`), 1 header | Multi-year quarterly executive comparison |

---

## 3. Quick 2-Minute Visual Polish Checklist (Before Re-Exporting PNGs)
1. **Page 3 (`Management Scorecard`):** Widen the bottom-left chart title box so `"Profit(%) by Year and Quar"` displays cleanly as `"Profit (%) by Year and Quarter"`.
2. **Page 2 (`Product Performance`):** Switch monthly x-axis labels to continuous/abbreviated (`Jan`, `Feb`, ...) so month names do not wrap vertically.
3. **Export Clean Assets:** In Power BI Desktop, save `powerbi/Retail_Executive_Scorecard.pbit` (`File → Export → Power BI template`) and capture 3 PNGs into `assets/` (`01_category_performance.png`, `02_product_performance.png`, `03_management_scorecard.png`).
