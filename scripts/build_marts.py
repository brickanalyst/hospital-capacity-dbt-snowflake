import os
import pandas as pd

RAW_PATH = os.path.join("data", "raw", "hrr_scorecard.csv")
MART_DIR = os.path.join("data", "marts")
os.makedirs(MART_DIR, exist_ok=True)

# 1. Load raw data and drop the footnote row
df = pd.read_csv(RAW_PATH)
df = df[df["HRR"].notna() & ~df["HRR"].astype(str).str.startswith("*")].copy()

# Helper to clean numeric / percentage strings
def to_num(series):
    return pd.to_numeric(
        series.astype(str).str.replace(",", "", regex=False).str.replace("%", "", regex=False).str.strip(),
        errors="coerce",
    )

# 2. Staging layer
stg = pd.DataFrame({
    "hrr_name": df["HRR"].str.strip(),
    "city": df["HRR"].str.split(",", n=1).str[0].str.strip(),
    "state_code": df["HRR"].str.split(",", n=1).str[1].str.strip(),
    "total_hospital_beds": to_num(df["Total Hospital Beds"]),
    "total_icu_beds": to_num(df["Total ICU Beds"]),
    "available_hospital_beds": to_num(df["Available Hospital Beds"]),
    "available_icu_beds": to_num(df["Available ICU Beds"]),
    "adult_population": to_num(df["Adult Population"]),
    "population_65_plus": to_num(df["Population 65+"]),
    "hospital_beds_needed_6m": to_num(df["Hospital Beds Needed, Six Months"]),
    "pct_available_beds_needed_6m": to_num(df["Percentage of Available Beds Needed, Six Months"]),
    "pct_total_beds_needed_6m": to_num(df["Percentage of Total Beds Needed, Six Months"]),
    "hospital_beds_needed_12m": to_num(df["Hospital Beds Needed, Twelve Months"]),
    "pct_available_beds_needed_12m": to_num(df["Percentage of Available Beds Needed, Twelve Months"]),
    "pct_total_beds_needed_12m": to_num(df["Percentage of Total Beds Needed, Twelve Months"]),
    "hospital_beds_needed_18m": to_num(df["Hospital Beds Needed, Eighteen Months"]),
    "pct_available_beds_needed_18m": to_num(df["Percentage of Available Beds Needed, Eighteen Months"]),
    "pct_total_beds_needed_18m": to_num(df["Percentage of Total Beds Needed, Eighteen Months"]),
    "icu_beds_needed_6m": to_num(df["ICU Beds Needed, Six Months"]),
    "pct_available_icu_needed_6m": to_num(df["Percentage of Available ICU Beds Needed, Six Months"]),
    "pct_total_icu_needed_6m": to_num(df["Percentage of Total ICU Beds Needed, Six Months"]),
    "icu_beds_needed_12m": to_num(df["ICU Beds Needed, Twelve Months"]),
    "pct_available_icu_needed_12m": to_num(df["Percentage of Available ICU Beds Needed, Twelve Months"]),
    "pct_total_icu_needed_12m": to_num(df["Percentage of Total ICU Beds Needed, Twelve Months"]),
    "icu_beds_needed_18m": to_num(df["ICU Beds Needed, Eighteen Months"]),
    "pct_available_icu_needed_18m": to_num(df["Percentage of Available ICU Beds Needed, Eighteen Months"]),
    "pct_total_icu_needed_18m": to_num(df["Percentage of Total ICU Beds Needed, Eighteen Months"]),
})

