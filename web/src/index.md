---
title: Radar SECOP Urabá
---

```js
import {ANIO_TITULAR, ANIOS, MUNICIPIOS, fmt, pct, millones, milMillones, fecha, entidadLimpia, nombre, suma, lista, shareDirecto, comparable, segmentos, enlaceCSV, URL_WEB, URL_CODIGO, MIN_CONTRATOS, lineaTiempo, comoCitar, encabezado} from "./components/comun.js";

const directa = FileAttachment("data/contratacion_directa.json").json();
const oferente = FileAttachment("data/un_solo_oferente.json").json();
const meta = FileAttachment("data/meta.json").json();
const uraba = FileAttachment("data/uraba_municipios.geojson").json(); // límites DANE, MGN 2025
```

```js
const CORTE = fecha(meta.corte); // última fecha de firma en los datos

const tituloShare = shareDirecto(directa.filter((d) => d.anio === ANIO_TITULAR));
// Municipios donde lo directo pasó de dos terceras partes en el año del titular (para el texto de contexto).
const altos = directa
  .filter((d) => d.anio === ANIO_TITULAR && comparable(d) && d.pct_valor_directo > 2 / 3)
  .map((d) => nombre(d.ciudad));
// Mapa de la portada: misma regla de color que el gráfico (bermellón = 50 % o más directo).
// Etiquetas en una columna a la derecha con línea guía (los municipios del eje bananero son pequeños y juntos).
function mapaUraba(anioMapa, ancho) {
  const datos = new Map(
    directa
      .filter((d) => d.anio === anioMapa && comparable(d))
      .map((d) => [nombre(d.ciudad), d.pct_valor_directo ?? 0])
  );
  const estado = (m) => (!datos.has(m) ? "pocos" : datos.get(m) >= 0.5 ? "alto" : "bajo");
  const relleno = {alto: "var(--accent)", bajo: "var(--bar)", pocos: "var(--pocos)"};

  const SEP = 36; // alto de cada etiqueta (dos líneas) más aire
  const alto = Math.max(Math.round(ancho * 1.2), uraba.features.length * SEP + 24);
  const columna = Math.min(150, ancho * 0.4); // ancho de la columna de etiquetas
  const proy = d3.geoMercator().fitExtent([[4, 8], [ancho - columna - 16, alto - 8]], uraba);
  const camino = d3.geoPath(proy);

  // Posición de cada etiqueta: a la altura de su municipio, separadas al menos SEP px.
  const etiquetas = uraba.features
    .map((f) => ({f, m: f.properties.municipio, c: camino.centroid(f)}))
    .sort((a, b) => a.c[1] - b.c[1]);
  let ultimo = -Infinity;
  for (const e of etiquetas) e.y = ultimo = Math.max(e.c[1], ultimo + SEP);
  const exceso = ultimo - (alto - 14);
  if (exceso > 0) for (const e of etiquetas) e.y -= exceso;
  // Si al subir alguna quedó encima de la anterior, se reparten de nuevo desde arriba.
  for (let k = 1; k < etiquetas.length; k++) etiquetas[k].y = Math.max(etiquetas[k].y, etiquetas[k - 1].y + SEP);
  const xEtiqueta = ancho - columna;

  const svg = d3.create("svg").attr("viewBox", [0, 0, ancho, alto]).attr("width", ancho).attr("height", alto)
    .attr("role", "img").attr("aria-label", `Mapa de Urabá: contratación directa por municipio en ${anioMapa}`);
  svg.append("g").selectAll("path").data(uraba.features).join("path")
    .attr("d", camino).attr("fill", (f) => relleno[estado(f.properties.municipio)])
    .attr("stroke", "var(--bg)").attr("stroke-width", 1.5)
    .append("title").text((f) => {
      const m = f.properties.municipio;
      return datos.has(m) ? `${m}: ${pct(datos.get(m))} directo` : `${m}: muy pocos contratos para comparar`;
    });
  const g = svg.append("g").attr("font-size", 12);
  g.selectAll("path").data(etiquetas).join("path")
    .attr("d", (e) => `M${e.c[0]},${e.c[1]}H${(e.c[0] + xEtiqueta) / 2}L${xEtiqueta - 6},${e.y}`)
    .attr("fill", "none").attr("stroke", "var(--line-2)").attr("stroke-width", 1);
  g.selectAll("circle").data(etiquetas).join("circle")
    .attr("cx", (e) => e.c[0]).attr("cy", (e) => e.c[1]).attr("r", 2).attr("fill", "var(--ink)");
  const t = g.selectAll("text").data(etiquetas).join("text").attr("x", xEtiqueta).attr("y", (e) => e.y).attr("dy", "0.32em");
  t.append("tspan").attr("fill", "var(--ink)").attr("font-weight", 600).text((e) => e.m);
  t.append("tspan").attr("x", xEtiqueta).attr("dy", "1.2em").attr("fill", (e) => (estado(e.m) === "alto" ? "var(--accent)" : "var(--ink-3)"))
    .attr("font-weight", (e) => (estado(e.m) === "alto" ? 600 : 400))
    .text((e) => (datos.has(e.m) ? `${pct(datos.get(e.m))} directo` : "pocos contratos"));
  return svg.node();
}

const controlAnio = segmentos(ANIOS, ANIO_TITULAR, "Año", "anio");
const controlVista = segmentos(["Gráfico", "En el tiempo", "Tabla"], "Gráfico", "Vista de contratación directa");
const controlVistaOf = segmentos(["Lista", "En el tiempo"], "Lista", "Vista de un solo oferente");

// Evolución 2021-2026: total de Urabá y cada municipio (solo los años en que es comparable).
const serieUraba = ANIOS.map((a) => ({anio: a, pct: shareDirecto(directa.filter((d) => d.anio === a))}));
const serieMunicipios = directa.filter((d) => ANIOS.includes(d.anio) && comparable(d)).sort((a, b) => a.anio - b.anio).map((d) => ({anio: d.anio, municipio: nombre(d.ciudad), pct: d.pct_valor_directo ?? 0}));
const serieOferente = ANIOS.map((a) => {
  const comp = oferente.filter((d) => d.anio === a && d.resultado !== "Dato inconsistente");
  return {anio: a, pct: comp.length ? comp.filter((d) => d.resultado === "Un solo oferente").length / comp.length : null, procesos: comp.length};
});

```

