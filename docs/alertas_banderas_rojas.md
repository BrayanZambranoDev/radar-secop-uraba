# Alertas del Radar SECOP Urabá según estándares internacionales

Investigación del 24-nov-2026, para las clases 19 en adelante.
Objetivo: que cada alerta del radar siga una metodología reconocida y publicada, no una inventada.

## 1. La referencia: Cardinal (Open Contracting Partnership)

- **Qué es:** librería gratis y de código abierto de Open Contracting Partnership (OCP) que calcula "banderas rojas" (red flags) de contratación pública. Documentación: cardinal.readthedocs.io (versión leída: 0.0.9).
- **Base metodológica:** la guía de OCP "Red flags for integrity: Giving the green light to open data solutions" (2016), reemplazada por "Red Flags in Public Procurement. A guide to using data to detect and mitigate risks" (open-contracting.org/redflags; no leída todavía). Cada indicador cita sus propias fuentes académicas (Fazekas, Banco Mundial, Comisión Europea, IACRC, TI Ucrania).
- **Licencia del código:** sin verificar (está en github.com/open-contracting/cardinal-rs). El texto del sitio de OCP es CC BY 4.0.
- **Cómo define "valor atípico":** con el rango intercuartílico (IQR). Valla inferior = Q1 - 1,5 x IQR; valla superior = Q3 + 1,5 x IQR. Es lo mismo que dibuja un diagrama de caja.
- **Reglas generales:** se excluyen procesos cancelados, entidades sin identificador y montos en otra moneda.

**Importante:** una bandera roja NO prueba corrupción. Señala un proceso que merece una segunda mirada. Así lo dice la metodología, y así debe decirlo la página.

## 2. Los 11 indicadores de Cardinal y si los podemos calcular con el SECOP II

Datos disponibles verificados el 24-nov:
- Contratos: jbjy-vk9h (ya lo usamos).
- Procesos: p6dx-8zbt (trae fechas, precio base, respuestas, proveedores únicos, adjudicación, categoría UNSPSC).
- Ofertas por proceso: wi7w-2nvm (2025-2026), b28v-edj8 (2023-2024) y uno por año desde 2018. Traen valor y fecha de cada oferta, pero NO si la oferta fue válida o descalificada.

| Código | Alerta | Qué detecta | Cómo se calcula | ¿Se puede con SECOP II? |
|---|---|---|---|---|
| R003 | Plazo corto para ofertar | Poco tiempo para presentar ofertas: favorece a quien ya sabía | Días entre publicación y cierre de recepción. Cardinal: menos de 15 días, configurable por modalidad | **Sí** (procesos: fecha_de_publicacion_del y fecha_de_recepcion_de). Ajustar el umbral a los plazos mínimos de la ley colombiana por modalidad |
| R018 | Un solo oferente | Proceso competitivo con una sola oferta | Número de oferentes = 1 en modalidades abiertas o selectivas (licitación, selección abreviada, concurso de méritos, mínima cuantía) | **Sí** (procesos: proveedores_unicos_con, respuestas_al_procedimiento) |
| R024 | Precios muy parecidos | La ganadora y la segunda más barata casi iguales (posible acuerdo) | (2.ª más baja - ganadora) / ganadora; alerta si está por debajo de la valla inferior del IQR | **Parcial**: hay valores de ofertas, pero no se sabe cuáles eran válidas |
| R025 | Perdedor de relleno | Proveedor que se presenta mucho y casi nunca gana | Ofertas ganadas / ofertas presentadas; alerta si presenta mucho (sobre el percentil 75) y gana muy poco (bajo la valla inferior) | **Parcial**: ofertas + adjudicación en procesos. Sin saber cuáles fueron válidas |
| R028 | Ofertas con precio idéntico | Dos proveedores distintos con el mismo precio exacto | Igualdad exacta de valor_de_la_oferta entre proveedores distintos del mismo proceso | **Sí** (ofertas). Excluir procesos donde el precio lo fija la entidad |
| R030 | Ganó una oferta tardía | La oferta ganadora llegó después del cierre | Fecha de la oferta posterior a la fecha de cierre, y ese proveedor fue adjudicado | **Sí, por verificar** (ofertas: fecha_de_registro; procesos: fecha_de_recepcion_de). Revisar si la fecha de registro es la de envío |
| R035 | Descalificaron a todos menos al ganador | Solo el ganador quedó válido | Necesita el estado de cada oferta | **No** (no hay estado de oferta) |
| R036 | Descalificaron la oferta más barata | En procesos por precio, la más baja quedó fuera | Necesita el estado de cada oferta | **No directamente**. Aproximación: "no ganó la más barata" en subasta inversa, marcada como aproximación |
| R038 | Demasiadas descalificaciones | Entidad o proveedor con proporción de descalificadas atípica | Necesita el estado de cada oferta | **No** |
| R048 | Proveedor "todero" | Proveedor que vende de todo (categorías muy distintas) | Número de categorías UNSPSC distintas (primeros 2 dígitos) por proveedor; alerta sobre la valla superior; solo proveedores con 20 o más procesos | **Sí** (procesos: codigo_principal_de_categoria). Mostrar solo empresas, nunca personas naturales |
| R058 | Oferta con descuento exagerado | Ganadora muchísimo más barata que la segunda (posible baja calidad) | (2.ª más baja - ganadora) / ganadora; alerta sobre la valla superior | **Parcial**: igual que R024 |

