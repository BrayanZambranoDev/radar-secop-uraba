---
title: Contratación directa en Urabá
---

```js
import {ANIO_TITULAR, ANIOS, MUNICIPIOS, MIN_CONTRATOS, fmt, pct, millones, milMillones, fecha, entidadLimpia, nombre, suma, lista, shareDirecto, comparable, segmentos, enlaceCSV, URL_CODIGO, comoCitar, encabezado, selector, barrasEtiquetadas, leyenda, otrasAlertas, enlaceImagen} from "./components/comun.js";

const directa = FileAttachment("data/contratacion_directa.json").json();
const entidades = FileAttachment("data/directa_por_entidad.json").json();
const meta = FileAttachment("data/meta.json").json();
```

```js
const CORTE = fecha(meta.corte);
const TODA = "Toda Urabá";


const controlMuni = selector([TODA, ...MUNICIPIOS], TODA, "Municipio", "municipio");
const controlAnio = segmentos(ANIOS, ANIO_TITULAR, "Año", "anio");
const controlVistaEnt = segmentos(["Gráfico", "Tabla"], "Gráfico", "Vista por entidad", "vista");
```

```js
const muni = Generators.input(controlMuni);
const anio = Generators.input(controlAnio);
const vistaEnt = Generators.input(controlVistaEnt);
```

```js
const esToda = muni === TODA;
const delMuni = esToda ? directa : directa.filter((d) => nombre(d.ciudad) === muni);
const filaAnio = delMuni.filter((d) => d.anio === anio);
const parcial = anio === 2026 ? ` (hasta el ${CORTE})` : "";
const share = shareDirecto(filaAnio);
const valorDirecto = suma(filaAnio, "valor_directo_sin_prestacion");
const contratosDirectos = suma(filaAnio, "contratos_directos_sin_prestacion");
const noComparable = !esToda && filaAnio.length > 0 && !filaAnio[0].comparable;

// Serie en el tiempo: Urabá siempre; el municipio elegido, solo en los años comparables.
const serieUraba = ANIOS.map((a) => ({anio: a, pct: shareDirecto(directa.filter((d) => d.anio === a)), serie: TODA}));
const serieMuni = esToda
  ? []
  : delMuni.filter((d) => ANIOS.includes(d.anio) && comparable(d)).sort((a, b) => a.anio - b.anio)
      .map((d) => ({anio: d.anio, pct: d.pct_valor_directo ?? 0, serie: muni}));
const aniosFuera = esToda ? [] : ANIOS.filter((a) => !serieMuni.some((d) => d.anio === a));

const porEntidad = entidades
  .filter((d) => d.anio === anio && (esToda || nombre(d.ciudad) === muni) && d.valor_directo_sin_prestacion > 0)
  .sort((a, b) => b.valor_directo_sin_prestacion - a.valor_directo_sin_prestacion)
  .map((d) => ({
    entidad: entidadLimpia(d.entidad),
    municipio: nombre(d.ciudad),
    valor_directo: d.valor_directo_sin_prestacion,
    valor_sin_prestacion: d.valor_sin_prestacion,
    pct: d.pct_valor_directo ?? 0,
    contratos_directos: d.contratos_directos_sin_prestacion
  }));
const top = porEntidad.slice(0, 10);
const primera = porEntidad[0];
const partePrimera = primera ? primera.valor_directo / suma(porEntidad, "valor_directo") : 0;

const csvSerie = directa.filter((d) => ANIOS.includes(d.anio)).map((d) => ({
  municipio: nombre(d.ciudad),
  anio: d.anio,
  contratos: d.contratos,
  valor_sin_prestacion: d.valor_sin_prestacion,
  valor_directo_sin_prestacion: d.valor_directo_sin_prestacion,
  pct_directo: d.pct_valor_directo == null ? null : +d.pct_valor_directo.toFixed(4),
  comparable: d.comparable
}));
const csvEntidades = porEntidad.map((d) => ({anio, ...d, pct: +d.pct.toFixed(4)}));
const lugar = esToda ? "Urabá" : muni;
```

