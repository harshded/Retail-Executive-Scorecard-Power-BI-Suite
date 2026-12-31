"""
Retail Executive Scorecard — Interactive Streamlit Replica
Mirrors the 3-page Power BI Analytics Suite (Category Performance, Product Performance,
Management Scorecard) powered by an in-memory 2010-2012 star-schema warehouse and
Python implementations of the DAX _Key Measures library.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page Configuration & Styling
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Retail Executive Scorecard | Analytics Suite",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2rem;
    }
    .pbi-header-bar {
        background: linear-gradient(90deg, #164e87 0%, #1f6bb3 100%);
        color: #ffffff;
        padding: 0.75rem 1.25rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 6px rgba(22, 78, 135, 0.18);
    }
    .pbi-header-bar.amber {
        background: linear-gradient(90deg, #c96a16 0%, #e58b28 100%);
        box-shadow: 0 2px 6px rgba(201, 106, 22, 0.18);
    }
    .pbi-header-bar.slate {
        background: linear-gradient(90deg, #2b3a4a 0%, #445a70 100%);
        box-shadow: 0 2px 6px rgba(43, 58, 74, 0.18);
    }
    .pbi-header-title {
        font-size: 1.2rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: 0.01em;
    }
    .pbi-header-sub {
        font-size: 0.85rem;
        opacity: 0.92;
        margin: 0;
    }
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-top: 4px solid #1f6bb3;
        border-radius: 8px;
        padding: 0.85rem 1rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748b;
        margin-bottom: 0.25rem;
    }
    .kpi-value {
        font-size: 1.45rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
    }
    .kpi-note {
        font-size: 0.74rem;
        color: #64748b;
        margin-top: 0.25rem;
    }
    .panel-title {
        background-color: #164e87;
        color: #ffffff;
        padding: 0.45rem 0.85rem;
        border-radius: 6px 6px 0 0;
        font-weight: 600;
        font-size: 0.95rem;
        margin-bottom: 0.25rem;
    }
    .panel-title.amber {
        background-color: #e0821d;
    }
    .snapshot-banner {
        background-color: #f8fafc;
        border-left: 4px solid #1f6bb3;
        padding: 0.65rem 1rem;
        border-radius: 4px;
        font-size: 0.86rem;
        color: #334155;
        margin-bottom: 0.85rem;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Verified Snapshot Constants (from README.md & Power BI Report Export)
# ---------------------------------------------------------------------------
VERIFIED_SNAPSHOT = {
    "Category": "Electronics",
    "Region": "South",
    "Revenue": 3741752.65,
    "Profit": 653980.01,
    "Profit_Pct": 0.17477906,  # 17.48%
    "Units_Sold": 12939,
    "Total_Cost": 3087772.64,
    "Subcategory_Highlights": {
        "Cameras": 21.04,
        "Video Equipment": 20.94,
    },
    "Supplier_Margins": {
        "ACS Innovations": 17.67,
        "ATF Electronics": 15.97,
    },
}

DAX_MEASURES_TEXT = """// =====================================================================
// Retail Executive Scorecard — Core & Dynamic DAX Measures
// Dedicated Measure Table: _Key Measures
// Disconnected Parameter Table: 'Metric Selection' (Revenue, Profit,
//                               Profit(%), Units sold, Total Cost)
// =====================================================================

Revenue =
SUM ( ITEM_CCTR_MNTH_SLS[Revenue] )

Profit =
SUM ( ITEM_CCTR_MNTH_SLS[Profit] )

Total Cost =
[Revenue] - [Profit]

Profit(%) =
DIVIDE ( [Profit], [Revenue], 0 )

Units sold =
SUM ( ITEM_CCTR_MNTH_SLS[Units sold] )