## 3. Alertas propias del contexto colombiano (fuera de Cardinal)

Hay que decir en la página que estas no son de Cardinal y citar de dónde salen.

| Alerta | Qué detecta | Datos | Estado |
|---|---|---|---|
| Contratación directa alta | % del valor contratado sin competencia | Contratos | Ya hecha (gold contratacion_directa) |
| Contratos partidos | Varios contratos al mismo proveedor en 90 días que juntos pasan el umbral de mínima cuantía | Contratos | Ya hecha (gold contratos_partidos) |
| Adjudicado casi igual al presupuesto | valor_total_adjudicacion / precio_base cerca de 100 % en procesos competitivos (sin competencia real de precio) | Procesos | Nueva. Buscar referencia que la respalde antes de usarla |
| Adiciones grandes | Contratos con muchos días o valor adicionado después de firmar | Contratos (dias_adicionados) | Nueva. Revisar si hay columna de valor adicionado |
| Contrato "inflado" | Valor muy por encima de contratos parecidos | Contratos | Rehacer: comparar por objeto parecido y con el IQR, no contra el promedio del tipo |

## 4. Plan sugerido

1. **Clase 19:** descargar procesos (p6dx-8zbt) de Urabá, despacio. Calcular R018 (un solo oferente) y R003 (plazo corto). Son las dos más claras y con datos completos.
2. **Clase 20:** población DANE (contratación por habitante).
3. **Clase 21:** ofertas por proceso. Calcular R028 (precios idénticos) y R030 (oferta tardía), verificando bien las fechas.
4. **Después:** R048 (proveedor todero), cambiar "inflados" al método IQR y revisar R024/R025/R058 como aproximaciones marcadas.
5. **Siempre:** en la página, cada alerta con su código (por ejemplo "R018 - Un solo oferente"), su definición, la fuente metodológica y el enlace al proceso. Revisar a mano una muestra de cada alerta antes de publicarla.

## 5. Verificaciones (24-nov, tarde)

**Licencia de Cardinal: MIT** (Copyright 2022 Open Contracting Partnership). Se puede usar y citar libremente. Fuente: raw.githubusercontent.com/open-contracting/cardinal-rs/main/LICENSE

**Guía nueva de OCP leída:** "Red Flags in Public Procurement. A guide to using data to detect and mitigate risks", Open Contracting Partnership, 2024, 100 páginas, **73 indicadores** (R001 a R073). Cardinal implementa 11 de ellos. Lo que dice sobre cómo usar las alertas:
- "El indicador señala un riesgo, no es evidencia de que haya algo ilícito." Una alerta lleva a revisar si el caso es: a) nada irregular, b) legal pero ineficiente, o c) ilícito.
- Si una alerta sale en el 90 % de los procesos, hay muchos falsos positivos: ajustar el indicador.
- Combinar con otras fuentes (registro de empresas, sanciones) aumenta su valor.
- Ejemplo real citado: el Observatorio del Gasto Fiscal de Chile tiene un portal de alertas.

**Indicadores de la guía que ya hacemos o que respaldan alertas "propias":**