<div>${encabezado("./contratacion-directa")}</div>

<section class="pagina-cabeza">
  <p class="migas"><a href="./">Inicio</a> / Alertas</p>
  <h1>Contratación directa</h1>
  <p class="contexto">En Colombia, las entidades públicas deben escoger a sus contratistas en procesos abiertos, donde varios oferentes compiten por el mismo contrato. La contratación directa es la excepción: la entidad escoge al contratista sin esa competencia. La ley la permite en casos puntuales, como la urgencia manifiesta, los contratos entre entidades públicas o cuando solo existe un posible proveedor.</p>
  <p class="contexto">Que un contrato sea directo no lo hace irregular. Pero cuando una entidad entrega por esta vía una parte grande de su plata año tras año, vale la pena mirar por qué. Por eso los observatorios de contratación del mundo la siguen como señal de alerta.</p>
  <p class="firma">Actualizado el ${fecha(meta.construido)} · Datos de SECOP II con corte al ${CORTE} · <a href="#como-se-mide">Cómo se mide</a></p>
</section>

<section class="cifras" aria-label="Cifras del municipio y año elegidos">
  <div class="cifras-barra">
    ${controlMuni}
    ${controlAnio}
  </div>
  <div class="cifras-fila">
    <div class="dato"><div class="valor">${!filaAnio.length ? "Sin datos" : noComparable ? "No se compara" : pct(share)}</div><div class="etiqueta">${noComparable ? `${pct(share)} del valor de ${lugar} en ${anio} fue directo, pero con tan pocos datos o tanto régimen especial esa cifra engaña` : `del valor contratado en ${lugar} en ${anio}${parcial} fue directo, sin contar la prestación de servicios`}</div></div>
    <div class="dato"><div class="valor">${valorDirecto >= 1e9 ? milMillones(valorDirecto) : millones(valorDirecto)}</div><div class="etiqueta">entregados de forma directa</div></div>
    <div class="dato"><div class="valor">${fmt.format(contratosDirectos)}</div><div class="etiqueta">contratos directos, sin contar la prestación de servicios</div></div>
  </div>
  ${noComparable ? html`<p class="nota">En ${anio}, ${muni} tiene muy pocos contratos o casi todo va por régimen especial, así que este porcentaje no se compara con los demás municipios. <a href="#como-se-mide">Por qué</a>.</p>` : ""}
</section>

<section class="bloque" id="tiempo">
  <p class="antetitulo">En el tiempo</p>
  <h2>${esToda ? "Cómo ha cambiado la contratación directa en Urabá desde 2021" : `${muni} frente al total de Urabá, 2021 a 2026`}</h2>
  <p class="bajada">Porcentaje del valor contratado de forma directa, sin prestación de servicios. ${esToda ? "Elige un municipio arriba para compararlo con el total." : ""}</p>
  <div class="lienzo">

```js
// En pantallas angostas no caben las etiquetas al final de cada línea: va una leyenda.
if (!esToda && width < 600) display(leyenda([[muni, "var(--accent)"], ["Urabá", "var(--bar)"]]));
```