```js
const anio = Generators.input(controlAnio);
const vista = Generators.input(controlVista);
const vistaOf = Generators.input(controlVistaOf);
```

```js
const delAnio = directa.filter((d) => d.anio === anio);
const parcial = anio === 2026 ? ` (hasta el ${CORTE})` : "";

const competitivos = oferente.filter((d) => d.anio === anio && d.resultado !== "Dato inconsistente");
const unSolo = competitivos.filter((d) => d.resultado === "Un solo oferente");
const shareUnSolo = competitivos.length ? unSolo.length / competitivos.length : 0;
const topUnSolo = [...unSolo].sort((a, b) => b.valor_total_adjudicacion - a.valor_total_adjudicacion).slice(0, 6);

const porMunicipio = delAnio
  .filter(comparable)
  .map((d) => ({municipio: nombre(d.ciudad), pct: d.pct_valor_directo ?? 0, contratos: d.contratos, valor_sin_prestacion: d.valor_sin_prestacion, valor_directo: d.valor_directo_sin_prestacion}))
  .sort((a, b) => b.pct - a.pct);
const enGrafico = new Set(porMunicipio.map((d) => d.municipio));
const pocos = MUNICIPIOS.filter((m) => !enGrafico.has(m));
const primero = porMunicipio[0];
const sobreMitad = porMunicipio.filter((d) => d.pct >= 0.5).length;

const csvMunicipios = porMunicipio.map((d) => ({
  anio,
  municipio: d.municipio,
  contratos: d.contratos,
  valor_sin_prestacion: d.valor_sin_prestacion,
  valor_directo_sin_prestacion: d.valor_directo,
  pct_directo: +d.pct.toFixed(4)
}));
const csvUnSolo = unSolo.map((d) => ({
  anio,
  municipio: nombre(d.ciudad),
  entidad: entidadLimpia(d.entidad),
  entidad_secop: d.entidad,
  modalidad: d.modalidad_de_contratacion,
  precio_base: d.precio_base,
  valor_adjudicado: d.valor_total_adjudicacion,
  enlace_secop: d.urlproceso
}));
```

