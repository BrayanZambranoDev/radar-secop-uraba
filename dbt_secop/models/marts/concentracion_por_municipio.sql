-- Resumen por municipio y año: cuota del primero, de los tres primeros y
-- el índice Herfindahl-Hirschman (suma de cuotas al cuadrado, de 0 a 1).
select
    ciudad,
    anio,
    sum(contratos)::integer as contratos,
    count(*) as proveedores,
    sum(valor_total) as valor_total,
    max(participacion) as cuota_primero,
    sum(participacion) filter (where puesto <= 3) as cuota_tres_primeros,
    sum(participacion * participacion) as hhi,
    (sum(contratos) >= 50 and sum(valor_total) >= 1000000000) as comparable
from {{ ref('int_concentracion_base') }}
group by ciudad, anio
order by ciudad, anio
