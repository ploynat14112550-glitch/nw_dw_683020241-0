select
    customer_id as customer_key,
    customer_id,
    company,
    last_name,
    first_name,
    email_address,
    job_title,
    business_phone,
    mobile_phone,
    fax_number,
    address,
    city,
    state_province,
    zip_postal_code,
    country_region,
    current_timestamp as insertion_timestamp
from {{ ref('stg_customers') }}
