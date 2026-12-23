with base as (
    select * from {{ ref('stg_hrr_capacity') }}
),

general_6m as (
    select
        hrr_name,
        city,
        state_code,
        6 as horizon_months,
        'General' as bed_type,
        total_hospital_beds as total_beds,
        available_hospital_beds as available_beds,
        hospital_beds_needed_6m as beds_needed,
        pct_available_beds_needed_6m as pct_available_needed,
        pct_total_beds_needed_6m as pct_total_needed
    from base
),

general_12m as (
    select
        hrr_name,
        city,
        state_code,
        12 as horizon_months,
        'General' as bed_type,
        total_hospital_beds as total_beds,
        available_hospital_beds as available_beds,
        hospital_beds_needed_12m as beds_needed,
        pct_available_beds_needed_12m as pct_available_needed,
        pct_total_beds_needed_12m as pct_total_needed
    from base
),

general_18m as (
    select
        hrr_name,
        city,
        state_code,
        18 as horizon_months,
        'General' as bed_type,
        total_hospital_beds as total_beds,
        available_hospital_beds as available_beds,
        hospital_beds_needed_18m as beds_needed,
        pct_available_beds_needed_18m as pct_available_needed,
        pct_total_beds_needed_18m as pct_total_needed
    from base
),

icu_6m as (
    select
        hrr_name,
        city,
        state_code,
        6 as horizon_months,
        'ICU' as bed_type,
        total_icu_beds as total_beds,
        available_icu_beds as available_beds,
        icu_beds_needed_6m as beds_needed,
        pct_available_icu_needed_6m as pct_available_needed,
        pct_total_icu_needed_6m as pct_total_needed
    from base
),

icu_12m as (
    select
        hrr_name,
        city,
        state_code,
        12 as horizon_months,
        'ICU' as bed_type,
        total_icu_beds as total_beds,
        available_icu_beds as available_beds,
        icu_beds_needed_12m as beds_needed,
        pct_available_icu_needed_12m as pct_available_needed,
        pct_total_icu_needed_12m as pct_total_needed
    from base
),

icu_18m as (
    select
        hrr_name,
        city,
        state_code,
        18 as horizon_months,
        'ICU' as bed_type,
        total_icu_beds as total_beds,
        available_icu_beds as available_beds,
        icu_beds_needed_18m as beds_needed,
        pct_available_icu_needed_18m as pct_available_needed,
        pct_total_icu_needed_18m as pct_total_needed
    from base
)

select * from general_6m
union all
select * from general_12m
union all
select * from general_18m
union all
select * from icu_6m
union all
select * from icu_12m
union all
select * from icu_18m