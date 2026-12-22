select
    cast(strftime(d, '%Y%m%d') as bigint) as date_key,
    d as full_date,
    extract(year from d) as year,
    extract(month from d) as month,
    extract(day from d) as day,
    strftime(d, '%B') as month_name,
    extract(dow from d) as day_of_week,
    strftime(d, '%A') as day_name,
    current_timestamp as insertion_timestamp
from (
    select cast(range as date) as d
    from range(date '2003-01-01', date '2007-01-01', interval 1 day)
) dates