| Lo nuestro | Código OCP | Nombre en la guía |
|---|---|---|
| Contratos partidos | R011 / R055 | Fraccionar compras para evitar umbrales / Varias directas sobre o justo bajo el umbral |
| Contratación directa alta | R013 | Uso alto de métodos no competitivos |
| Contratos "inflados" (rehacer) | R016 | Valor más alto o más bajo que el promedio de su categoría: alerta si supera Q3 + 1,5 x IQR **dentro de la misma categoría UNSPSC y la misma modalidad** |
| Adjudicado casi igual al presupuesto | **R031** | El precio ganador muy cerca o por encima del precio estimado. Razón ganador / estimado como valor atípico alto. Fuente citada: IACRC ("puede indicar filtración de información") |
| Concentración de proveedores | R050 / R051 | Participación de mercado alta / Concentración de mercado alta |
| Adiciones | R064 / R069 | El contrato tiene modificaciones / Modificaciones que suben el precio (valor del contrato > valor adjudicado) |
| Facturas del PAE | R068 | Pagos que superan el valor del contrato |

**Plazos mínimos legales en Colombia (Decreto 1082 de 2015, Gestor Normativo de Función Pública):**
- Art. 2.2.1.1.2.1.4: observaciones al proyecto de pliegos durante **10 días hábiles en licitación pública** y **5 días hábiles en selección abreviada y concurso de méritos**.
- Art. 2.2.1.2.1.5.2: en **mínima cuantía** la invitación se publica por **no menos de 1 día hábil**.
- Art. 2.2.1.1.2.2.1: las adendas se publican a más tardar el día hábil anterior al cierre (en licitación, con 3 días de anticipación).
- Cómo usarlo en R003: medir días hábiles entre fecha_de_publicacion_del y fecha_de_recepcion_de y marcar los procesos por debajo del mínimo legal de su modalidad (eso sería incumplimiento, revisar a mano), y además los atípicos bajos (IQR) dentro de cada modalidad.

**Columnas del SECOP II (diccionario oficial de datos.gov.co):**
- Ofertas (wi7w-2nvm): fecha_de_registro = "Fecha en la que se hace el registro de la Oferta". No aclara si es envío o carga: para R030 solo marcar casos claros (días después del cierre) y revisar el proceso. Licencia del dataset: CC BY-SA 4.0, actualización diaria.
- Procesos (p6dx-8zbt): fecha_de_publicacion_del = publicación inicial; fecha_de_recepcion_de = fecha fijada para recibir respuestas; fecha_de_apertura_efectiva = apertura real; proveedores_unicos_con = proveedores únicos con respuestas (para R018); precio_base = precio base proyectado (para R031); valor_total_adjudicacion = valor adjudicado.

**Sigue pendiente:** confirmar con datos reales que proveedores_unicos_con cuenta oferentes y no solo preguntas u observaciones (revisar a mano unos procesos en el SECOP).

## 7. Cómo funciona el radar: automático y manual (24-nov)

**Automático (pipeline, 11 municipios, todos los días):**
- Calcula las alertas para todos los procesos y contratos.
- La página muestra cuántas alertas tiene cada municipio y cómo se compara con los demás.
- No se revisa a mano: son miles de procesos.

**Manual (solo casos puntuales):**
- Bajar pliego, CDP, resolución de adjudicación y contrato del SECOP.
- Solo cuando se va a contar un caso concreto o una alerta se ve muy rara, y siempre antes de publicarlo.

**Lecciones del caso de prueba (papelería 2024, alcaldía de Urabá):**
1. Cada proceso viene dos veces en p6dx-8zbt, una por fase (observaciones y oferta). Dejar una sola fila por proceso en silver, la de la fase final. Por eso R003 (plazo corto) salía mal.
2. Las alertas se presentan como "para revisar", nunca como "irregular". En el caso de prueba la alerta (adjudicado por encima del presupuesto publicado) era cierta en los datos y falsa en la realidad: existía un segundo CDP que no se cargó al SECOP.
3. Indicador nuevo propuesto: **información incompleta en el SECOP** (presupuesto del pliego distinto al de la plataforma o al CDP publicado, contrato que cambia de valor o plazo sin modificación publicada). Mide transparencia, no acusa a nadie.
4. El campo dias_adicionados no es confiable: comparar la fecha de fin del contrato con la duración del proceso.
5. Los documentos del SECOP traen nombres, cédulas y teléfonos: nunca entran al proyecto ni a la página.

