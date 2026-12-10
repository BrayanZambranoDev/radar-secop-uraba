---
title: Posibles contratos partidos en Urabá
---

```js
import {ANIO_TITULAR, ANIOS, MUNICIPIOS, fmt, pct, millones, fecha, entidadLimpia, nombre, suma, segmentos, selector, enlaceCSV, comoCitar, encabezado, otrasAlertas} from "./components/comun.js";

const casos = FileAttachment("data/contratos_partidos.json").json();
const meta = FileAttachment("data/meta.json").json();
```

```js
const CORTE = fecha(meta.corte);
const TODA = "Toda Urabá";
const URL_CONTRATOS = "https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h";
const corto = (t) => (t.length > 140 ? `${t.slice(0, 140).replace(/\s+\S*$/, "")}…` : t);
const dias = (d) => Math.round((new Date(d.hasta) - new Date(d.desde)) / 86400000);
const fechaCorta = (iso) => new Date(iso).toLocaleDateString("es-CO", {day: "numeric", month: "short", timeZone: "UTC"});
const veces = (x) => `${x.toLocaleString("es-CO", {minimumFractionDigits: 1, maximumFractionDigits: 1})} veces`;

const controlMuni = selector([TODA, ...MUNICIPIOS], TODA, "Municipio", "municipio");
const controlAnio = segmentos(ANIOS, ANIO_TITULAR, "Año", "anio");
```

```js
const muni = Generators.input(controlMuni);
const anio = Generators.input(controlAnio);
```

```js
const esToda = muni === TODA;
const lugar = esToda ? "Urabá" : muni;
const parcial = anio === 2026 ? ` (hasta el ${CORTE})` : "";
const delLugar = casos.filter((d) => esToda || nombre(d.ciudad) === muni);
const delAnio = delLugar.filter((d) => d.anio === anio).sort((a, b) => b.veces_el_umbral - a.veces_el_umbral);
const entidadesAnio = new Set(delAnio.map((d) => d.nombre_entidad)).size;
const porAnio = ANIOS.map((a) => ({anio: a, casos: delLugar.filter((d) => d.anio === a).length}));

const csvCasos = delAnio.map((d) => ({
  anio: d.anio,
  municipio: nombre(d.ciudad),
  entidad: entidadLimpia(d.nombre_entidad),
  proveedor: d.proveedor_adjudicado,
  tipo_de_contrato: d.tipo_de_contrato,
  desde: d.desde,
  hasta: d.hasta,
  contratos: d.contratos_en_ventana,
  valor_total: d.valor_en_ventana,
  tope_estimado: d.umbral,
  veces_el_tope: +d.veces_el_umbral.toFixed(2),
  objeto_primer_contrato: d.objeto_del_contrato,
  enlaces_secop: d.enlaces.join(" ")
}));
```

<div>${encabezado("./contratos-partidos")}</div>

<section class="pagina-cabeza">
  <p class="migas"><a href="./">Inicio</a> / Alertas</p>
  <h1>Posibles contratos partidos</h1>
  <p class="contexto">Las compras pequeñas, de mínima cuantía, tienen un proceso más corto y con menos requisitos. Si una entidad necesita algo grande y lo parte en varios contratos pequeños con el mismo proveedor, puede quedar por debajo de ese tope y saltarse el proceso que le correspondía. La ley prohíbe partir un contrato para evitar el proceso que corresponde.</p>
  <p class="contexto">Aquí se marcan los casos que lo parecen: dos o más contratos del mismo tipo, de la misma entidad al mismo proveedor, firmados en 90 días o menos, cada uno por debajo del tope y que juntos lo pasan. Que un caso aparezca no prueba nada; hay compras que de verdad se hacen por partes, como el suministro mensual de algo. Cada caso trae sus contratos para revisarlos.</p>
  <p class="firma">Actualizado el ${fecha(meta.construido)} · Datos de SECOP II con corte al ${CORTE} · <a href="#como-se-mide">Cómo se mide</a></p>
</section>

<section class="cifras" aria-label="Cifras del municipio y año elegidos">
  <div class="cifras-barra">
    ${controlMuni}
    ${controlAnio}
  </div>
  <div class="cifras-fila">
    <div class="dato"><div class="valor">${fmt.format(delAnio.length)}</div><div class="etiqueta">${delAnio.length === 1 ? "posible caso" : "posibles casos"} en ${lugar} en ${anio}${parcial}</div></div>
    <div class="dato"><div class="valor">${fmt.format(suma(delAnio, "contratos_en_ventana"))}</div><div class="etiqueta">contratos en esos casos, de ${fmt.format(entidadesAnio)} ${entidadesAnio === 1 ? "entidad" : "entidades"}</div></div>
    <div class="dato"><div class="valor">${millones(suma(delAnio, "valor_en_ventana"))}</div><div class="etiqueta">suman esos contratos</div></div>
  </div>
</section>

<section class="bloque" id="casos">
  <p class="antetitulo">Los casos</p>
  <h2>${delAnio.length ? `Posibles contratos partidos en ${lugar}, ${anio}` : `Sin casos en ${lugar} en ${anio}`}</h2>
  <p class="bajada">Ordenados por cuántas veces el total pasa el tope estimado de la entidad. Cada número abre un contrato en SECOP.</p>
  <div class="lienzo">

