-- Contratos firmados por mes (picos antes de elecciones y en diciembre).
-- Misma lógica que "contratos_por_mes" en pipeline/cargar_gold.py.
select
    ciudad,
    date_trunc('month', fecha_de_firma) as mes,
    count(*) as contratos,
    sum(valor_del_contrato) as valor_total,
    avg(case when modalidad_de_contratacion ilike 'contratación directa%' then 1 else 0 end) as pct_directa
from {{ ref('stg_contratos') }}
where fecha_de_firma is not null
group by ciudad, mes
order by ciudad, mes