# 3. Intermediate layer (Wide -> Long unpivot)
slices = [
    (6, "General", "total_hospital_beds", "available_hospital_beds", "hospital_beds_needed_6m", "pct_available_beds_needed_6m", "pct_total_beds_needed_6m"),
    (12, "General", "total_hospital_beds", "available_hospital_beds", "hospital_beds_needed_12m", "pct_available_beds_needed_12m", "pct_total_beds_needed_12m"),
    (18, "General", "total_hospital_beds", "available_hospital_beds", "hospital_beds_needed_18m", "pct_available_beds_needed_18m", "pct_total_beds_needed_18m"),
    (6, "ICU", "total_icu_beds", "available_icu_beds", "icu_beds_needed_6m", "pct_available_icu_needed_6m", "pct_total_icu_needed_6m"),
    (12, "ICU", "total_icu_beds", "available_icu_beds", "icu_beds_needed_12m", "pct_available_icu_needed_12m", "pct_total_icu_needed_12m"),
    (18, "ICU", "total_icu_beds", "available_icu_beds", "icu_beds_needed_18m", "pct_available_icu_needed_18m", "pct_total_icu_needed_18m"),
]

frames = []
for horizon, bed_type, tot_col, avail_col, need_col, pct_avail_col, pct_tot_col in slices:
    part = pd.DataFrame({
        "hrr_name": stg["hrr_name"],
        "city": stg["city"],
        "state_code": stg["state_code"],
        "horizon_months": horizon,
        "bed_type": bed_type,
        "total_beds": stg[tot_col],
        "available_beds": stg[avail_col],
        "beds_needed": stg[need_col],
        "pct_available_needed": stg[pct_avail_col],
        "pct_total_needed": stg[pct_tot_col],
    })
    frames.append(part)

fact = pd.concat(frames, ignore_index=True)
fact["bed_surplus_or_deficit"] = fact["available_beds"] - fact["beds_needed"]

def risk_label(pct):
    if pd.isna(pct):
        return "Unknown"
    if pct >= 200:
        return "Severe Deficit"
    if pct >= 100:
        return "Critical"
    if pct >= 75:
        return "High Risk"
    return "Manageable"

fact["capacity_risk_level"] = fact["pct_available_needed"].apply(risk_label)

# 4. Marts
dim_region = stg[[
    "hrr_name", "city", "state_code", "adult_population",
    "population_65_plus", "total_hospital_beds", "total_icu_beds"
]].copy()
dim_region["pct_population_65_plus"] = (
    dim_region["population_65_plus"] * 100.0 / dim_region["adult_population"]
).round(2)

mart_critical = fact[fact["beds_needed"] > fact["available_beds"]].copy()
mart_critical["beds_short"] = mart_critical["beds_needed"] - mart_critical["available_beds"]
mart_critical = mart_critical.sort_values("pct_available_needed", ascending=False)

mart_state = (
    fact.groupby(["state_code", "horizon_months", "bed_type"], as_index=False)
    .agg(
        hrr_count=("hrr_name", "nunique"),
        total_beds=("total_beds", "sum"),
        available_beds=("available_beds", "sum"),
        total_beds_needed=("beds_needed", "sum"),
        avg_pct_available_needed=("pct_available_needed", lambda s: round(s.mean(), 1)),
        critical_regions_count=("bed_surplus_or_deficit", lambda s: (s < 0).sum()),
    )
    .sort_values(["state_code", "horizon_months", "bed_type"])
)

# 5. Export CSVs for Power BI
dim_region.to_csv(os.path.join(MART_DIR, "dim_region.csv"), index=False)
fact.to_csv(os.path.join(MART_DIR, "fact_capacity_projections.csv"), index=False)
mart_critical.to_csv(os.path.join(MART_DIR, "mart_critical_bed_shortage.csv"), index=False)
mart_state.to_csv(os.path.join(MART_DIR, "mart_state_summary.csv"), index=False)

print("Done! Generated CSV files in data/marts/:")
for name, d in [
    ("dim_region.csv", dim_region),
    ("fact_capacity_projections.csv", fact),
    ("mart_critical_bed_shortage.csv", mart_critical),
    ("mart_state_summary.csv", mart_state),
]:
    print(f"  - {name}: {len(d)} rows")