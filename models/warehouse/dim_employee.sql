select
    employee_id as employee_key,
    employee_id,
    company,
    last_name,
    first_name,
    email_address,
    job_title,
    business_phone,
    mobile_phone,
    address,
    city,
    state_province,
    zip_postal_code,
    country_region,
    current_timestamp as insertion_timestamp
from {{ ref('stg_employees') }}