// Dynamic Metric Switcher driving the 6 stacked area visuals on Page 2
Selected Metric =
SWITCH (
    SELECTEDVALUE ( 'Metric Selection'[Metric], "Revenue" ),
    "Revenue",    [Revenue],
    "Profit",     [Profit],
    "Profit(%)",  [Profit(%)],
    "Units sold", [Units sold],
    "Total Cost", [Total Cost],
    [Revenue]
)"""

METRIC_OPTIONS = ["Revenue", "Profit", "Profit(%)", "Units sold", "Total Cost"]

CATEGORY_COLOR_PALETTE = [
    "#1f6bb3",
    "#0f9d58",
    "#e0821d",
    "#8e24aa",
    "#d81b60",
    "#00897b",
    "#5c6bc0",
]


# ---------------------------------------------------------------------------
# In-Memory Star-Schema Warehouse Builder (2010–2012)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class StarSchemaWarehouse:
    fact_sales: pd.DataFrame          # ITEM_CCTR_MNTH_SLS
    lu_category: pd.DataFrame         # LU_CATEGORY
    lu_subcateg: pd.DataFrame         # LU_SUBCATEG
    lu_supplier: pd.DataFrame         # LU_SUPPLIER
    lu_region: pd.DataFrame           # LU_REGION
    lu_country: pd.DataFrame          # LU_COUNTRY
    lu_month: pd.DataFrame            # LU_MONTH
    lu_quarter: pd.DataFrame          # LU_QUARTER
    lu_year: pd.DataFrame             # LU_YEAR
    metric_selection: pd.DataFrame    # Disconnected 'Metric Selection' table
    semantic_view: pd.DataFrame       # Denormalized star-join view for fast slicing


def _allocate_exact_cents_and_units(
    total_rev: float,
    total_profit: float,
    total_units: int,
    weights: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Split exact dollar/cent totals and integer units across months without drift."""
    w = weights / weights.sum()
    n = len(w)

    rev_cents_total = int(round(total_rev * 100))
    prof_cents_total = int(round(total_profit * 100))

    rev_cents = np.floor(w * rev_cents_total).astype(int)
    rev_cents[-1] += rev_cents_total - int(rev_cents.sum())

    prof_cents = np.floor(w * prof_cents_total).astype(int)
    prof_cents[-1] += prof_cents_total - int(prof_cents.sum())

    units = np.floor(w * total_units).astype(int)
    units[-1] += total_units - int(units.sum())

    # Guarantee no negative buckets on edge adjustments
    if rev_cents[-1] < 0 or prof_cents[-1] < 0 or units[-1] < 0:
        rev_cents = np.full(n, rev_cents_total // n, dtype=int)
        rev_cents[-1] += rev_cents_total - int(rev_cents.sum())
        prof_cents = np.full(n, prof_cents_total // n, dtype=int)
        prof_cents[-1] += prof_cents_total - int(prof_cents.sum())
        units = np.full(n, total_units // n, dtype=int)
        units[-1] += total_units - int(units.sum())

    return rev_cents / 100.0, prof_cents / 100.0, units


@st.cache_data(show_spinner=False)
def build_star_schema() -> StarSchemaWarehouse:
    """
    Build the synthetic 2010-2012 star-schema retail warehouse in memory.
    Matches the exact 9-table reporting schema in docs/data_model_and_ux.md.
    The Electronics + South slice is calibrated to the documented report snapshot;
    all other slices are deterministic synthetic demo records.
    """
    rng = np.random.default_rng(201204)

    # 1. Time dimensions: LU_YEAR, LU_QUARTER, LU_MONTH (2010-2012)
    years = [2010, 2011, 2012]
    lu_year = pd.DataFrame(
        {
            "YEAR_ID": years,
            "Year": years,
            "YearDate": pd.to_datetime([f"{y}-01-01" for y in years]),
        }
    )

    quarter_rows = []
    month_rows = []
    q_id = 1
    m_id = 1
    for y in years:
        for q in range(1, 5):
            q_start_month = (q - 1) * 3 + 1
            quarter_rows.append(
                {
                    "QUARTER_ID": q_id,
                    "YEAR_ID": y,
                    "QuarterNum": q,
                    "QuarterShort": f"Qtr {q}",
                    "QuarterLabel": f"{y} Qtr {q}",
                    "QuarterDate": pd.Timestamp(year=y, month=q_start_month, day=1),
                }
            )
            for m_offset in range(3):
                m_num = q_start_month + m_offset
                dt = pd.Timestamp(year=y, month=m_num, day=1)
                month_rows.append(
                    {
                        "MONTH_ID": m_id,
                        "QUARTER_ID": q_id,
                        "YEAR_ID": y,
                        "MonthNum": m_num,
                        "MonthName": dt.strftime("%B"),
                        "MonthAbbr": dt.strftime("%b"),
                        "YearMonth": dt.strftime("%Y-%m"),
                        "MONTH_DATE": dt,
                    }
                )
                m_id += 1
            q_id += 1

    lu_quarter = pd.DataFrame(quarter_rows)
    lu_month = pd.DataFrame(month_rows)

    # 2. Geography dimensions: LU_COUNTRY, LU_REGION
    lu_country = pd.DataFrame(
        {
            "COUNTRY_ID": [1, 2, 3],
            "Country": ["USA", "Canada", "UK"],
        }
    )
    region_specs = [
        (1, "Central", 1),
        (2, "Mid-Atlantic", 1),
        (3, "Northeast", 1),
        (4, "Northwest", 1),
        (5, "South", 1),
        (6, "Southeast", 1),
        (7, "Southwest", 1),
        (8, "Ontario", 2),
        (9, "Quebec", 2),
        (10, "Western Canada", 2),
        (11, "England", 3),
        (12, "Scotland", 3),
    ]
    lu_region = pd.DataFrame(
        region_specs, columns=["REGION_ID", "Region", "COUNTRY_ID"]
    )

    # 3. Product & Supplier dimensions: LU_CATEGORY, LU_SUBCATEG, LU_SUPPLIER
    lu_category = pd.DataFrame(
        {
            "CATEGORY_ID": [1, 2, 3, 4],
            "CATEGORY_DESC": ["Books", "Electronics", "Movies", "Music"],
        }
    )

    subcat_specs = [
        # Books (1)
        (101, "Art & Architecture", 1),
        (102, "Business", 1),
        (103, "Fiction", 1),
        (104, "History", 1),
        (105, "Literature", 1),
        (106, "Science & Technology", 1),
        # Electronics (2) — exact names from Category Performance screenshot
        (201, "Cameras", 2),
        (202, "Video Equipment", 2),
        (203, "Electronics - Miscellaneous", 2),
        (204, "TV's", 2),
        (205, "Audio Equipment", 2),
        (206, "Computers", 2),
        # Movies (3)
        (301, "Action", 3),
        (302, "Classics", 3),
        (303, "Comedy", 3),
        (304, "Drama", 3),
        (305, "Horror", 3),
        (306, "Sci-Fi", 3),
        # Music (4) — exact names from Product Performance screenshot
        (401, "Alternative", 4),
        (402, "Country", 4),
        (403, "Music - Miscellaneous", 4),
        (404, "Pop", 4),
        (405, "Rock", 4),
        (406, "Soul / R&B", 4),
    ]
    lu_subcateg = pd.DataFrame(
        subcat_specs, columns=["SUBCAT_ID", "SUBCAT_DESC", "CATEGORY_ID"]
    )

    supplier_specs = [
        # Electronics suppliers (including documented ACS Innovations & ATF Electronics)
        (1, "ACS Innovations"),
        (2, "ATF Electronics"),
        (3, "Audiotronics Inc."),
        (4, "Digital Equipment"),
        (5, "OmniVision Corp."),
        (6, "Apex Electronics"),
        (7, "Vanguard Tech"),
        # Books suppliers
        (8, "Global Press"),
        (9, "Northstar Publishing"),
        (10, "Meridian Books"),
        # Movies suppliers
        (11, "SilverScreen Studios"),
        (12, "Paramount Distribution"),
        (13, "CineVault Media"),
        # Music suppliers
        (14, "Horizon Audio"),
        (15, "Harmonic Records"),
        (16, "Pulse Music Group"),
    ]
    lu_supplier = pd.DataFrame(supplier_specs, columns=["SUPPLIER_ID", "Supplier"])
    supplier_name_to_id = dict(zip(lu_supplier["Supplier"], lu_supplier["SUPPLIER_ID"]))
    subcat_name_to_id = dict(zip(lu_subcateg["SUBCAT_DESC"], lu_subcateg["SUBCAT_ID"]))
    region_name_to_id = dict(zip(lu_region["Region"], lu_region["REGION_ID"]))

    # 4. Disconnected Metric Selection helper table
    metric_selection = pd.DataFrame({"Metric": METRIC_OPTIONS})

    # 5. Fact table: ITEM_CCTR_MNTH_SLS
    # Monthly seasonality weights across 36 months (matches steady growth + Q4 lift)
    base_month_curve = np.array(
        [
            0.78, 0.85, 0.88, 0.89, 0.91, 0.92, 0.97, 0.96, 0.99, 1.04, 1.09, 1.18,
            0.89, 0.94, 0.98, 1.00, 1.03, 1.05, 1.10, 1.09, 1.12, 1.16, 1.22, 1.32,
            1.02, 1.07, 1.11, 1.14, 1.17, 1.20, 1.25, 1.24, 1.28, 1.33, 1.39, 1.50,
        ]
    )

    fact_records: List[Dict] = []
    item_seq = 1000

    # --- A. Calibrated Electronics + South Slice (exact match to verified snapshot) ---
    # Sum across all 9 pairs:
    #   Revenue = $3,741,752.65
    #   Profit  = $653,980.01 (17.48%)
    #   Units   = 12,939
    calibrated_elec_south = [
        ("Cameras", "ACS Innovations", 787201.50, 139066.72, 1784),
        ("Video Equipment", "OmniVision Corp.", 783427.50, 141357.01, 1749),
        ("Electronics - Miscellaneous", "ATF Electronics", 242295.00, 38696.01, 335),
        ("Electronics - Miscellaneous", "Apex Electronics", 435171.40, 77840.02, 1624),
        ("TV's", "Vanguard Tech", 615518.31, 105869.15, 2210),
        ("Audio Equipment", "Audiotronics Inc.", 335243.50, 57544.95, 2124),
        ("Audio Equipment", "Vanguard Tech", 242108.93, 41759.67, 1356),
        ("Computers", "Digital Equipment", 98542.50, 16948.33, 1257),
        ("Computers", "Apex Electronics", 202244.01, 34898.15, 500),
    ]
    south_id = region_name_to_id["South"]

    for subcat_name, sup_name, tot_rev, tot_prof, tot_units in calibrated_elec_south:
        item_seq += 1
        sub_id = subcat_name_to_id[subcat_name]
        sup_id = supplier_name_to_id[sup_name]
        jitter = rng.uniform(0.95, 1.05, size=36)
        weights = base_month_curve * jitter
        revs, profs, units = _allocate_exact_cents_and_units(
            tot_rev, tot_prof, tot_units, weights
        )
        for idx in range(36):
            r_val = float(revs[idx])
            p_val = float(profs[idx])
            fact_records.append(
                {
                    "ITEM_ID": item_seq,
                    "MONTH_ID": idx + 1,
                    "CALL_CTR_ID": south_id,
                    "SUBCAT_ID": sub_id,
                    "SUPPLIER_ID": sup_id,
                    "REGION_ID": south_id,
                    "Revenue": r_val,
                    "Profit": p_val,
                    "TotalCost": round(r_val - p_val, 2),
                    "UnitsSold": int(units[idx]),
                }
            )

    # --- B. Synthetic Remaining Warehouse Slices (other regions + Books, Movies, Music) ---
    category_supplier_map = {
        "Electronics": [
            ("Cameras", "ACS Innovations", 1.15, 0.178, 430.0),
            ("Video Equipment", "OmniVision Corp.", 1.12, 0.181, 440.0),
            ("Electronics - Miscellaneous", "ATF Electronics", 0.92, 0.162, 390.0),
            ("TV's", "Vanguard Tech", 0.96, 0.171, 285.0),
            ("Audio Equipment", "Audiotronics Inc.", 0.88, 0.173, 165.0),
            ("Computers", "Digital Equipment", 0.65, 0.170, 175.0),
        ],
        "Books": [
            ("Art & Architecture", "Global Press", 0.72, 0.164, 42.0),
            ("Business", "Northstar Publishing", 1.05, 0.188, 54.0),
            ("Fiction", "Meridian Books", 1.18, 0.155, 28.0),
            ("History", "Global Press", 0.82, 0.169, 36.0),
            ("Literature", "Meridian Books", 0.94, 0.160, 31.0),
            ("Science & Technology", "Northstar Publishing", 1.10, 0.194, 62.0),
        ],
        "Movies": [
            ("Action", "SilverScreen Studios", 1.12, 0.168, 29.0),
            ("Classics", "CineVault Media", 0.75, 0.175, 24.0),
            ("Comedy", "Paramount Distribution", 0.98, 0.161, 26.0),
            ("Drama", "SilverScreen Studios", 1.04, 0.172, 27.0),
            ("Horror", "CineVault Media", 0.68, 0.154, 22.0),
            ("Sci-Fi", "Paramount Distribution", 1.08, 0.182, 31.0),
        ],
        "Music": [
            ("Alternative", "Horizon Audio", 0.88, 0.163, 21.0),
            ("Country", "Harmonic Records", 0.82, 0.158, 19.0),
            ("Music - Miscellaneous", "Pulse Music Group", 0.65, 0.152, 18.0),
            ("Pop", "Pulse Music Group", 1.16, 0.174, 22.0),
            ("Rock", "Horizon Audio", 1.24, 0.179, 24.0),
            ("Soul / R&B", "Harmonic Records", 0.95, 0.168, 20.0),
        ],
    }

    region_scale = {
        "Central": 0.92,
        "Mid-Atlantic": 0.86,
        "Northeast": 1.14,
        "Northwest": 0.78,
        "South": 1.00,
        "Southeast": 0.95,
        "Southwest": 1.03,
        "Ontario": 0.68,
        "Quebec": 0.54,
        "Western Canada": 0.49,
        "England": 0.84,
        "Scotland": 0.42,
    }

    # Slight quarterly margin oscillation matching Page 3 Profit(%) pattern (Q1 higher, Q4 promo dip)
    quarter_margin_adj = {1: 0.018, 2: -0.005, 3: 0.001, 4: -0.019}

    month_quarter_lookup = dict(zip(lu_month["MONTH_ID"], lu_month["QUARTER_ID"]))
    quarter_num_lookup = dict(zip(lu_quarter["QUARTER_ID"], lu_quarter["QuarterNum"]))

    for _, reg_row in lu_region.iterrows():
        reg_id = int(reg_row["REGION_ID"])
        reg_name = reg_row["Region"]
        r_mult = region_scale[reg_name]

        for cat_name, pairs in category_supplier_map.items():
            # Electronics + South already populated with exact calibrated records
            if cat_name == "Electronics" and reg_name == "South":
                continue

            cat_base_monthly = {
                "Electronics": 68_000.0,
                "Books": 34_000.0,
                "Movies": 29_000.0,
                "Music": 25_000.0,
            }[cat_name]

            for subcat_name, sup_name, sub_mult, base_margin, avg_price in pairs:
                item_seq += 1
                sub_id = subcat_name_to_id[subcat_name]
                sup_id = supplier_name_to_id[sup_name]
                noise = rng.uniform(0.92, 1.08, size=36)

                for m_idx in range(36):
                    m_id = m_idx + 1
                    q_num = quarter_num_lookup[month_quarter_lookup[m_id]]
                    rev = round(
                        cat_base_monthly
                        * r_mult
                        * sub_mult
                        * float(base_month_curve[m_idx])
                        * float(noise[m_idx])
                        / len(pairs),
                        2,
                    )
                    margin = max(
                        0.08,
                        base_margin
                        + quarter_margin_adj[q_num]
                        + float(rng.normal(0.0, 0.004)),
                    )
                    prof = round(rev * margin, 2)
                    cost = round(rev - prof, 2)
                    units = max(1, int(round(rev / avg_price)))
                    fact_records.append(
                        {
                            "ITEM_ID": item_seq,
                            "MONTH_ID": m_id,
                            "CALL_CTR_ID": reg_id,
                            "SUBCAT_ID": sub_id,
                            "SUPPLIER_ID": sup_id,
                            "REGION_ID": reg_id,
                            "Revenue": rev,
                            "Profit": prof,
                            "TotalCost": cost,
                            "UnitsSold": units,
                        }
                    )

    fact_sales = pd.DataFrame(fact_records)

    # 6. Pre-joined Semantic Star View for clean analytical slicing
    semantic_view = (
        fact_sales.merge(lu_subcateg, on="SUBCAT_ID", how="left")
        .merge(lu_category, on="CATEGORY_ID", how="left")
        .merge(lu_supplier, on="SUPPLIER_ID", how="left")
        .merge(lu_region, on="REGION_ID", how="left")
        .merge(lu_country, on="COUNTRY_ID", how="left")
        .merge(
            lu_month[
                [
                    "MONTH_ID",
                    "QUARTER_ID",
                    "YEAR_ID",
                    "MonthNum",
                    "MonthName",
                    "MonthAbbr",
                    "YearMonth",
                    "MONTH_DATE",
                ]
            ],
            on="MONTH_ID",
            how="left",
        )
        .merge(
            lu_quarter[["QUARTER_ID", "QuarterNum", "QuarterShort", "QuarterLabel", "QuarterDate"]],
            on="QUARTER_ID",
            how="left",
        )
        .merge(lu_year[["YEAR_ID", "Year"]], on="YEAR_ID", how="left")
    )

    return StarSchemaWarehouse(
        fact_sales=fact_sales,
        lu_category=lu_category,
        lu_subcateg=lu_subcateg,
        lu_supplier=lu_supplier,
        lu_region=lu_region,
        lu_country=lu_country,
        lu_month=lu_month,
        lu_quarter=lu_quarter,
        lu_year=lu_year,
        metric_selection=metric_selection,
        semantic_view=semantic_view,
    )


# ---------------------------------------------------------------------------
# DAX _Key Measures Evaluation Helpers
# ---------------------------------------------------------------------------
def evaluate_key_measures(df: pd.DataFrame) -> Dict[str, float]:
    """Evaluate _Key Measures in the active filter context."""
    if df.empty:
        return {
            "Revenue": 0.0,
            "Profit": 0.0,
            "Total Cost": 0.0,
            "Profit(%)": 0.0,
            "Units sold": 0,
        }
    revenue = float(df["Revenue"].sum())
    profit = float(df["Profit"].sum())
    total_cost = revenue - profit
    profit_pct = (profit / revenue) if revenue != 0 else 0.0
    units_sold = int(df["UnitsSold"].sum())
    return {
        "Revenue": revenue,
        "Profit": profit,
        "Total Cost": total_cost,
        "Profit(%)": profit_pct,
        "Units sold": units_sold,
    }


def aggregate_measures_by(df: pd.DataFrame, group_cols: List[str]) -> pd.DataFrame:
    """Group fact rows and evaluate DAX _Key Measures correctly (ratio of sums)."""
    if df.empty:
        cols = group_cols + ["Revenue", "Profit", "Total Cost", "Profit(%)", "Units sold"]
        return pd.DataFrame(columns=cols)

    grouped = (
        df.groupby(group_cols, as_index=False, sort=False)
        .agg(
            Revenue=("Revenue", "sum"),
            Profit=("Profit", "sum"),
            Units_sold=("UnitsSold", "sum"),
        )
    )
    grouped["Total Cost"] = grouped["Revenue"] - grouped["Profit"]
    grouped["Profit(%)"] = np.where(
        grouped["Revenue"] != 0,
        grouped["Profit"] / grouped["Revenue"],
        0.0,
    )
    grouped = grouped.rename(columns={"Units_sold": "Units sold"})
    return grouped


def format_metric_value(metric_name: str, value: float) -> str:
    if metric_name in {"Revenue", "Profit", "Total Cost"}:
        return f"${value:,.2f}"
    if metric_name == "Profit(%)":
        return f"{value * 100:.2f}%"
    if metric_name == "Units sold":
        return f"{int(round(value)):,}"
    return f"{value:,.2f}"


def metric_axis_format(metric_name: str) -> Tuple[str, str]:
    """Return (tickformat, hoverformat) for Plotly axes."""
    if metric_name in {"Revenue", "Profit", "Total Cost"}:
        return "$,.0f", "$,.2f"
    if metric_name == "Profit(%)":
        return ".1%", ".2%"
    return ",.0f", ",.0f"


# ---------------------------------------------------------------------------
# UI Rendering Components
# ---------------------------------------------------------------------------
def render_kpi_cards(measures: Dict[str, float], context_label: str) -> None:
    cols = st.columns(5)
    cards = [
        ("Revenue", format_metric_value("Revenue", measures["Revenue"]), "SUM(Revenue)"),
        ("Profit", format_metric_value("Profit", measures["Profit"]), "SUM(Profit)"),
        ("Profit (%)", format_metric_value("Profit(%)", measures["Profit(%)"]), "DIVIDE([Profit], [Revenue])"),
        ("Units Sold", format_metric_value("Units sold", measures["Units sold"]), "SUM(Units sold)"),
        ("Total Cost", format_metric_value("Total Cost", measures["Total Cost"]), "[Revenue] - [Profit]"),
    ]
    for col, (label, val_str, dax_hint) in zip(cols, cards):
        with col:
            st.markdown(
                f"""
                <div class="kpi-card">
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{val_str}</div>
                    <div class="kpi-note">{dax_hint} · {context_label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_page_1_category_performance(warehouse: StarSchemaWarehouse) -> None:
    st.markdown(
        """
        <div class="pbi-header-bar">
            <div>
                <p class="pbi-header-title">Category Performance Dashboard</p>
                <p class="pbi-header-sub">Page 1 of 3 · Subcategory contribution, monthly trend & supplier margin matrices</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "What this view shows: Filter by product category and region to see which subcategories drive revenue, how monthly sales and profit trend, and which suppliers deliver the highest margins."
    )

    df = warehouse.semantic_view
    categories = sorted(warehouse.lu_category["CATEGORY_DESC"].tolist())
    regions = sorted(warehouse.lu_region["Region"].tolist())

    f_col1, f_col2, f_col3 = st.columns([2, 2, 3])
    with f_col1:
        selected_category = st.selectbox(
            "Select Category :",
            options=["All Categories"] + categories,
            index=categories.index("Electronics") + 1,
            key="p1_category",
        )
    with f_col2:
        selected_region = st.selectbox(
            "Select Region :",
            options=["All Regions"] + regions,
            index=regions.index("South") + 1,
            key="p1_region",
        )
    with f_col3:
        is_verified_slice = (
            selected_category == "Electronics" and selected_region == "South"
        )
        badge_text = (
            "Calibrated to Verified Report Snapshot (Electronics / South, 2010–2012)."
            if is_verified_slice
            else "Interactive Synthetic Demo Slice (2010–2012 star-schema warehouse)."
        )
        st.markdown(
            f'<div class="snapshot-banner">{badge_text}</div>',
            unsafe_allow_html=True,
        )

    filtered = df.copy()
    if selected_category != "All Categories":
        filtered = filtered[filtered["CATEGORY_DESC"] == selected_category]
    if selected_region != "All Regions":
        filtered = filtered[filtered["Region"] == selected_region]

    kpis = evaluate_key_measures(filtered)
    render_kpi_cards(kpis, f"{selected_category} · {selected_region}")
    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)

    # Row 1: Revenue Contribution by Subcategory | Monthly Revenue Trends
    c_left, c_right = st.columns(2)

    with c_left:
        st.markdown(
            '<div class="panel-title">Revenue Contribution by Subcategory</div>',
            unsafe_allow_html=True,
        )
        sub_agg = aggregate_measures_by(filtered, ["SUBCAT_DESC"])
        total_rev = sub_agg["Revenue"].sum()
        sub_agg["Contribution"] = np.where(
            total_rev > 0, sub_agg["Revenue"] / total_rev, 0.0
        )
        sub_agg = sub_agg.sort_values("Contribution", ascending=True)
        sub_agg["Label"] = sub_agg["Contribution"].map(lambda x: f"{x * 100:.2f}%")

        fig_bar = px.bar(
            sub_agg,
            x="Contribution",
            y="SUBCAT_DESC",
            orientation="h",
            text="Label",
            color_discrete_sequence=["#0f7be8"],
            custom_data=["Revenue", "Profit", "Profit(%)", "Units sold"],
        )
        fig_bar.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Share: %{x:.2%}<br>"
                "Revenue: $%{customdata[0]:,.2f}<br>"
                "Profit: $%{customdata[1]:,.2f}<br>"
                "Profit (%): %{customdata[2]:.2%}<br>"
                "Units sold: %{customdata[3]:,}<extra></extra>"
            ),
        )
        fig_bar.update_layout(
            height=340,
            margin=dict(l=10, r=55, t=16, b=10),
            xaxis=dict(
                title="",
                tickformat=".0%",
                range=[0, max(0.28, float(sub_agg["Contribution"].max()) * 1.18) if not sub_agg.empty else 0.3],
                showgrid=True,
                gridcolor="#eef2f6",
            ),
            yaxis=dict(title=""),
            plot_bgcolor="#ffffff",
            paper_bgcolor="#ffffff",
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with c_right:
        st.markdown(
            '<div class="panel-title">Monthly Revenue & Profit Trends</div>',
            unsafe_allow_html=True,
        )
        # Aggregate across calendar month (Jan..Dec) to mirror Page 1 seasonal area chart
        month_agg = aggregate_measures_by(filtered, ["MonthNum", "MonthName"])
        month_agg = month_agg.sort_values("MonthNum")

        fig_area = go.Figure()
        fig_area.add_trace(
            go.Scatter(
                x=month_agg["MonthName"],
                y=month_agg["Revenue"],
                name="Revenue",
                mode="lines+markers",
                line=dict(color="#1f8ef1", width=2.5),
                fill="tozeroy",
                fillcolor="rgba(31, 142, 241, 0.28)",
                hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.2f}<extra></extra>",
            )
        )
        fig_area.add_trace(
            go.Scatter(
                x=month_agg["MonthName"],
                y=month_agg["Profit"],
                name="Profit",
                mode="lines+markers",
                line=dict(color="#12239e", width=2.5),
                fill="tozeroy",
                fillcolor="rgba(18, 35, 158, 0.30)",
                hovertemplate="<b>%{x}</b><br>Profit: $%{y:,.2f}<extra></extra>",
            )
        )
        fig_area.update_layout(
            height=340,
            margin=dict(l=10, r=15, t=16, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0.0),
            xaxis=dict(title="", tickangle=-30),
            yaxis=dict(title="", tickformat="$,.0f", gridcolor="#eef2f6"),
            plot_bgcolor="#ffffff",
            paper_bgcolor="#ffffff",
            hovermode="x unified",
        )
        st.plotly_chart(fig_area, use_container_width=True)

    # Row 2: Subcategory Performance | Supplier Analysis Matrices
    t_left, t_right = st.columns(2)

    def _format_matrix_df(tbl: pd.DataFrame, dim_col: str, dim_label: str) -> pd.DataFrame:
        ordered = tbl.sort_values("Profit", ascending=False).copy()
        ordered["Profit (%)"] = ordered["Profit(%)"] * 100.0
        out = ordered[
            [dim_col, "Revenue", "Profit", "Profit (%)", "Units sold", "Total Cost"]
        ].rename(columns={dim_col: dim_label})
        total_row = pd.DataFrame(
            [
                {
                    dim_label: "Total",
                    "Revenue": kpis["Revenue"],
                    "Profit": kpis["Profit"],
                    "Profit (%)": kpis["Profit(%)"] * 100.0,
                    "Units sold": kpis["Units sold"],
                    "Total Cost": kpis["Total Cost"],
                }
            ]
        )
        return pd.concat([out, total_row], ignore_index=True)

    col_cfg = {
        "Revenue": st.column_config.NumberColumn(format="$%,.2f"),
        "Profit": st.column_config.NumberColumn(format="$%,.2f"),
        "Profit (%)": st.column_config.NumberColumn(format="%.2f%%"),
        "Units sold": st.column_config.NumberColumn(format="%d"),
        "Total Cost": st.column_config.NumberColumn(format="$%,.2f"),
    }

    with t_left:
        st.markdown(
            '<div class="panel-title">Subcategory Performance</div>',
            unsafe_allow_html=True,
        )
        sub_table = _format_matrix_df(
            aggregate_measures_by(filtered, ["SUBCAT_DESC"]),
            "SUBCAT_DESC",
            "Subcategory",
        )
        st.dataframe(
            sub_table,
            hide_index=True,
            use_container_width=True,
            column_config=col_cfg,
        )

    with t_right:
        st.markdown(
            '<div class="panel-title">Supplier Analysis</div>',
            unsafe_allow_html=True,
        )
        sup_table = _format_matrix_df(
            aggregate_measures_by(filtered, ["Supplier"]),
            "Supplier",
            "Supplier",
        )
        st.dataframe(
            sup_table,
            hide_index=True,
            use_container_width=True,
            column_config=col_cfg,
        )