<div>${encabezado("")}</div>

<section class="hero">
  <div class="hero-texto">
  <h1>${fmt.format(tituloShare * 100)} de cada 100 pesos contratados en Urabá se entregaron de forma directa</h1>
  <p class="contexto">En Colombia, la regla general es que las entidades públicas escojan a sus contratistas en procesos donde compiten varios oferentes. La contratación directa es la excepción, y la ley dice en qué casos se permite. En Urabá, en ${ANIO_TITULAR}, esa excepción se llevó casi la mitad de la plata${altos.length ? `; en ${lista(altos)} pasó de dos terceras partes` : ""}. Las cifras no incluyen la prestación de servicios.</p>
  <p class="firma">Por Brayan Zambrano · Actualizado el ${fecha(meta.construido)} · Datos de SECOP II con corte al ${CORTE} · <a href="#metodo">Cómo se mide</a></p>
  </div>
  <figure class="hero-mapa">
    ${resize((ancho) => mapaUraba(ANIO_TITULAR, Math.min(ancho, 460)))}
    <figcaption>
      <span class="clave"><i style="background: var(--accent)"></i>50 % o más directo</span>
      <span class="clave"><i style="background: var(--bar)"></i>Menos de 50 %</span>
      <span class="clave"><i style="background: var(--pocos)"></i>Muy pocos contratos</span>
      <span class="fuente-mapa">Contratación directa sin prestación de servicios, ${ANIO_TITULAR}. Límites: DANE, MGN 2025.</span>
    </figcaption>
  </figure>
</section>

<section class="cifras" aria-label="Cifras del año">
  <div class="cifras-barra">
    <span>Urabá en cifras, ${anio}${parcial}</span>
    ${controlAnio}
  </div>
  <div class="cifras-fila">
    <div class="dato"><div class="valor">${milMillones(suma(delAnio, "valor_total"))}</div><div class="etiqueta">en contratos firmados por entidades públicas de los 11 municipios</div></div>
    <div class="dato"><div class="valor">${pct(shareDirecto(delAnio))}</div><div class="etiqueta">de ese valor se contrató de forma directa, sin contar la prestación de servicios</div></div>
    <div class="dato"><div class="valor">${fmt.format(unSolo.length)} de ${fmt.format(competitivos.length)}</div><div class="etiqueta">procesos competitivos recibieron una sola oferta</div></div>
  </div>
</section>

<section class="bloque" id="directa">
  <p class="antetitulo">Contratación directa</p>
  <div class="cabeza">
    <h2>${primero ? `En ${anio}, ${primero.municipio} entregó ${pct(primero.pct)} de su contratación de forma directa` : `Contratación directa por municipio, ${anio}`}</h2>
    ${controlVista}
  </div>
  <p class="bajada">${vista === "En el tiempo" ? "Porcentaje del valor contratado sin proceso competitivo, 2021 a 2026. En bermellón, el total de Urabá; en gris, cada municipio en los años con datos suficientes." : `Porcentaje del valor contratado sin proceso competitivo, por municipio. ${sobreMitad ? `${sobreMitad} de ${porMunicipio.length} municipios pasaron de la mitad.` : ""}`}</p>
  <div class="lienzo">

