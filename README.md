# U.S. Hospital Bed Capacity & Shortage Risk (dbt + Snowflake + Power BI + Streamlit)

An end-to-end, **zero-cost Proof of Concept (PoC)** Analytics Engineering portfolio project modeling U.S. Hospital Referral Region (HRR) bed capacity and 6/12/18-month COVID-19 demand projections using a **Medallion Architecture** (`staging` -> `intermediate` -> `marts`).

> **Scope Note:** The dbt + Snowflake SQL models (`dbt/hospital_capacity/`) serve as the reference warehouse design without requiring paid cloud credentials or active Snowflake trial accounts. All runnable mart outputs, automated refreshes, and dashboards execute locally/freely via Python, GitHub Actions, Power BI Desktop, and Streamlit.

## Project Overview (STAR)
- **Situation:** Public HRR scorecard data arrives in a wide, unnormalized format (306 rows, 36 columns including a footnote row, comma-formatted numbers, `%` strings, and side-by-side 6/12/18-month projections).
- **Task:** Build a lean, zero-cost Analytics Engineering PoC that cleans, normalizes, validates, and serves decision-ready hospital capacity metrics without incurring cloud billing risk.
- **Action:**
  - Designed a **dbt medallion pipeline** (`staging` -> `intermediate` -> `marts`) with explicit column aliases, a custom `accepted_range` macro, and schema tests (`unique`, `not_null`, `relationships`, `accepted_values`).
  - Mirrored the transformation logic locally in `scripts/build_marts.py` to generate clean Gold mart CSVs aligned with the dbt schema (including `city` and `Unknown` null-handling).
  - Added **Automated Mart Refresh (GitHub Actions)** in `.github/workflows/build_marts.yml` to regenerate mart CSVs and run row-count/schema assertions on raw data or script updates and on a weekly cron schedule.
  - Built two interactive BI interfaces (**Power BI Desktop** & **Streamlit + Plotly**) with single-select Horizon/Bed Type filters to prevent double counting across scenarios.
- **Result:** Delivered 4 validated mart tables covering **305 U.S. HRRs** (1,830 normalized projection rows, 1,457 deficit projections, and 306 state-level rollups) highlighting severe bottlenecks across General and ICU capacity.

## Architecture & Risk Tiering
- **Raw (`data/raw/hrr_scorecard.csv`):** 306 rows, 36 columns (305 HRRs + 1 footnote row).
- **Silver (`staging` / `intermediate`):**
  - `stg_hrr_capacity.sql`: Drops the footnote row, splits `HRR` into `city` and `state_code`, strips `,` and `%`, and casts values to numeric types.
  - `int_bed_projections_unpivoted.sql`: Unpivots wide 6/12/18-month `General` and `ICU` projections into a normalized long format with explicit aliases.
- **Gold (`marts`):**
  - `dim_region.sql`: HRR dimension with adult population, 65+ share, and baseline capacity (305 rows).
  - `fact_capacity_projections.sql`: Fact table with surplus/deficit calculations and risk tiers (1,830 rows).
  - `mart_critical_bed_shortage.sql`: Filtered decision table of regions where demand exceeds available beds (1,457 rows).
  - `mart_state_summary.sql`: State-level rollups by horizon and bed type (306 rows).
- **Data Quality:** Custom dbt macro (`macros/test_accepted_range.sql`) and strengthened tests in `_marts.yml` (`not_null`, `unique`, `relationships`, `accepted_range` with `min_value: 0`).

### Capacity Risk Thresholds
| Risk Level | `% of Available Beds Needed` |
| :--- | :--- |
| **Manageable** | `< 75%` |
| **High Risk** | `75% – 99%` |
| **Critical** | `100% – 199%` |
| **Severe Deficit** | `>= 200%` |
| **Unknown** | Missing / Null value |

## Dashboards
### 1. Power BI Desktop (`dashboard/powerbi/HRR Hospital Bed Capacity & Shortage Analysis.pbix`)
- **Page 1 — Executive Capacity Overview:** KPI cards (`Total Available Beds`, `Total Beds Needed`, `Net Bed Surplus / Deficit`, `Critical HRRs`), Top 10 States clustered bar chart, and Risk Level donut chart.
- **Page 2 — Critical Bed Shortage Drilldown:** Ranked deficit regions table and a `65+ Population Share vs. Capacity Pressure` scatter plot.
- *Usage Note:* Use single-select slicers for `Horizon Months` and `Bed Type` and disable summation on `% of Available Beds Needed` to prevent aggregation distortion.

### 2. Streamlit Interactive App (`dashboard/app.py`)
Mirrors the 2-page Power BI layout in Python using `pandas` and `plotly`, with built-in single-select filters and zero double counting.

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py