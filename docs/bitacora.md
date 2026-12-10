# Bitácora de casos

Aquí queda escrito cada vez que el radar mostró algo raro: qué se vio, por qué pasó, cómo se comprobó y qué se cambió. Sirve para dos cosas: que cualquiera pueda revisar cómo se llegó a cada regla, y que el mismo error no vuelva a entrar sin que un test lo detecte.

Cada caso lleva una etiqueta:

- `datos`: el problema estaba en la carga o en la limpieza de los datos.
- `alerta`: los datos estaban bien, pero la alerta los leía mal.

---

## 1. La carga incremental se saltaba contratos sin fecha de actualización

`datos` · 9-dic-2026 · Corregido

**Qué vimos.** Al correr el pipeline en la nube desde cero salieron 91 contratos más que en la copia local, que venía cargándose por partes.

**Por qué pasó.** La carga incremental pedía a la API solo los contratos con `ultima_actualizacion` posterior a la última carga. Los contratos que tienen ese campo vacío nunca cumplían la condición, así que después de la primera carga no volvían a entrar.

**Cómo lo comprobamos.** Comparando la copia local con la de la nube: los 91 contratos que faltaban tenían `ultima_actualizacion` vacía.

**Qué cambiamos.** La consulta incremental ahora pide también los contratos con ese campo vacío (`pipeline/extraer.py`, commit 8e6d242).

**Cómo evitamos que vuelva.** `tests/test_extraer.py::test_carga_incremental_pide_tambien_los_contratos_sin_fecha`.

---

## 2. Una alcaldía registrada con cédula se trataba como persona natural

`datos` · 9-dic-2026 · Corregido

**Qué vimos.** La web pública reemplaza el nombre de las personas naturales por "Persona natural". La Alcaldía de San Pedro de Urabá apareció tapada en un contrato.

**Por qué pasó.** En el SECOP la alcaldía figura 11 veces con NIT y 1 vez con "Cédula de Ciudadanía". Es un error de digitación de quien registró el contrato, pero la regla de entonces miraba fila por fila y esa fila parecía de una persona.

**Cómo lo comprobamos.** Contando los tipos de documento con que aparece ese nombre en silver: 11 con NIT y 1 con cédula.

**Qué cambiamos.** Nueva regla: si un nombre aparece al menos una vez con NIT de empresa (9 dígitos que empiezan por 8 o 9), nunca se trata como persona (`pipeline/publico.py`, función `nombres_de_personas`).

**Cómo evitamos que vuelva.** `tests/test_publico.py::test_error_de_digitacion_no_vuelve_persona_a_una_empresa`.

---

## 3. Arboletes salía con 0 % de contratación directa

`alerta` · 9-dic-2026 · Corregido

**Qué vimos.** En la comparación entre municipios, Arboletes salía con 0 % de valor contratado a dedo, todos los años de 2022 a 2026. Leído así, parecía el municipio más competitivo de Urabá.

**Por qué pasó.** Arboletes contrata el 100 % de su valor por régimen especial. Esa modalidad no es contratación directa, pero tampoco es competitiva, así que el 0 % no significa lo que parece.

**Cómo lo comprobamos.** En `contratacion_directa.parquet`, la columna `pct_valor_regimen_especial` vale 1,0 para Arboletes en los cinco años.

**Qué cambiamos.** Un municipio solo entra en la comparación si menos de la mitad de su valor va por régimen especial. Primero la regla estaba en el JavaScript de la web (commit d853cf4). Después se pasó al pipeline: el gold `contratacion_directa` trae una columna `comparable` y la web solo la lee (`MAX_REGIMEN = 0.5` en `pipeline/cargar_gold.py`). Arboletes sigue apareciendo, pero sin compararse con los demás.

**Cómo evitamos que vuelva.** `tests/test_gold.py::test_regimen_especial_dominante_no_es_comparable`, más dos tests de los otros mínimos (50 contratos y 1.000 millones sin prestación de servicios).