```js
display(
  vista === "Tabla"
    ? html`<table class="tabla">
        <thead><tr><th>Municipio</th><th>Directo</th><th>Valor directo</th><th>Contratos</th></tr></thead>
        <tbody>${porMunicipio.map((d) => html`<tr><td>${d.municipio}</td><td>${pct(d.pct)}</td><td>${millones(d.valor_directo)}</td><td>${fmt.format(d.contratos)}</td></tr>`)}</tbody>
      </table>`
    : vista === "En el tiempo"
    ? resize((ancho) => lineaTiempo({total: serieUraba, municipios: serieMunicipios, ancho, etiquetaTotal: "Urabá"}))
    : resize((ancho) =>
        Plot.plot({
          width: ancho,
          height: porMunicipio.length * 34 + 10,
          marginLeft: 136,
          marginRight: 48,
          marginTop: 0,
          marginBottom: 10,
          style: {background: "transparent", color: "var(--ink-2)", fontSize: "13px"},
          x: {domain: [0, 1], axis: null},
          y: {domain: porMunicipio.map((d) => d.municipio), label: null, tickSize: 0, tickPadding: 12},
          marks: [
            Plot.barX(porMunicipio, {x: 1, y: "municipio", fill: "var(--track)", insetTop: 10, insetBottom: 10, rx: 2}),
            Plot.barX(porMunicipio, {
              x: "pct",
              y: "municipio",
              fill: (d) => (d.pct >= 0.5 ? "var(--accent)" : "var(--bar)"),
              insetTop: 10,
              insetBottom: 10,
              rx: 2,
              tip: true,
              title: (d) => `${d.municipio}: ${pct(d.pct)} del valor (${fmt.format(d.contratos)} contratos)`
            }),
            Plot.text(porMunicipio, {x: "pct", y: "municipio", text: (d) => pct(d.pct), textAnchor: "start", dx: 8, fill: "var(--ink)"})
          ]
        })
      )
);
```

  </div>
  <p class="nota">${vista === "En el tiempo" ? `* 2026 va hasta el ${CORTE}.` : `En color, donde la mitad o más del valor fue directo. ${pocos.length ? `${lista(pocos)} no se muestran: en ${anio} tienen menos de ${MIN_CONTRATOS} contratos, menos de 1.000 millones sin prestación de servicios o la mitad o más de su contratación por régimen especial.` : ""}`}</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    ${enlaceCSV(csvMunicipios, `contratacion_directa_${anio}.csv`)}
  </div>
  <details class="fuentes">
    <summary>Fuentes y procesamiento</summary>
    <p><strong>Datos:</strong> SECOP II, Contratos Electrónicos (Colombia Compra Eficiente, datos.gov.co), contratos de entidades con sede en los 11 municipios de Urabá. Se actualiza cada lunes.</p>
    <p><strong>Cálculo:</strong> valor de los contratos con modalidad «Contratación directa» dividido por el valor de todos los contratos del municipio en el año (por fecha de firma). Se excluye la prestación de servicios en ambos lados, porque casi siempre es directa por ley y taparía lo demás.</p>
    <p><strong>Comparabilidad:</strong> un municipio entra al gráfico solo si ese año tiene al menos ${MIN_CONTRATOS} contratos y 1.000 millones sin prestación de servicios, y si menos de la mitad de su valor va por régimen especial. El régimen especial (hospitales, empresas de servicios públicos y otras entidades con reglas propias) tampoco es competitivo: un municipio donde casi todo va por ahí saldría con 0 % de contratación directa sin que eso signifique más competencia. Pasa, por ejemplo, con Arboletes entre 2022 y 2024.</p>
    <p><strong>Código:</strong> <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py">pipeline/cargar_gold.py</a>, tabla <code>contratacion_directa</code>.</p>
    ${comoCitar("contratación directa por municipio")}
  </details>
  <a class="ver-mas" href="./contratacion-directa">Ver la página completa: por entidad, en el tiempo y método</a>
