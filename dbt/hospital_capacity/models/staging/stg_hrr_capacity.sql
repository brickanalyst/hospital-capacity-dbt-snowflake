with source as (
    select * from {{ source('raw_hospital', 'hrr_scorecard') }}
),

filtered as (
    select *
    from source
    where "HRR" is not null
      and not startswith("HRR", '*')
),

cleaned as (
    select
        trim("HRR") as hrr_name,
        trim(split_part("HRR", ',', 1)) as city,
        trim(split_part("HRR", ',', 2)) as state_code,

        -- Current Capacity
        try_to_number(replace("Total Hospital Beds", ',', '')) as total_hospital_beds,
        try_to_number(replace("Total ICU Beds", ',', '')) as total_icu_beds,
        try_to_number(replace("Available Hospital Beds", ',', '')) as available_hospital_beds,
        try_to_number(replace("Potentially Available Hospital Beds*", ',', '')) as potentially_available_hospital_beds,
        try_to_number("Available ICU Beds"::varchar) as available_icu_beds,
        try_to_number(replace("Potentially Available ICU Beds*", ',', '')) as potentially_available_icu_beds,

        -- Population & Projections
        try_to_number(replace("Adult Population", ',', '')) as adult_population,
        try_to_number(replace("Population 65+", ',', '')) as population_65_plus,
        try_to_number(replace("Projected Infected Individuals", ',', '')) as projected_infected_individuals,
        try_to_number(replace("Projected Hospitalized Individuals", ',', '')) as projected_hospitalized_individuals,
        try_to_number(replace("Projected Individuals Needing ICU Care", ',', '')) as projected_icu_individuals,

        -- 6 / 12 / 18 Month General Hospital Bed Projections
        try_to_number(replace("Hospital Beds Needed, Six Months", ',', '')) as hospital_beds_needed_6m,
        try_to_number(replace("Percentage of Available Beds Needed, Six Months", '%', '')) as pct_available_beds_needed_6m,
        try_to_number(replace("Percentage of Total Beds Needed, Six Months", '%', '')) as pct_total_beds_needed_6m,

        try_to_number(replace("Hospital Beds Needed, Twelve Months", ',', '')) as hospital_beds_needed_12m,
        try_to_number(replace("Percentage of Available Beds Needed, Twelve Months", '%', '')) as pct_available_beds_needed_12m,
        try_to_number(replace("Percentage of Total Beds Needed, Twelve Months", '%', '')) as pct_total_beds_needed_12m,

        try_to_number(replace("Hospital Beds Needed, Eighteen Months", ',', '')) as hospital_beds_needed_18m,
        try_to_number(replace("Percentage of Available Beds Needed, Eighteen Months", '%', '')) as pct_available_beds_needed_18m,
        try_to_number(replace("Percentage of Total Beds Needed, Eighteen Months", '%', '')) as pct_total_beds_needed_18m,

        -- 6 / 12 / 18 Month ICU Bed Projections
        try_to_number(replace("ICU Beds Needed, Six Months", ',', '')) as icu_beds_needed_6m,
        try_to_number(replace("Percentage of Available ICU Beds Needed, Six Months", '%', '')) as pct_available_icu_needed_6m,
        try_to_number(replace("Percentage of Total ICU Beds Needed, Six Months", '%', '')) as pct_total_icu_needed_6m,

        try_to_number(replace("ICU Beds Needed, Twelve Months", ',', '')) as icu_beds_needed_12m,
        try_to_number(replace("Percentage of Available ICU Beds Needed, Twelve Months", '%', '')) as pct_available_icu_needed_12m,
        try_to_number(replace("Percentage of Total ICU Beds Needed, Twelve Months", '%', '')) as pct_total_icu_needed_12m,

        try_to_number(replace("ICU Beds Needed, Eighteen Months", ',', '')) as icu_beds_needed_18m,
        try_to_number(replace("Percentage of Available ICU Beds Needed, Eighteen Months", '%', '')) as pct_available_icu_needed_18m,
        try_to_number(replace("Percentage of Total ICU Beds Needed, Eighteen Months", '%', '')) as pct_total_icu_needed_18m

    from filtered
)

select * from cleaned