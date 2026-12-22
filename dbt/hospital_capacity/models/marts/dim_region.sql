select
    md5(hrr_name) as region_key,
    hrr_name,
    city,
    state_code,
    adult_population,
    population_65_plus,
    round(population_65_plus * 100.0 / nullif(adult_population, 0), 2) as pct_population_65_plus,
    total_hospital_beds,
    total_icu_beds
from {{ ref('stg_hrr_capacity') }}