```js
display(resize((ancho) =>
  Plot.plot({
    width: ancho,
    height: 300,
    marginLeft: 44,
    marginRight: ancho < 560 ? 12 : 130,
    marginTop: 16,
    style: {background: "transparent", color: "var(--ink-3)", fontSize: "12px"},
    x: {domain: [ANIOS[0], ANIOS.at(-1)], tickFormat: (a) => (a === 2026 ? "2026*" : String(a)), ticks: ANIOS, label: null},
    y: {domain: [0, 1], tickFormat: (v) => `${fmt.format(v * 100)} %`, ticks: 5, grid: true, label: null},
    marks: [
      Plot.line(serieUraba, {x: "anio", y: "pct", stroke: esToda ? "var(--accent)" : "var(--bar)", strokeWidth: esToda ? 2.5 : 2}),
      Plot.dot(serieUraba, {x: "anio", y: "pct", fill: esToda ? "var(--accent)" : "var(--bar)", r: 3.5, tip: true, title: (d) => `Urabá, ${d.anio}: ${pct(d.pct)}`}),
      ancho >= 560 ? Plot.text(serieUraba.slice(-1), {x: "anio", y: "pct", text: () => "Urabá", textAnchor: "start", dx: 9, fill: esToda ? "var(--accent-texto)" : "var(--ink-3)", fontWeight: 600}) : null,
      Plot.line(serieMuni, {x: "anio", y: "pct", stroke: "var(--accent)", strokeWidth: 2.5}),
      Plot.dot(serieMuni, {x: "anio", y: "pct", fill: "var(--accent)", r: 4, tip: true, title: (d) => `${d.serie}, ${d.anio}: ${pct(d.pct)}`}),
      ancho >= 560 ? Plot.text(serieMuni.slice(-1), {x: "anio", y: "pct", text: (d) => d.serie, textAnchor: "start", dx: 9, fill: "var(--accent-texto)", fontWeight: 600}) : null
    ]
  })
));
```

  </div>
  <p class="nota">* 2026 va hasta el ${CORTE}.${aniosFuera.length ? ` ${muni} no aparece ${aniosFuera.length === ANIOS.length ? "en ningún año" : `en ${lista(aniosFuera.map(String))}`}: esos años tiene menos de ${MIN_CONTRATOS} contratos, menos de 1.000 millones sin prestación de servicios o la mitad o más por régimen especial.` : ""}</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    <span class="acciones">${enlaceImagen(`contratacion-directa_tiempo_${lugar.replaceAll(" ", "_")}.png`)}${enlaceCSV(csvSerie, "contratacion_directa_municipios_2021_2026.csv")}</span>
  </div>
</section>

<section class="bloque" id="entidades">
  <p class="antetitulo">Por entidad</p>
  <div class="cabeza">
    <h2>${primera ? `En ${anio}, ${primera.entidad} concentró ${pct(partePrimera)} de la contratación directa de ${lugar}` : `Contratación directa por entidad en ${lugar}, ${anio}`}</h2>
    ${controlVistaEnt}
  </div>
  <p class="bajada">Valor contratado de forma directa por cada entidad pública${esToda ? "" : ` de ${muni}`} en ${anio}${parcial}, sin prestación de servicios. ${porEntidad.length > top.length ? `Se muestran las ${top.length} de mayor valor; el CSV trae las ${porEntidad.length}.` : ""}</p>
  <div class="lienzo">

```js
display(
  !top.length
    ? html`<p class="nota">No hay contratos directos sin prestación de servicios en ${lugar} en ${anio}.</p>`
    : vistaEnt === "Tabla"
    ? html`<table class="tabla">
        <thead><tr><th>Entidad</th>${esToda ? html`<th>Municipio</th>` : ""}<th>Valor directo</th><th>De su contratación</th><th>Contratos directos</th></tr></thead>
        <tbody>${porEntidad.map((d) => html`<tr><td>${d.entidad}</td>${esToda ? html`<td>${d.municipio}</td>` : ""}<td>${millones(d.valor_directo)}</td><td>${pct(d.pct)}</td><td>${fmt.format(d.contratos_directos)}</td></tr>`)}</tbody>
      </table>`
    : resize((ancho) =>
        barrasEtiquetadas({
          datos: top,
          clave: (d) => d.entidad,
          valor: "valor_directo",
          maximo: top[0].valor_directo,
          nombre: (d) => (esToda ? `${d.entidad} · ${d.municipio}` : d.entidad),
          cifra: (d) => `${millones(d.valor_directo)} · ${pct(d.pct)}`,
          color: (d) => (d.pct >= 0.5 ? "var(--accent)" : "var(--bar)"),
          titulo: (d) => `${d.entidad}: ${millones(d.valor_directo)} directo, ${pct(d.pct)} de su contratación (${fmt.format(d.contratos_directos)} contratos)`,
          ancho
        })
      )
);
```

  </div>
  <p class="nota">El largo de la barra es la plata directa. En color, las entidades que entregaron la mitad o más de su propia contratación de forma directa. El porcentaje al lado es sobre la contratación de cada entidad.</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    <span class="acciones">${enlaceImagen(`contratacion-directa_entidades_${anio}.png`)}${enlaceCSV(csvEntidades, `contratacion_directa_entidades_${lugar.replaceAll(" ", "_")}_${anio}.csv`)}</span>
  </div>
