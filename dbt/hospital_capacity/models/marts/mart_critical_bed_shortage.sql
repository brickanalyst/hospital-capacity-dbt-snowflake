select
    hrr_name,
    state_code,
    horizon_months,
    bed_type,
    available_beds,
    beds_needed,
    (beds_needed - available_beds) as beds_short,
    pct_available_needed,
    capacity_risk_level
from {{ ref('fact_capacity_projections') }}
where beds_needed > available_beds
order by pct_available_needed desc