select
    md5(hrr_name || '-' || horizon_months || '-' || bed_type) as projection_id,
    md5(hrr_name) as region_key,
    hrr_name,
    city,
    state_code,
    horizon_months,
    bed_type,
    total_beds,
    available_beds,
    beds_needed,
    (available_beds - beds_needed) as bed_surplus_or_deficit,
    pct_available_needed,
    pct_total_needed,
    case
        when pct_available_needed is null then 'Unknown'
        when pct_available_needed >= 200 then 'Severe Deficit'
        when pct_available_needed >= 100 then 'Critical'
        when pct_available_needed >= 75 then 'High Risk'
        else 'Manageable'
    end as capacity_risk_level
from {{ ref('int_bed_projections_unpivoted') }}