</section>

<section class="bloque" id="como-se-mide">
  <p class="antetitulo">Método</p>
  <h2>Cómo se mide</h2>
  <div class="texto">
    <p><strong>De dónde salen los datos.</strong> SECOP II, Contratos Electrónicos, publicado por Colombia Compra Eficiente en datos.gov.co. Se toman los contratos de las entidades públicas con sede en los 11 municipios de Urabá, por fecha de firma. Se actualiza cada lunes.</p>
    <p><strong>Qué se cuenta.</strong> El valor de los contratos con modalidad «Contratación directa» (también la variante «con ofertas») dividido por el valor de todos los contratos del municipio o de la entidad en el año.</p>
    <p><strong>Qué se deja por fuera.</strong> La prestación de servicios, en los dos lados de la división. Casi siempre es directa por ley y es, en buena parte, la nómina de contratistas de la entidad: si se dejara, taparía todo lo demás.</p>
    <p><strong>Cuándo un municipio no se compara.</strong> Si ese año tiene menos de ${MIN_CONTRATOS} contratos, menos de 1.000 millones sin prestación de servicios, o si la mitad o más de su valor va por régimen especial. El régimen especial (hospitales, empresas de servicios públicos y otras entidades con reglas propias) tampoco es competitivo; un municipio donde casi todo va por ahí saldría con 0 % directo sin que eso signifique más competencia. Pasa con Arboletes: es el caso 3 de la <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/docs/bitacora.md">bitácora de casos</a>.</p>
    <p><strong>Entidades con el mismo NIT.</strong> En SECOP, la alcaldía, el concejo y la personería de un municipio suelen registrarse con el mismo NIT. Aquí se separan por nombre, para no sumarle a la personería los contratos de la alcaldía.</p>
    <p><strong>Código.</strong> <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py">pipeline/cargar_gold.py</a>, tablas <code>contratacion_directa</code> y <code>directa_por_entidad</code>, con sus pruebas en <code>tests/test_gold.py</code>.</p>
  </div>
  <details class="fuentes">
    <summary>Preguntas frecuentes</summary>
    <p><strong>¿Un porcentaje alto prueba que hubo corrupción?</strong> No. Muestra dónde mirar. Cada contrato tiene su enlace en SECOP con la justificación que dio la entidad; para saber si estuvo bien hay que leerla.</p>
    <p><strong>¿Por qué no aparece mi municipio en algunos años?</strong> Porque esos años tiene muy pocos contratos o casi todo va por régimen especial, y el porcentaje no sería comparable. Sus cifras sí están en el CSV, con la columna <code>comparable</code>.</p>
    <p><strong>¿Por qué 2026 se ve distinto?</strong> Porque el año no ha terminado: los datos van hasta el ${CORTE}.</p>
    <p><strong>Encontré un error, ¿qué hago?</strong> Abre un reporte en el <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/issues">repositorio del proyecto</a>. Los errores corregidos quedan en la bitácora.</p>
  </details>
  <details class="fuentes">
    <summary>Cómo citar</summary>
    ${comoCitar("contratación directa en Urabá")}
  </details>
</section>

<div>${otrasAlertas("./contratacion-directa")}</div>
