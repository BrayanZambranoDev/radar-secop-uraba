---
title: Un solo oferente en Urabá
---

```js
import {ANIO_TITULAR, ANIOS, MUNICIPIOS, fmt, pct, millones, milMillones, fecha, entidadLimpia, nombre, suma, lista, segmentos, selector, enlaceCSV, comoCitar, encabezado, barrasEtiquetadas, leyenda, otrasAlertas, enlaceImagen} from "./components/comun.js";

const procesos = FileAttachment("data/un_solo_oferente.json").json();
const resumen = FileAttachment("data/oferente_por_municipio.json").json();
const meta = FileAttachment("data/meta.json").json();
```

```js
const CORTE = fecha(meta.corte);
const TODA = "Toda Urabá";
const MIN_PROCESOS = 20; // solo para los textos; la regla está en pipeline/cargar_gold.py (MIN_PROCESOS_COMPARABLE)
const URL_PROCESOS = "https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt";

// SECOP escribe la misma modalidad de varias formas; aquí quedan cinco nombres.
function modalidadCorta(m) {
  const t = m.toLowerCase();
  if (t.includes("nima cuant")) return "Mínima cuantía";
  if (t.includes("subasta")) return "Subasta inversa";
  if (t.includes("menor cuant")) return "Selección abreviada de menor cuantía";
  if (t.includes("concurso")) return "Concurso de méritos";
  if (t.includes("licitaci")) return "Licitación pública";
  return m;
}

// Los nombres de procedimiento llegan a tener 400 caracteres; el completo está en SECOP y en el CSV.
const corto = (t) => (t.length > 140 ? `${t.slice(0, 140).replace(/\s+\S*$/, "")}…` : t);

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
const delLugar = (filas) => (esToda ? filas : filas.filter((d) => nombre(d.ciudad) === muni));

const filasAnio = delLugar(resumen).filter((d) => d.anio === anio);
const nProcesos = suma(filasAnio, "procesos");
const nUnSolo = suma(filasAnio, "un_solo");
const valorUnSolo = suma(filasAnio, "valor_un_solo");
const noComparable = !esToda && filasAnio.length > 0 && !filasAnio[0].comparable;

// En el tiempo: Urabá suma todos los municipios; el elegido, solo en sus años comparables.
const serieUraba = ANIOS.map((a) => {
  const f = resumen.filter((d) => d.anio === a);
  return {anio: a, pct: suma(f, "un_solo") / suma(f, "procesos")};
});
const serieMuni = esToda
  ? []
  : delLugar(resumen).filter((d) => ANIOS.includes(d.anio) && d.comparable).sort((a, b) => a.anio - b.anio)
      .map((d) => ({anio: d.anio, pct: d.pct_un_solo}));
const aniosFuera = esToda ? [] : ANIOS.filter((a) => !serieMuni.some((d) => d.anio === a));

// Procesos del lugar y año, sin los de dato inconsistente.
const delAnio = delLugar(procesos).filter((d) => d.anio === anio && d.resultado !== "Dato inconsistente");
const porModalidad = d3.rollups(delAnio, (v) => ({procesos: v.length, un_solo: v.filter((d) => d.resultado === "Un solo oferente").length}), (d) => modalidadCorta(d.modalidad_de_contratacion))
  .map(([modalidad, r]) => ({modalidad, ...r, pct: r.un_solo / r.procesos}))
  .sort((a, b) => b.procesos - a.procesos);
const unSolo = delAnio.filter((d) => d.resultado === "Un solo oferente").sort((a, b) => b.valor_total_adjudicacion - a.valor_total_adjudicacion);
const masComun = porModalidad[0];

const csvSerie = resumen.filter((d) => ANIOS.includes(d.anio)).map((d) => ({
  municipio: nombre(d.ciudad),
  anio: d.anio,
  procesos_competitivos: d.procesos,
  con_un_solo_oferente: d.un_solo,
  pct_un_solo: +d.pct_un_solo.toFixed(4),
  valor_adjudicado_un_solo: d.valor_un_solo,
  comparable: d.comparable
}));
const csvProcesos = unSolo.map((d) => ({
  anio,
  municipio: nombre(d.ciudad),
  entidad: entidadLimpia(d.entidad),
  modalidad: d.modalidad_de_contratacion,
  procedimiento: d.nombre_del_procedimiento,
  precio_base: d.precio_base,
  valor_adjudicado: d.valor_total_adjudicacion,
  enlace_secop: d.urlproceso
}));
```

<div>${encabezado("./un-solo-oferente")}</div>