def render_page_2_product_performance(warehouse: StarSchemaWarehouse) -> None:
    st.markdown(
        """
        <div class="pbi-header-bar amber">
            <div>
                <p class="pbi-header-title">Product Performance</p>
                <p class="pbi-header-sub">Page 2 of 3 · Disconnected Metric Selection switcher + Monthly / Quarterly bookmark toggle</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "What this view shows: Switch dynamically between Revenue, Profit, Margin %, Units Sold, and Total Cost—and toggle Monthly vs. Quarterly granularity—using a single DAX parameter pattern."
    )

    df = warehouse.semantic_view
    countries = sorted(warehouse.lu_country["Country"].tolist())
    categories = sorted(warehouse.lu_category["CATEGORY_DESC"].tolist())

    # Top Power BI slicer bar: Country | Category | Metric Selection | Bookmark Toggle
    s1, s2, s3, s4 = st.columns([1.4, 1.4, 1.6, 1.6])
    with s1:
        selected_country = st.selectbox(
            "Country",
            options=countries,
            index=countries.index("USA"),
            key="p2_country",
        )
    with s2:
        selected_category = st.selectbox(
            "Category",
            options=categories,
            index=categories.index("Books"),
            key="p2_category",
        )
    with s3:
        selected_metric = st.selectbox(
            "Metric Selection (Selected Metric)",
            options=METRIC_OPTIONS,
            index=0,
            key="p2_metric",
        )
    with s4:
        time_grain = st.radio(
            "Time Grain Bookmark",
            options=["Monthly", "Quarterly"],
            horizontal=True,
            key="p2_grain",
        )

    # Filter base slice by Country & Category
    base_df = df[
        (df["Country"] == selected_country) & (df["CATEGORY_DESC"] == selected_category)
    ].copy()

    avail_subcats = sorted(base_df["SUBCAT_DESC"].unique().tolist())
    avail_regions = sorted(base_df["Region"].unique().tolist())

    # Subcategory & Region multi-select filters (mirroring Page 2 checkboxes)
    f_sub, f_reg = st.columns(2)
    with f_sub:
        selected_subcats = st.multiselect(
            "Subcategory Filter",
            options=avail_subcats,
            default=avail_subcats,
            key=f"p2_subcats_{selected_category}",
        )
    with f_reg:
        selected_regions = st.multiselect(
            "Region Filter",
            options=avail_regions,
            default=avail_regions,
            key=f"p2_regions_{selected_country}",
        )

    if not selected_subcats:
        selected_subcats = avail_subcats
    if not selected_regions:
        selected_regions = avail_regions

    filtered = base_df[
        (base_df["SUBCAT_DESC"].isin(selected_subcats))
        & (base_df["Region"].isin(selected_regions))
    ]

    if filtered.empty:
        st.warning("No records match the current filter selection.")
        return

    tick_fmt, hover_fmt = metric_axis_format(selected_metric)

    # Time axis columns depending on Monthly vs Quarterly bookmark
    if time_grain == "Monthly":
        time_cols = ["MONTH_DATE", "YearMonth"]
        sort_col = "MONTH_DATE"
        x_col = "MONTH_DATE"
        x_title = "Month (2010–2012)"
    else:
        time_cols = ["QuarterDate", "QuarterLabel"]
        sort_col = "QuarterDate"
        x_col = "QuarterLabel"
        x_title = "Year & Quarter"

    # Row 1: Panel 1 (Overall Metric Performance) + Panel 2 (Product / Subcategory Breakdown)
    p1_col, p2_col = st.columns(2)

    with p1_col:
        st.markdown(
            f'<div class="panel-title amber">{selected_metric} Performance ({time_grain})</div>',
            unsafe_allow_html=True,
        )
        overall_ts = aggregate_measures_by(filtered, time_cols).sort_values(sort_col)
        fig_p1 = px.area(
            overall_ts,
            x=x_col,
            y=selected_metric,
            markers=True,
            color_discrete_sequence=["#1f6bb3"],
        )
        fig_p1.update_traces(
            hovertemplate=f"<b>%{{x}}</b><br>{selected_metric}: %{{y:{hover_fmt}}}<extra></extra>"
        )
        fig_p1.update_layout(
            height=330,
            margin=dict(l=10, r=15, t=14, b=10),
            xaxis=dict(title=x_title, tickangle=-30 if time_grain == "Quarterly" else 0),
            yaxis=dict(title=selected_metric, tickformat=tick_fmt, gridcolor="#eef2f6"),
            plot_bgcolor="#ffffff",
            paper_bgcolor="#ffffff",
        )
        st.plotly_chart(fig_p1, use_container_width=True)

    with p2_col:
        st.markdown(
            f'<div class="panel-title amber">Product {selected_metric} by Subcategory ({time_grain})</div>',
            unsafe_allow_html=True,
        )
        sub_ts = aggregate_measures_by(
            filtered, time_cols + ["SUBCAT_DESC"]
        ).sort_values(sort_col)

        # Profit(%) is a ratio, so plot multi-line rather than stacked area for ratio accuracy
        if selected_metric == "Profit(%)":
            fig_p2 = px.line(
                sub_ts,
                x=x_col,
                y=selected_metric,
                color="SUBCAT_DESC",
                markers=True,
                color_discrete_sequence=CATEGORY_COLOR_PALETTE,
            )
        else:
            fig_p2 = px.area(
                sub_ts,
                x=x_col,
                y=selected_metric,
                color="SUBCAT_DESC",
                markers=True,
                color_discrete_sequence=CATEGORY_COLOR_PALETTE,
            )
        fig_p2.update_traces(
            hovertemplate=f"<b>%{{x}}</b><br>{selected_metric}: %{{y:{hover_fmt}}}<extra></extra>"
        )
        fig_p2.update_layout(
            height=330,
            margin=dict(l=10, r=15, t=14, b=10),
            legend=dict(title="", orientation="h", yanchor="top", y=-0.22, x=0.0),
            xaxis=dict(title=x_title, tickangle=-30 if time_grain == "Quarterly" else 0),
            yaxis=dict(title=selected_metric, tickformat=tick_fmt, gridcolor="#eef2f6"),
            plot_bgcolor="#ffffff",
            paper_bgcolor="#ffffff",
        )
        st.plotly_chart(fig_p2, use_container_width=True)

    # Row 2: Panel 3 (Regional Metric Performance)
    st.markdown(
        f'<div class="panel-title amber">Regional {selected_metric} Performance ({time_grain})</div>',
        unsafe_allow_html=True,
    )
    reg_ts = aggregate_measures_by(filtered, time_cols + ["Region"]).sort_values(sort_col)

    if selected_metric == "Profit(%)":
        fig_p3 = px.line(
            reg_ts,
            x=x_col,
            y=selected_metric,
            color="Region",
            markers=True,
            color_discrete_sequence=CATEGORY_COLOR_PALETTE,
        )
    else:
        fig_p3 = px.area(
            reg_ts,
            x=x_col,
            y=selected_metric,
            color="Region",
            markers=True,
            color_discrete_sequence=CATEGORY_COLOR_PALETTE,
        )
    fig_p3.update_traces(
        hovertemplate=f"<b>%{{x}}</b><br>{selected_metric}: %{{y:{hover_fmt}}}<extra></extra>"
    )
    fig_p3.update_layout(
        height=340,
        margin=dict(l=10, r=15, t=14, b=10),
        legend=dict(title="", orientation="h", yanchor="top", y=-0.20, x=0.0),
        xaxis=dict(title=x_title, tickangle=-25 if time_grain == "Quarterly" else 0),
        yaxis=dict(title=selected_metric, tickformat=tick_fmt, gridcolor="#eef2f6"),
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
    )
    st.plotly_chart(fig_p3, use_container_width=True)


def render_page_3_management_scorecard(warehouse: StarSchemaWarehouse) -> None:
    st.markdown(
        """
        <div class="pbi-header-bar slate">
            <div>
                <p class="pbi-header-title">Management Scorecard - Quarterly Trend</p>
                <p class="pbi-header-sub">Page 3 of 3 · Multi-year executive quarterly performance across 2010–2012</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "What this view shows: Tracks multi-year quarterly Revenue, Profit, Profit Margin %, and Units Sold side by side so leadership can spot seasonal peaks and margin dips across 2010–2012."
    )

    years = sorted(warehouse.lu_year["Year"].tolist())
    selected_years = st.multiselect(
        "Year Selector (advancedSlicerVisual)",
        options=years,
        default=years,
        key="p3_years",
    )
    if not selected_years:
        st.info("Select at least one year (2010–2012) to view the Management Scorecard.")
        return

    df = warehouse.semantic_view[warehouse.semantic_view["Year"].isin(selected_years)]
    q_agg = aggregate_measures_by(
        df, ["YEAR_ID", "QuarterNum", "QuarterDate", "QuarterLabel"]
    ).sort_values("QuarterDate")

    # 4-panel quarterly trend grid
    r1_c1, r1_c2 = st.columns(2)
    r2_c1, r2_c2 = st.columns(2)

    panels = [
        (r1_c1, "Revenue by Year and Quarter", "Revenue", "#1f8ef1"),
        (r1_c2, "Profit by Year and Quarter", "Profit", "#1f8ef1"),
        (r2_c1, "Profit (%) by Year and Quarter", "Profit(%)", "#1f8ef1"),
        (r2_c2, "Units sold by Year and Quarter", "Units sold", "#1f8ef1"),
    ]

    for container, title, metric_col, line_color in panels:
        tick_fmt, hover_fmt = metric_axis_format(metric_col)
        with container:
            st.markdown(f'<div class="panel-title">{title}</div>', unsafe_allow_html=True)
            fig = px.line(
                q_agg,
                x="QuarterLabel",
                y=metric_col,
                markers=True,
                color_discrete_sequence=[line_color],
            )
            fig.update_traces(
                line=dict(width=2.8),
                marker=dict(size=7),
                hovertemplate=f"<b>%{{x}}</b><br>{metric_col}: %{{y:{hover_fmt}}}<extra></extra>",
            )
            fig.update_layout(
                height=290,
                margin=dict(l=10, r=15, t=12, b=10),
                xaxis=dict(title="Quarter", tickangle=-30),
                yaxis=dict(title=metric_col, tickformat=tick_fmt, gridcolor="#eef2f6"),
                plot_bgcolor="#ffffff",
                paper_bgcolor="#ffffff",
            )
            st.plotly_chart(fig, use_container_width=True)

    # Executive Summary Table (Annual + Grand Total)
    st.markdown(
        '<div class="panel-title">Executive Summary by Year</div>',
        unsafe_allow_html=True,
    )
    annual_agg = aggregate_measures_by(df, ["Year"]).sort_values("Year")
    annual_agg["YoY Revenue Growth"] = annual_agg["Revenue"].pct_change() * 100.0
    annual_agg["Profit (%)"] = annual_agg["Profit(%)"] * 100.0
    annual_agg["Year"] = annual_agg["Year"].astype(str)

    overall = evaluate_key_measures(df)
    total_row = pd.DataFrame(
        [
            {
                "Year": "Total (Selected)",
                "Revenue": overall["Revenue"],
                "Profit": overall["Profit"],
                "Profit (%)": overall["Profit(%)"] * 100.0,
                "Units sold": overall["Units sold"],
                "Total Cost": overall["Total Cost"],
                "YoY Revenue Growth": np.nan,
            }
        ]
    )
    exec_table = pd.concat(
        [
            annual_agg[
                [
                    "Year",
                    "Revenue",
                    "Profit",
                    "Profit (%)",
                    "Units sold",
                    "Total Cost",
                    "YoY Revenue Growth",
                ]
            ],
            total_row,
        ],
        ignore_index=True,
    )

    st.dataframe(
        exec_table,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(format="$%,.2f"),
            "Profit": st.column_config.NumberColumn(format="$%,.2f"),
            "Profit (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "Units sold": st.column_config.NumberColumn(format="%d"),
            "Total Cost": st.column_config.NumberColumn(format="$%,.2f"),
            "YoY Revenue Growth": st.column_config.NumberColumn(format="%.2f%%"),
        },
    )


