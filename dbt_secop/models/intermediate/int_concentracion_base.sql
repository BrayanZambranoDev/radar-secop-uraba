-- Base de la concentración: un registro por municipio, año y proveedor privado,
-- con su cuota del valor y su puesto. La usan los dos marts de concentración.
-- Fuera contratos interadministrativos y proveedores públicos (por nombre o NIT).
with contratos_privados as (
    select
        ciudad,
        year(fecha_de_firma) as anio,
        proveedor_adjudicado,
        valor_del_contrato,
        case
            when tipodocproveedor = 'NIT'
                 and length(regexp_replace(documento_proveedor, '[^0-9]', '', 'g')) = 10
                then left(regexp_replace(documento_proveedor, '[^0-9]', '', 'g'), 9)
            else coalesce(nullif(regexp_replace(documento_proveedor, '[^0-9]', '', 'g'), ''), proveedor_adjudicado)
        end as documento
    from {{ ref('stg_contratos') }}
    where fecha_de_firma is not null
      and valor_del_contrato > 0
      and not regexp_matches(lower(objeto_del_contrato), 'inter[ -]?administrativ')
      and not regexp_matches(lower(proveedor_adjudicado), '{{ var("proveedor_publico") }}')
),

por_proveedor as (
    select
        ciudad,
        anio,
        documento,
        mode(proveedor_adjudicado) as proveedor_adjudicado,
        count(*) as contratos,
        sum(valor_del_contrato) as valor_total
    from contratos_privados
    where documento not in (select nit_entidad from {{ ref('stg_contratos') }} where nit_entidad is not null)
      and documento not in (select nit from {{ ref('nits_publicos') }})
    group by ciudad, anio, documento
)

select
    *,
    valor_total / sum(valor_total) over (partition by ciudad, anio) as participacion,
    rank() over (partition by ciudad, anio order by valor_total desc) as puesto
from por_proveedor