<section class="pagina-cabeza">
  <p class="migas"><a href="./">Inicio</a> / Alertas</p>
  <h1>Un solo oferente</h1>
  <p class="contexto">Cuando una entidad pública abre un proceso competitivo (una licitación, una subasta, una selección abreviada o una mínima cuantía), espera que varias empresas se presenten y gane la mejor oferta. Si solo llega una, la competencia no ocurrió: la entidad termina contratando con el único que se presentó.</p>
  <p class="contexto">La ley permite adjudicar con una sola oferta si cumple los requisitos, y a veces simplemente no hay más interesados. Pero cuando pasa una y otra vez, puede ser señal de pliegos hechos a la medida de alguien o de procesos poco difundidos. Es una de las alertas más usadas en el mundo para revisar contratación pública.</p>
  <p class="firma">Actualizado el ${fecha(meta.construido)} · Datos de SECOP II con corte al ${CORTE} · <a href="#como-se-mide">Cómo se mide</a></p>
</section>

<section class="cifras" aria-label="Cifras del municipio y año elegidos">
  <div class="cifras-barra">
    ${controlMuni}
    ${controlAnio}
  </div>
  <div class="cifras-fila">
    <div class="dato"><div class="valor">${!nProcesos ? "Sin datos" : noComparable ? "No se compara" : pct(nUnSolo / nProcesos)}</div><div class="etiqueta">${noComparable ? `${fmt.format(nUnSolo)} de ${fmt.format(nProcesos)} procesos con una sola oferta; con tan pocos procesos el porcentaje engaña` : `de los procesos competitivos de ${lugar} en ${anio}${parcial} recibieron una sola oferta`}</div></div>
    <div class="dato"><div class="valor">${fmt.format(nUnSolo)} de ${fmt.format(nProcesos)}</div><div class="etiqueta">procesos competitivos adjudicados con una sola oferta</div></div>
    <div class="dato"><div class="valor">${valorUnSolo >= 1e9 ? milMillones(valorUnSolo) : millones(valorUnSolo)}</div><div class="etiqueta">adjudicados en esos procesos</div></div>
  </div>
</section>