## 8. Adiciones y modificaciones de contratos (24-nov)

**Datasets oficiales nuevos (datos.gov.co, actualización diaria):**
- `cb9c-h8sn` SECOP II - Adiciones: identificador, id_contrato, tipo, descripcion, fecharegistro.
- `u8cx-r425` SECOP II - Modificaciones a contratos: valor_modificacion (valor del contrato después de cada cambio), dias_extendidos, fecha_fin_contrato, proposito_modificacion, estado_modificacion (Publicado / Cancelado).
- `u99c-7mfm` SECOP II - Suspensiones de contratos.
- Ojo: proposito_modificacion a veces trae nombres de personas. No mostrarlo en la página.

**Indicadores que se pueden calcular con esto (para todos los contratos, sin bajar documentos):**
- R064 Contrato con modificaciones y R069 Modificaciones que suben el precio (guía OCP).
- **Adición al tope legal:** valor final / valor inicial >= 1,49 (la Ley 80 de 1993, art. 40, permite adicionar hasta el 50 % del valor inicial).
- **Adición proporcional o no:** comparar cuánto creció el valor con cuánto creció el plazo. Subir la plata sin alargar el plazo es más raro que una adición que solo estira el contrato al mismo ritmo.
- **Combinación de riesgo:** un solo oferente (R018) + adición al tope (R069).
- Solo contar modificaciones con estado "Publicado".

**Caso de prueba (PAE 2025 de una alcaldía de Urabá, licitación con un oferente):**
- Valor inicial 7.203 millones (21-ene a 8-ago-2025), 7 otrosíes, valor final 10.805 millones hasta 28-nov-2025.
- Total adicionado: 50,0 % exacto (92 pesos bajo el tope).
- Días: 199 a 311 (x1,56). Valor: x1,50. Proporcional: las adiciones pagan el resto del año escolar al mismo ritmo.
- Conclusión: no es hallazgo. Pregunta razonable para una veeduría: por qué no se contrató todo el año escolar desde el inicio (puede ser que los recursos lleguen por tramos; también es una forma conocida de evitar una nueva licitación). Se resuelve leyendo la justificación de los otrosíes.

## 9. Indicador propio: "plata en caja negra" (24-nov)

**Qué mide:** qué parte de la plata de cada municipio se entrega por contratos o convenios interadministrativos (sobre todo **mandatos sin representación**) a entidades que **no publican su propia contratación** en el SECOP. En un mandato, la entidad que recibe la plata es la que contrata la obra; si no publica, no se puede ver quién ejecuta ni con qué competencia.

**Por qué importa:** el mandato con una empresa pública de otro municipio permite ejecutar obras sin licitación pública de la alcaldía. Es un patrón que la Contraloría ha pedido vigilar, en especial antes de la ley de garantías. La figura es legal; el riesgo está en la falta de trazabilidad.

**Cómo se calcula (datos abiertos, sin documentos):**
1. Contratos del municipio con tipo "Otro" / objeto con "interadministrativo", "mandato", "convenio" (jbjy-vk9h).
2. Tomar el NIT del proveedor (documento_proveedor) cuando es NIT.
3. Buscar ese NIT como entidad contratante (nit_entidad) en SECOP II contratos y en SECOP Integrado (rpmr-utcd, campo nit_de_la_entidad).
4. Si el proveedor recibe plata pública pero **nunca aparece contratando** = caja negra.
5. Indicador por municipio: % del valor contratado que fue a caja negra. Extras: si es de otro municipio o departamento, si se firmó en la ventana antes de la ley de garantías, % pagado.

**Cuidados:**
- La entidad puede publicar en su página web o en otro sistema: el indicador dice "no publica en el SECOP", no "esconde".
- Las entidades de servicios públicos (aseo, EPM) y los institutos municipales también reciben transferencias: separarlas de los mandatos de obra.
- valor_pagado puede estar desactualizado.
- Es un indicador de transparencia, no prueba de irregularidad.

**Caso que lo originó (alcaldía de Urabá, ene-2026):** 3 mandatos por 13.565 millones con una empresa de desarrollo territorial de otro municipio de Antioquia, creada hacia 2024, que como proveedor suma unos 595.000 millones en SECOP II y como contratante no tiene ningún registro en SECOP I, II ni integrado. Firmados en los 16 días antes de la ley de garantías; 0,6 % pagado a nov-2026.

