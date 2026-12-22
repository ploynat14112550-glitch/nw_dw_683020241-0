select
    'legacy' as source_system,
    id as order_detail_id,
    order_id,
    product_id,
    quantity,
    unit_price,
    cast(discount as decimal(18, 6)) as discount,
    status_id,
    try_cast(nullif(trim(date_allocated), '') as date) as date_allocated,
    try_cast(purchase_order_id as bigint) as purchase_order_id,
    try_cast(inventory_id as bigint) as inventory_id
from {{ source('northwind', 'legacy_order_details') }}
