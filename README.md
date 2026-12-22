# Hospital Bed Capacity & Shortage Analytics (dbt + Snowflake + Power BI)

A lean **Analytics Engineering proof-of-concept** modeling US Hospital Referral Region (HRR) bed capacity and 6/12/18-month COVID-19 demand projections using a **Medallion Architecture** (`staging` -> `intermediate` -> `marts`), modeled for **Snowflake + dbt Cloud** and materialized locally via Python for **Power BI Desktop**.

## Architecture
- **Raw (`data/raw/hrr_scorecard.csv`):** 306 rows, 36 columns (305 HRRs + 1 footnote row) with wide-format projections, formatted integers, and percentage strings.
- **Silver (`staging` / `intermediate`):**
  - `stg_hrr_capacity.sql`: Drops footnote row, splits `HRR` into `city` and `state_code`, strips `,` and `%`, and casts to numeric types.
  - `int_bed_projections_unpivoted.sql`: Unpivots wide 6/12/18-month `General` and `ICU` projections into a normalized long format.
- **Gold (`marts`):**
  - `dim_region.sql`: HRR dimension with adult population, 65+ share, and baseline capacity.
  - `fact_capacity_projections.sql`: Fact table with surplus/deficit calculations and risk tiering (`Manageable`, `High Risk`, `Critical`, `Severe Deficit`).
  - `mart_critical_bed_shortage.sql`: Filtered decision table of regions facing deficits.
  - `mart_state_summary.sql`: State-level rollups by horizon and bed type.
- **Data Quality:** Custom dbt macro `macros/test_accepted_range.sql` + schema tests (`unique`, `not_null`, `accepted_values`) in `_marts.yml`.

## Local Materialization for Power BI
To keep this portfolio repo zero-cost without spinning up cloud trial accounts, `scripts/build_marts.py` mirrors the dbt SQL logic locally and outputs Power BI-ready CSVs into `data/marts/`:
- `dim_region.csv` (305 rows)
- `fact_capacity_projections.csv` (1,830 rows)
- `mart_critical_bed_shortage.csv` (1,457 rows)
- `mart_state_summary.csv` (306 rows)

## Run Locally
```bash
python scripts/build_marts.py