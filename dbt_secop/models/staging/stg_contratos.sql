-- Staging: una vista sobre el parquet silver. Aquí solo se eligen y renombran
-- columnas; nada de reglas de negocio.
select
    id_contrato,
    ciudad,
    nit_entidad,
    nombre_entidad,
    proveedor_adjudicado,
    tipodocproveedor,
    documento_proveedor,
    tipo_de_contrato,
    modalidad_de_contratacion,
    objeto_del_contrato,
    valor_del_contrato,
    fecha_de_firma,
    urlproceso
from {{ source('silver', 'contratos') }}