```js
display(
  !delAnio.length
    ? html`<p class="nota">No se encontraron contratos que cumplan la regla en ${lugar} en ${anio}.</p>`
    : html`<ol class="lista-procesos lista-casos">
        ${delAnio.map((d) => html`<li>
          <div class="caso">
            <span class="fila-arriba"><span>${entidadLimpia(d.nombre_entidad)} → ${d.proveedor_adjudicado}</span><span class="cifra-fila">${veces(d.veces_el_umbral)} el tope</span></span>
            <span class="fila-abajo">${esToda ? `${nombre(d.ciudad)} · ` : ""}${d.contratos_en_ventana} contratos de ${d.tipo_de_contrato.toLowerCase()} ${dias(d) === 0 ? `el mismo día (${fechaCorta(d.desde)})` : `en ${dias(d)} días (${fechaCorta(d.desde)} a ${fechaCorta(d.hasta)})`} · ${millones(d.valor_en_ventana)} frente a un tope de ${millones(d.umbral)}</span>
            <span class="fila-abajo">${corto(d.objeto_del_contrato)}</span>
            <span class="enlaces">Contratos en SECOP: ${d.enlaces.map((u, i) => html`<a href=${u} target="_blank" rel="noopener">${i + 1}</a>`)}</span>
          </div>
        </li>`)}
      </ol>`
);
```

  </div>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    ${delAnio.length ? enlaceCSV(csvCasos, `contratos_partidos_${lugar.replaceAll(" ", "_")}_${anio}.csv`) : ""}
  </div>
</section>

<section class="bloque" id="tiempo">
  <p class="antetitulo">En el tiempo</p>
  <h2>Posibles casos por año en ${lugar}, 2021 a 2026</h2>
  <p class="bajada">Número de casos que cumplen la regla cada año.</p>
  <div class="lienzo">

```js
display(resize((ancho) =>
  Plot.plot({
    width: ancho,
    height: 220,
    marginLeft: 32,
    marginTop: 20,
    style: {background: "transparent", color: "var(--ink-3)", fontSize: "12px"},
    x: {domain: ANIOS, tickFormat: (a) => (a === 2026 ? "2026*" : String(a)), label: null, padding: 0.35},
    y: {grid: true, label: null, ticks: 4, tickFormat: (v) => (Number.isInteger(v) ? v : "")},
    marks: [
      Plot.barY(porAnio, {x: "anio", y: "casos", fill: (d) => (d.anio === anio ? "var(--accent)" : "var(--bar)"), rx: 2, tip: true, title: (d) => `${d.anio}: ${d.casos} ${d.casos === 1 ? "caso" : "casos"}`}),
      Plot.text(porAnio, {x: "anio", y: "casos", text: "casos", dy: -8, fill: "var(--ink)"})
    ]
  })
));
```

  </div>
  <p class="nota">En color, ${anio}. * 2026 va hasta el ${CORTE}.</p>
</section>

<section class="bloque" id="como-se-mide">
  <p class="antetitulo">Método</p>
  <h2>Cómo se mide</h2>
  <div class="texto">
    <p><strong>De dónde salen los datos.</strong> SECOP II, Contratos Electrónicos, publicado por Colombia Compra Eficiente en datos.gov.co. Contratos de las entidades con sede en los 11 municipios de Urabá. Se actualiza cada lunes.</p>
    <p><strong>El tope es estimado.</strong> El tope real de mínima cuantía depende del presupuesto de cada entidad, y el SECOP no lo trae. Por eso se usa el contrato de mínima cuantía más grande que esa entidad firmó ese año: si firmó uno por ese valor por mínima cuantía, su tope es por lo menos ese. Solo se calcula si la entidad tiene al menos 10 contratos de mínima cuantía en el año; con menos, el tope no es confiable y la entidad no se revisa.</p>
    <p><strong>La regla.</strong> Dos o más contratos del mismo tipo (suministro, obra...) de la misma entidad al mismo proveedor, firmados en 90 días o menos y dentro del mismo año, cada uno por debajo del tope y que juntos lo pasan. De cada entidad, proveedor y tipo se muestra solo la ventana de 90 días con más plata.</p>
    <p><strong>Qué se deja por fuera.</strong> La prestación de servicios (contratos de personas que se renuevan cada pocos meses de forma normal) y los contratos interadministrativos.</p>
    <p><strong>Código.</strong> <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py">pipeline/cargar_gold.py</a>, tabla <code>contratos_partidos</code>, con sus pruebas en <code>tests/test_gold.py</code>.</p>
  </div>
  <details class="fuentes">
    <summary>Preguntas frecuentes</summary>
    <p><strong>¿Un caso aquí es un delito?</strong> No. Es un patrón que vale la pena revisar. Hay compras que se hacen por partes con buenas razones: un suministro que se pide cada mes, o necesidades que aparecieron en momentos distintos. Para saberlo hay que leer los contratos.</p>
    <p><strong>¿Por qué no aparecen todos los municipios?</strong> Porque en algunos no hubo casos, y porque las entidades con menos de 10 contratos de mínima cuantía al año no se revisan: sin eso no hay cómo estimar su tope.</p>
    <p><strong>¿Por qué «Persona natural» sin nombre?</strong> Porque el radar no publica nombres de personas. Los contratos sí son públicos en SECOP.</p>
    <p><strong>Encontré un error, ¿qué hago?</strong> Abre un reporte en el <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/issues">repositorio del proyecto</a>. Los errores corregidos quedan en la <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/docs/bitacora.md">bitácora de casos</a>.</p>
  </details>
  <details class="fuentes">
    <summary>Cómo citar</summary>
    ${comoCitar("posibles contratos partidos en Urabá")}
  </details>
</section>

<div>${otrasAlertas("./contratos-partidos")}</div>