<section class="bloque" id="tiempo">
  <p class="antetitulo">En el tiempo</p>
  <h2>${esToda ? "Cómo ha cambiado la competencia en los procesos de Urabá desde 2021" : `${muni} frente al total de Urabá, 2021 a 2026`}</h2>
  <p class="bajada">Porcentaje de procesos competitivos adjudicados con una sola oferta. ${esToda ? "Elige un municipio arriba para compararlo con el total." : ""}</p>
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
      Plot.dot(serieMuni, {x: "anio", y: "pct", fill: "var(--accent)", r: 4, tip: true, title: (d) => `${muni}, ${d.anio}: ${pct(d.pct)}`}),
      ancho >= 560 ? Plot.text(serieMuni.slice(-1), {x: "anio", y: "pct", text: () => muni, textAnchor: "start", dx: 9, fill: "var(--accent-texto)", fontWeight: 600}) : null
    ]
  })
));
```

  </div>
  <p class="nota">* 2026 va hasta el ${CORTE}.${aniosFuera.length ? ` ${muni} no aparece ${aniosFuera.length === ANIOS.length ? "en ningún año" : `en ${lista(aniosFuera.map(String))}`}: esos años tuvo menos de ${MIN_PROCESOS} procesos competitivos.` : ""}</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt">SECOP II, Procesos de Contratación</a></span>
    <span class="acciones">${enlaceImagen(`un-solo-oferente_tiempo_${lugar.replaceAll(" ", "_")}.png`)}${enlaceCSV(csvSerie, "un_solo_oferente_municipios_2021_2026.csv")}</span>
  </div>
</section>

<section class="bloque" id="modalidad">
  <p class="antetitulo">Por modalidad</p>
  <h2>${masComun ? `En ${lugar}, la modalidad más usada en ${anio} fue ${masComun.modalidad.toLowerCase()}, y ${pct(masComun.pct)} de esos procesos tuvo un solo oferente` : `Un solo oferente por modalidad en ${lugar}, ${anio}`}</h2>
  <p class="bajada">Porcentaje de procesos con una sola oferta en cada modalidad competitiva, ${lugar}, ${anio}${parcial}. Al lado, cuántos procesos hubo.</p>
  <div class="lienzo">

```js
display(
  !porModalidad.length
    ? html`<p class="nota">No hay procesos competitivos adjudicados en ${lugar} en ${anio}.</p>`
    : resize((ancho) =>
        barrasEtiquetadas({
          datos: porModalidad,
          clave: (d) => d.modalidad,
          valor: "pct",
          maximo: 1,
          fondo: true,
          nombre: (d) => d.modalidad,
          cifra: (d) => `${pct(d.pct)} · ${fmt.format(d.un_solo)} de ${fmt.format(d.procesos)}`,
          color: (d) => (d.pct >= 0.5 ? "var(--accent)" : "var(--bar)"),
          titulo: (d) => `${d.modalidad}: ${fmt.format(d.un_solo)} de ${fmt.format(d.procesos)} procesos con una sola oferta`,
          ancho
        })
      )
);
```

  </div>
  <p class="nota">En color, las modalidades donde la mitad o más de los procesos tuvo una sola oferta. Con pocos procesos, un porcentaje alto puede ser casualidad: mira el número de al lado.</p>
</section>

<section class="bloque" id="procesos">
  <p class="antetitulo">Los procesos</p>
  <h2>${unSolo.length ? `Los ${Math.min(10, unSolo.length)} procesos de mayor valor con un solo oferente en ${lugar}, ${anio}` : `Procesos con un solo oferente en ${lugar}, ${anio}`}</h2>
  <p class="bajada">Cada uno abre en SECOP, donde están los pliegos, la oferta y el contrato. ${unSolo.length > 10 ? `El CSV trae los ${fmt.format(unSolo.length)}.` : ""}</p>
  <div class="lienzo">

```js
display(
  !unSolo.length
    ? html`<p class="nota">No hay procesos con un solo oferente en ${lugar} en ${anio}.</p>`
    : html`<ol class="lista-procesos">
        ${unSolo.slice(0, 10).map((d) => html`<li>
          <a href=${d.urlproceso} target="_blank" rel="noopener">
            <span class="fila-arriba"><span>${entidadLimpia(d.entidad)}</span><span class="cifra-fila">${millones(d.valor_total_adjudicacion)}</span></span>
            <span class="fila-abajo">${esToda ? `${nombre(d.ciudad)} · ` : ""}${modalidadCorta(d.modalidad_de_contratacion)} · ${corto(d.nombre_del_procedimiento)}</span>
          </a>
        </li>`)}
      </ol>`
);
```

  </div>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt">SECOP II, Procesos de Contratación</a></span>
    ${unSolo.length ? enlaceCSV(csvProcesos, `un_solo_oferente_${lugar.replaceAll(" ", "_")}_${anio}.csv`) : ""}
  </div>
</section>

<section class="bloque" id="como-se-mide">
  <p class="antetitulo">Método</p>
  <h2>Cómo se mide</h2>
  <div class="texto">
    <p><strong>De dónde salen los datos.</strong> SECOP II, Procesos de Contratación, publicado por Colombia Compra Eficiente en datos.gov.co. Se toman los procesos de las entidades con sede en los 11 municipios de Urabá, por año de publicación. Se actualiza cada lunes.</p>
    <p><strong>Qué procesos cuentan.</strong> Solo los competitivos (licitación pública, selección abreviada, subasta inversa, mínima cuantía y concurso de méritos) y solo los adjudicados: uno que sigue abierto todavía puede recibir ofertas. La contratación directa no entra, porque ahí no se espera competencia; tiene <a href="./contratacion-directa">su propia página</a>.</p>
    <p><strong>Qué es "una sola oferta".</strong> Que el campo de proveedores únicos que respondieron al proceso diga 1. Si dice 0 y el proceso se adjudicó, el dato está mal en SECOP: esos procesos se dejan aparte y no cuentan en ningún porcentaje.</p>
    <p><strong>Cuándo un municipio no se compara.</strong> Si ese año tuvo menos de ${MIN_PROCESOS} procesos competitivos. Con 4 procesos, uno solo mueve el porcentaje 25 puntos.</p>
    <p><strong>Código.</strong> <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py">pipeline/cargar_gold.py</a>, tablas <code>un_solo_oferente</code> y <code>oferente_por_municipio</code>, con sus pruebas en <code>tests/test_gold.py</code>.</p>
  </div>
  <details class="fuentes">
    <summary>Preguntas frecuentes</summary>
    <p><strong>¿Un proceso con un solo oferente es ilegal?</strong> No. La ley permite adjudicarlo si la oferta cumple. La alerta sirve para ver dónde pasa seguido y revisar esos procesos con calma.</p>
    <p><strong>¿Por qué la mínima cuantía tiene tantos?</strong> Son contratos pequeños, con plazos cortos, y a muchos proveedores no les llama la atención presentarse. Por eso conviene comparar dentro de la misma modalidad y no solo el total.</p>
    <p><strong>¿Por qué 2026 se ve distinto?</strong> Porque el año no ha terminado: los datos van hasta el ${CORTE}.</p>
    <p><strong>Encontré un error, ¿qué hago?</strong> Abre un reporte en el <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/issues">repositorio del proyecto</a>. Los errores corregidos quedan en la <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/docs/bitacora.md">bitácora de casos</a>.</p>
  </details>
  <details class="fuentes">
    <summary>Cómo citar</summary>
    ${comoCitar("un solo oferente en Urabá")}
  </details>
</section>

<div>${otrasAlertas("./un-solo-oferente")}</div>