def render_page_4_schema_and_dax(warehouse: StarSchemaWarehouse) -> None:
    st.markdown(
        """
        <div class="pbi-header-bar">
            <div>
                <p class="pbi-header-title">Star Schema & DAX Reference</p>
                <p class="pbi-header-sub">Verified Electronics / South report snapshot · 9-table reporting star schema · _Key Measures DAX</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "What this view shows: Documents the verified Power BI Electronics / South snapshot, the 9-table star schema connecting facts to lookup dimensions, and the exact DAX measure definitions."
    )

    col_snap, col_schema = st.columns([1.05, 1.25])

    with col_snap:
        st.subheader("Verified Report Snapshot (Electronics / South)")
        st.caption(
            "Documented values from the Power BI Category Performance report view (`README.md`). "
            "In this demo app, the `Electronics + South` slice is calibrated to match these exact figures."
        )
        snap_df = pd.DataFrame(
            [
                {"KPI": "Revenue", "Verified Value": "$3,741,752.65"},
                {"KPI": "Profit", "Verified Value": "$653,980.01"},
                {"KPI": "Profit Margin (Profit %)", "Verified Value": "17.48%"},
                {"KPI": "Units Sold", "Verified Value": "12,939"},
                {"KPI": "Total Cost", "Verified Value": "$3,087,772.64"},
                {"KPI": "Top Subcategory: Cameras", "Verified Value": "21.04% of Revenue"},
                {"KPI": "2nd Subcategory: Video Equipment", "Verified Value": "20.94% of Revenue"},
                {"KPI": "Supplier Margin: ACS Innovations", "Verified Value": "17.67%"},
                {"KPI": "Supplier Margin: ATF Electronics", "Verified Value": "15.97%"},
            ]
        )
        st.dataframe(snap_df, hide_index=True, use_container_width=True)

    with col_schema:
        st.subheader("In-Memory Star Schema Inventory")
        st.caption(
            "Mirrors `ITEM_CCTR_MNTH_SLS` + 8 lookup dimensions + disconnected `Metric Selection` helper."
        )
        schema_rows = [
            ("ITEM_CCTR_MNTH_SLS", "Fact", len(warehouse.fact_sales), "ITEM_ID, MONTH_ID, CALL_CTR_ID, Revenue, Profit, TotalCost, UnitsSold"),
            ("LU_CATEGORY", "Dimension", len(warehouse.lu_category), "CATEGORY_ID, CATEGORY_DESC"),
            ("LU_SUBCATEG", "Dimension", len(warehouse.lu_subcateg), "SUBCAT_ID, SUBCAT_DESC, CATEGORY_ID"),
            ("LU_SUPPLIER", "Dimension", len(warehouse.lu_supplier), "SUPPLIER_ID, Supplier"),
            ("LU_COUNTRY", "Dimension", len(warehouse.lu_country), "COUNTRY_ID, Country"),
            ("LU_REGION", "Dimension", len(warehouse.lu_region), "REGION_ID, Region, COUNTRY_ID"),
            ("LU_YEAR", "Dimension", len(warehouse.lu_year), "YEAR_ID, Year, YearDate"),
            ("LU_QUARTER", "Dimension", len(warehouse.lu_quarter), "QUARTER_ID, YEAR_ID, QuarterLabel"),
            ("LU_MONTH", "Dimension", len(warehouse.lu_month), "MONTH_ID, QUARTER_ID, MONTH_DATE"),
            ("Metric Selection", "Disconnected Parameter", len(warehouse.metric_selection), "Metric (drives Page 2 Selected Metric)"),
        ]
        schema_df = pd.DataFrame(
            schema_rows, columns=["Table", "Role", "Rows", "Key Columns"]
        )
        st.dataframe(schema_df, hide_index=True, use_container_width=True)

    st.subheader("DAX Measure Library (`dax/retail_scorecard_measures.dax`)")
    st.code(DAX_MEASURES_TEXT, language="dax")


def render_sidebar(warehouse: StarSchemaWarehouse) -> None:
    with st.sidebar:
        st.markdown("### Retail Executive Scorecard")
        st.caption(
            "Interactive Streamlit replica of the 3-page Power BI suite "
            "(Harshad Malgonde · MBA Business Analytics)."
        )

        with st.expander("Verified Snapshot (Electronics / South)", expanded=True):
            st.markdown(
                f"""
                - **Revenue:** `${VERIFIED_SNAPSHOT['Revenue']:,.2f}`
                - **Profit:** `${VERIFIED_SNAPSHOT['Profit']:,.2f}`
                - **Profit (%):** `{VERIFIED_SNAPSHOT['Profit_Pct'] * 100:.2f}%`
                - **Units sold:** `{VERIFIED_SNAPSHOT['Units_Sold']:,}`
                - **Total cost:** `${VERIFIED_SNAPSHOT['Total_Cost']:,.2f}`
                - **Subcategories:** Cameras `21.04%`, Video Equipment `20.94%`
                - **Suppliers:** ACS Innovations `17.67%`, ATF Electronics `15.97%`
                """
            )

        with st.expander("DAX `_Key Measures` Quick Ref", expanded=False):
            st.code(DAX_MEASURES_TEXT, language="dax")

        st.markdown("---")
        st.info(
            f"**Demo Warehouse Scope:** 2010–2012 · "
            f"{len(warehouse.fact_sales):,} synthetic monthly fact rows across "
            f"{len(warehouse.lu_category)} categories & {len(warehouse.lu_region)} regions.\n\n"
            "Only `Electronics / South` totals are calibrated to the verified Power BI report snapshot; "
            "all other slices are synthetic demo data."
        )


# ---------------------------------------------------------------------------
# Main App Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    warehouse = build_star_schema()
    render_sidebar(warehouse)

    with st.expander("Quick Guide: How to Use This Scorecard & Key BI Concepts", expanded=False):
        st.markdown(
            """
            **How to explore the 3-page Retail Scorecard:**
            - **Tab 1 (Category Performance):** Filter by Category and Region to compare subcategory revenue share, monthly trends, and supplier profit margins. *(Electronics + South matches the verified Power BI snapshot exactly.)*
            - **Tab 2 (Product Performance):** Pick any KPI (`Revenue`, `Profit`, `Profit(%)`, `Units sold`, `Total Cost`) and toggle between **Monthly** and **Quarterly** views—mirroring Power BI's `Selected Metric` DAX switcher and bookmarks.
            - **Tab 3 (Management Scorecard):** Review 3-year quarterly trends (`2010–2012`) across Revenue, Profit, Margin %, and Units Sold.
            - **Tab 4 (Star Schema & DAX):** Inspect the 9-table star schema and exact DAX `_Key Measures` code.

            **Key BI concepts in plain English:**
            - **Star Schema:** Links one central sales table (*Fact*) to clean lookup tables (*Dimensions* like Category, Supplier, Region, Calendar) for fast, accurate filtering.
            - **Dynamic KPI Switcher (`SWITCH` + `SELECTEDVALUE`):** Lets one report page display 5 different KPIs on demand without duplicating charts.
            """
        )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "1. Category Performance",
            "2. Product Performance",
            "3. Management Scorecard",
            "4. Star Schema & DAX",
        ]
    )

    with tab1:
        render_page_1_category_performance(warehouse)
    with tab2:
        render_page_2_product_performance(warehouse)
    with tab3:
        render_page_3_management_scorecard(warehouse)
    with tab4:
        render_page_4_schema_and_dax(warehouse)


if __name__ == "__main__":
    main()
