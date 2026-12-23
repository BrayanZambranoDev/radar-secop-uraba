-- Qué proveedores se llevan más plata en cada municipio y año (top 10).
select ciudad, anio, proveedor_adjudicado, contratos, valor_total, participacion, puesto
from {{ ref('int_concentracion_base') }}
where puesto <= 10
order by ciudad, anio, puesto