</section>

<section class="bloque" id="oferente">
  <p class="antetitulo">Un solo oferente</p>
  <div class="cabeza">
    <h2>${competitivos.length ? `En ${anio}, ${fmt.format(Math.round(shareUnSolo * 10))} de cada 10 procesos competitivos recibieron una sola oferta` : `Un solo oferente, ${anio}`}</h2>
    ${controlVistaOf}
  </div>
  <p class="bajada">${vistaOf === "En el tiempo" ? "Porcentaje de procesos competitivos adjudicados con una sola oferta, 2021 a 2026." : "Cuando se abre un proceso para que compitan varios y solo llega una oferta, la competencia no ocurrió. Estos son los de mayor valor; cada uno abre en SECOP."}</p>
  <div class="lienzo">

```js
display(
  vistaOf === "En el tiempo"
    ? resize((ancho) => lineaTiempo({total: serieOferente, ancho, etiquetaTotal: "Urabá"}))
    : html`<ol class="lista-procesos">
        ${topUnSolo.map((d) => html`<li>
          <a href=${d.urlproceso} target="_blank" rel="noopener">
            <span class="fila-arriba"><span>${entidadLimpia(d.entidad)}</span><span class="cifra-fila">${millones(d.valor_total_adjudicacion)}</span></span>
            <span class="fila-abajo">${nombre(d.ciudad)} · ${d.modalidad_de_contratacion}</span>
          </a>
        </li>`)}
      </ol>`
);
```

  </div>
  ${vistaOf === "En el tiempo" ? html`<p class="nota">* 2026 va hasta el ${CORTE}.</p>` : ""}
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt">SECOP II, Procesos de Contratación</a></span>
    ${enlaceCSV(csvUnSolo, `un_solo_oferente_${anio}.csv`)}
  </div>
  <details class="fuentes">
    <summary>Fuentes y procesamiento</summary>
    <p><strong>Datos:</strong> SECOP II, Procesos de Contratación (Colombia Compra Eficiente, datos.gov.co), procesos de entidades con sede en Urabá, por año de publicación.</p>
    <p><strong>Cálculo:</strong> se cuentan los procesos adjudicados en modalidades competitivas (licitación, subasta inversa, menor cuantía, mínima cuantía y concurso de méritos). «Un solo oferente» es cuando solo un proveedor presentó oferta. Los procesos abiertos no cuentan, porque todavía pueden recibir ofertas, y los que dicen 0 oferentes pero salen adjudicados se dejan aparte como dato inconsistente.</p>
    <p><strong>Código:</strong> <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py">pipeline/cargar_gold.py</a>, tabla <code>un_solo_oferente</code>.</p>
    ${comoCitar("procesos con un solo oferente")}
  </details>
  <a class="ver-mas" href="./un-solo-oferente">Ver la página completa: por municipio, por modalidad y método</a>
</section>

<section class="seccion" id="metodo">
  <h2>Método</h2>
  <p>Se toman los contratos de SECOP II de todas las entidades públicas con sede en los 11 municipios de Urabá, desde 2021 (antes casi no se publicaba en SECOP II). La contratación directa se mide sin la prestación de servicios, porque esa casi siempre se contrata de forma directa y taparía lo demás. La contratación directa es legal en los casos que define la ley: el indicador muestra cuánto pesa, no si cada contrato está bien o mal hecho.</p>
  <p>Un proceso competitivo tiene un solo oferente cuando solo una empresa presentó oferta. Los nombres de personas naturales no se publican. ${ANIOS.at(-1)} va hasta el ${CORTE}.</p>
  <p class="nota">Datos: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a> y <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt">SECOP II, Procesos de Contratación</a>, Colombia Compra Eficiente, licencia CC BY-SA 4.0. Límites municipales: <a href="https://geoportal.dane.gov.co/">DANE, Marco Geoestadístico Nacional 2025</a>.</p>
</section>