**Indicador relacionado: ventana de ley de garantías.** % de la contratación directa del año firmada en los días previos a la restricción (2026: 20 al 31 de enero). En la prueba con 5 alcaldías de Urabá dio entre 14,5 % y 68,7 %.

## Fuentes

- https://cardinal.readthedocs.io/en/latest/cli/indicators/index.html (y una página por indicador: /R/003.html, 018, 024, 025, 028, 030, 035, 036, 038, 048, 058)
- https://www.open-contracting.org/2024/06/12/cardinal-an-open-source-library-to-calculate-public-procurement-red-flags/
- https://www.open-contracting.org/resources/red-flags-integrity-giving-green-light-open-data-solutions/
- https://www.open-contracting.org/redflags
- https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=77653 (Decreto 1082 de 2015)
- https://raw.githubusercontent.com/open-contracting/cardinal-rs/main/LICENSE
- https://www.open-contracting.org/wp-content/uploads/2024/12/OCP2024-RedFlagProcurement-1.pdf
- datos.gov.co: rpmr-utcd (SECOP Integrado)
- datos.gov.co: cb9c-h8sn (adiciones), u8cx-r425 (modificaciones), u99c-7mfm (suspensiones)
- datos.gov.co: p6dx-8zbt (procesos), wi7w-2nvm y b28v-edj8 (ofertas), jbjy-vk9h (contratos)

## 10. Originalidad (búsqueda 24-nov-2026, ampliada)

Conclusión: la idea de banderas rojas sobre SECOP ya existe. Lo propio del radar es el enfoque regional de Urabá, el indicador "caja negra" y la ingeniería de datos.

Proyectos parecidos:

| Proyecto | Qué hace | Diferencia con el radar |
|---|---|---|
| EKOU-Elephants (open source, publicado 12-nov-2026) https://dev.to/ruiiz_dev/ekou-elephants-veeduria-ciudadana-del-gasto-publico-5eac | Mapa nacional por municipio con 7 patrones: oferente único, proceso exprés, adición sobre y hasta el tope, prórroga excesiva, fraccionamiento, contratista dominante | Es el más parecido. Nacional, prueba de concepto, sin cruce de proveedores que son entidades públicas ni comparación regional |
| PILLAO https://www.pillao.co/ | Mapa de riesgo y "radiografía municipal" sobre SECOP II; vende informes | Comercial, metodología no pública |
| radar-secop-bogota (GitHub) https://github.com/sanmaru03975/radar-secop-bogota | Señales y grafo de proveedores, solo Bogotá | Recién empezado (1 commit). Nombre parecido: cuidar que el nuestro se distinga |
| Veedor SECOP https://github.com/NeiderJPCuervo/Proyecto-1 | Banderas diarias con alertas por Telegram | Nacional, sin enfoque regional |
| secop-lakehouse-aws https://github.com/AndresF-GaleanoT/secop-lakehouse-aws | Lakehouse medallion en AWS con alertas | Enfoque nube; el nuestro es local con Docker |
| Monitor ESAP https://github.com/aaroncarlos761-cloud/0.0.0.1 | 19 reglas basadas en la guía OCP | Nacional |
| Transparencia por Colombia, informe Urabá 2024 https://transparenciacolombia.org.co/wp-content/uploads/2025/06/2024.-Uraba.pdf | Contratos de paz PDET 2018-2023 | Informe estático, antecedente para citar |
| Fedesarrollo, Gallego et al., Uniandes DT 120 | Estudios académicos de riesgo en SECOP | No son herramientas |

Lo que no encontramos en ninguno:

1. Comparación entre los 11 municipios de Urabá con la misma metodología.
2. Indicador "caja negra": proveedor que también es entidad pública (empresas de desarrollo territorial) y cuánto ejecuta.
3. Ventana de ley de garantías por municipio.
4. Verificación de alertas contra los documentos del proceso (falsos positivos documentados, como la papelería).

Frase para el README: "Hay herramientas nacionales de alertas sobre SECOP (se citan). Este radar se enfoca en Urabá, compara sus 11 municipios y agrega un indicador de contratos con entidades públicas intermediarias."
