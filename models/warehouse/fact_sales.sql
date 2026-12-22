with details as (
    select * from {{ ref('stg_order_details') }}
    union all
    select * from {{ ref('stg_legacy_order_details') }}
),

orders as (
    select * from {{ ref('stg_orders') }}
    union all
    select * from {{ ref('stg_legacy_orders') }}
)

select
    cast(strftime(o.order_date, '%Y%m%d') as bigint) as order_date_key,
    c.customer_key,
    e.employee_key,
    p.product_key,
    coalesce(s.shipper_key, 0) as shipper_key,
    o.source_system,
    o.order_id,
    d.quantity,
    d.unit_price,
    d.discount,
    d.quantity * d.unit_price * (1 - d.discount) as net_amount,
    o.order_status_id as status_id,
    d.date_allocated,
    d.purchase_order_id,
    d.inventory_id,
    o.shipped_date,
    o.paid_date,
    current_timestamp as insertion_timestamp
from details d
inner join orders o
    on o.source_system = d.source_system
   and o.order_id = d.order_id
inner join {{ ref('dim_customer') }} c
    on c.customer_id = o.customer_id
inner join {{ ref('dim_employee') }} e
    on e.employee_id = o.employee_id
inner join {{ ref('dim_product') }} p
    on p.product_id = d.product_id
left join {{ ref('dim_shipper') }} s
    on s.shipper_id = o.shipper_id
