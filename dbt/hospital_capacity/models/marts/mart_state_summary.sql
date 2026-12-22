select
    state_code,
    horizon_months,
    bed_type,
    count(distinct hrr_name) as hrr_count,
    sum(total_beds) as total_beds,
    sum(available_beds) as available_beds,
    sum(beds_needed) as total_beds_needed,
    round(avg(pct_available_needed), 1) as avg_pct_available_needed,
    sum(case when beds_needed > available_beds then 1 else 0 end) as critical_regions_count
from {{ ref('fact_capacity_projections') }}
group by 1, 2, 3
order by state_code, horizon_months, bed_type