---
title: Radar SECOP Urabá
---

```js
const directa = FileAttachment("data/contratacion_directa.json").json();
const oferente = FileAttachment("data/un_solo_oferente.json").json();
const meta = FileAttachment("data/meta.json").json();
const uraba = FileAttachment("data/uraba_municipios.geojson").json(); // límites DANE, MGN 2025
```

```js
const ANIO_TITULAR = 2025; // último año completo
const ANIOS = [2021, 2022, 2023, 2024, 2025, 2026]; // antes de 2021 casi nadie publicaba en SECOP II
const MIN_CONTRATOS = 50; // con menos, el porcentaje de un municipio no es comparable
const MIN_VALOR = 1e9; // ni con menos de 1.000 millones sin prestación de servicios
const MUNICIPIOS = ["Apartadó", "Arboletes", "Carepa", "Chigorodó", "Murindó", "Mutatá", "Necoclí", "San Juan de Urabá", "San Pedro de Urabá", "Turbo", "Vigía del Fuerte"];

const fmt = new Intl.NumberFormat("es-CO", {maximumFractionDigits: 0});
const pct = (x) => `${fmt.format(x * 100)} %`;
const millones = (x) => `$${fmt.format(x / 1e6)} millones`;
const milMillones = (x) => `$${fmt.format(x / 1e9)} mil millones`;
const fecha = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString("es-CO", {day: "numeric", month: "long", year: "numeric"});
const CORTE = fecha(meta.corte); // última fecha de firma en los datos

// Nombres de entidades como vienen de SECOP (mayúsculas, sin tildes) -> legibles.
const TILDES = {Alcaldia: "Alcaldía", Apartado: "Apartadó", Necocli: "Necoclí", Chigorodo: "Chigorodó", Murindo: "Murindó", Mutata: "Mutatá", Uraba: "Urabá", Institucion: "Institución", Recreacion: "Recreación", Personeria: "Personería", Corporacion: "Corporación", Asociacion: "Asociación", Ciudadania: "Ciudadanía", Direccion: "Dirección", Batallon: "Batallón", Jose: "José", Maria: "María", Florez: "Flórez", Narvaez: "Narváez", Antioqueno: "Antioqueño"};
const SIGLAS = new Set(["ASOATRATO", "ASOMURA", "INPEC", "SENA", "CTAPT", "A.S.P.C"]);
const PREPOSICIONES = new Set(["de", "del", "para", "y", "e"]);
const ARTICULOS = new Set(["la", "las", "el", "los"]); // en minúscula solo después de preposición: "para el", pero "La Paz"
function entidadLimpia(crudo) {
  const t = crudo.replace(/\/+$/, "").trim();
  const muni = t.match(/^(?:ALCALDIA MUNICIPIO DE|ALCALDIA MUNICIPAL|MUNICIPIO DE|DISTRITO DE)\s+(.+)$/i);
  const base = muni ? `ALCALDIA DE ${muni[1]}` : t;
  const palabras = base.split(/\s+/);
  return palabras
    .map((w, i) => {
      if (SIGLAS.has(w)) return w;
      const low = w.toLowerCase();
      if (low === "no") return "No.";
      if (i > 0 && PREPOSICIONES.has(low)) return low;
      if (i > 0 && ARTICULOS.has(low) && PREPOSICIONES.has(palabras[i - 1].toLowerCase())) return low;
      const cap = low.charAt(0).toUpperCase() + low.slice(1);
      return TILDES[cap] ?? cap;
    })
    .join(" ");
}
const nombre = (c) => c.replace(/ De /g, " de ").replace(/Del /g, "del ").replace(/Uraba$/, "Urabá");
const suma = (filas, campo) => filas.reduce((s, d) => s + (d[campo] ?? 0), 0);
const lista = (xs) => (xs.length > 1 ? `${xs.slice(0, -1).join(", ")} y ${xs.at(-1)}` : xs.join(""));
const shareDirecto = (filas) => suma(filas, "valor_directo_sin_prestacion") / suma(filas, "valor_sin_prestacion");

// Botones segmentados (año, gráfico/tabla). Devuelven un elemento con .value para Generators.input.
function segmentos(opciones, inicial, etiqueta) {
  const el = html`<div class="segmentos" role="group" aria-label=${etiqueta}>${opciones.map(
    (o) => html`<button type="button" aria-pressed=${String(o === inicial)}>${o}</button>`
  )}</div>`;
  el.value = inicial;
  el.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    el.value = opciones[[...el.children].indexOf(b)];
    for (const x of el.children) x.setAttribute("aria-pressed", x === b);
    el.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return el;
}

// CSV para descargar: mismas cifras que se ven, con encabezados claros.
function enlaceCSV(filas, archivo) {
  const cols = Object.keys(filas[0] ?? {});
  const celda = (v) => (typeof v === "string" && /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v ?? "");
  const texto = [cols.join(","), ...filas.map((f) => cols.map((c) => celda(f[c])).join(","))].join("\n");
  const url = URL.createObjectURL(new Blob(["﻿" + texto], {type: "text/csv;charset=utf-8"}));
  return html`<a class="accion" href=${url} download=${archivo}>Descargar CSV</a>`;
}

const tituloShare = shareDirecto(directa.filter((d) => d.anio === ANIO_TITULAR));
// Municipios donde lo directo pasó de dos terceras partes en el año del titular (para el texto de contexto).
const altos = directa
  .filter((d) => d.anio === ANIO_TITULAR && d.contratos >= MIN_CONTRATOS && d.valor_sin_prestacion >= MIN_VALOR && d.pct_valor_directo > 2 / 3)
  .map((d) => nombre(d.ciudad));
// Mapa de la portada: misma regla de color que el gráfico (bermellón = 50 % o más directo).
// Etiquetas en una columna a la derecha con línea guía (los municipios del eje bananero son pequeños y juntos).
function mapaUraba(anioMapa, ancho) {
  const datos = new Map(
    directa
      .filter((d) => d.anio === anioMapa && d.contratos >= MIN_CONTRATOS && d.valor_sin_prestacion >= MIN_VALOR)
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

const controlAnio = segmentos(ANIOS, ANIO_TITULAR, "Año");
const controlVista = segmentos(["Gráfico", "Tabla"], "Gráfico", "Vista");
```

```js
const anio = Generators.input(controlAnio);
const vista = Generators.input(controlVista);
```

```js
const delAnio = directa.filter((d) => d.anio === anio);
const parcial = anio === 2026 ? ` (hasta el ${CORTE})` : "";

const competitivos = oferente.filter((d) => d.anio === anio && d.resultado !== "Dato inconsistente");
const unSolo = competitivos.filter((d) => d.resultado === "Un solo oferente");
const topUnSolo = [...unSolo].sort((a, b) => b.valor_total_adjudicacion - a.valor_total_adjudicacion).slice(0, 6);

const porMunicipio = delAnio
  .filter((d) => d.contratos >= MIN_CONTRATOS && d.valor_sin_prestacion >= MIN_VALOR)
  .map((d) => ({municipio: nombre(d.ciudad), pct: d.pct_valor_directo ?? 0, contratos: d.contratos, valor_sin_prestacion: d.valor_sin_prestacion, valor_directo: d.valor_directo_sin_prestacion}))
  .sort((a, b) => b.pct - a.pct);
const enGrafico = new Set(porMunicipio.map((d) => d.municipio));
const pocos = MUNICIPIOS.filter((m) => !enGrafico.has(m));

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

<header class="top">
  <a class="marca" href="./">Radar SECOP Urabá</a>
  <nav>
    <a href="#panel">Datos</a>
    <a href="#metodo">Método</a>
    <a class="boton" href="https://github.com/BrayanZambranoDev/radar-secop-uraba">Ver el código</a>
  </nav>
</header>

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

<div class="escena">
<section class="panel" id="panel">
  <div class="panel-barra">
    <span>Contratación pública</span>
    ${controlAnio}
  </div>
  <div class="panel-cuerpo">
    <aside class="panel-lado">
      <div class="dato"><div class="valor">${milMillones(suma(delAnio, "valor_total"))}</div><div class="etiqueta">contratados en ${anio}${parcial}</div></div>
      <div class="dato"><div class="valor">${pct(shareDirecto(delAnio))}</div><div class="etiqueta">del valor por contratación directa, sin prestación de servicios</div></div>
      <div class="dato"><div class="valor">${fmt.format(unSolo.length)} de ${fmt.format(competitivos.length)}</div><div class="etiqueta">procesos competitivos tuvieron un solo oferente</div></div>
    </aside>
    <div class="panel-centro">
      <div class="cabeza">
        <div>
          <h2>Contratación directa por municipio, ${anio}</h2>
          <p class="bajada">Porcentaje del valor contratado sin proceso competitivo.</p>
        </div>
        ${controlVista}
      </div>

```js
display(
  vista === "Tabla"
    ? html`<table class="tabla">
        <thead><tr><th>Municipio</th><th>Directo</th><th>Valor directo</th><th>Contratos</th></tr></thead>
        <tbody>${porMunicipio.map((d) => html`<tr><td>${d.municipio}</td><td>${pct(d.pct)}</td><td>${millones(d.valor_directo)}</td><td>${fmt.format(d.contratos)}</td></tr>`)}</tbody>
      </table>`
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
              title: (d) => `${d.municipio}: ${pct(d.pct)} del valor (${fmt.format(d.contratos)} contratos)`
            }),
            Plot.text(porMunicipio, {x: "pct", y: "municipio", text: (d) => pct(d.pct), textAnchor: "start", dx: 8, fill: "var(--ink)"})
          ]
        })
      )
);
```

  <p class="nota">En color, donde la mitad o más del valor fue directo. ${pocos.length ? `${lista(pocos)} no se muestran: en ${anio} tienen menos de ${MIN_CONTRATOS} contratos o menos de 1.000 millones sin prestación de servicios, muy poco para comparar.` : ""}</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    ${enlaceCSV(csvMunicipios, `contratacion_directa_${anio}.csv`)}
  </div>
    </div>
    <div class="panel-lista">
      <h2>Un solo oferente, ${anio}</h2>
      <p class="bajada">Procesos competitivos de mayor valor con una sola oferta. Cada uno abre en SECOP.</p>
      <ol>
        ${topUnSolo.map((d) => html`<li>
          <a href=${d.urlproceso} target="_blank" rel="noopener">
            <span class="fila-arriba"><span>${entidadLimpia(d.entidad)}</span><span class="cifra-fila">${millones(d.valor_total_adjudicacion)}</span></span>
            <span class="fila-abajo">${nombre(d.ciudad)} · ${d.modalidad_de_contratacion}</span>
          </a>
        </li>`)}
      </ol>
      <div class="pie-grafico">
        <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt">SECOP II, Procesos</a></span>
        ${enlaceCSV(csvUnSolo, `un_solo_oferente_${anio}.csv`)}
      </div>
    </div>
  </div>
</section>
</div>

<section class="seccion" id="metodo">
  <h2>Método</h2>
  <p>Se toman los contratos de SECOP II de todas las entidades públicas con sede en los 11 municipios de Urabá, desde 2021 (antes casi no se publicaba en SECOP II). La contratación directa se mide sin la prestación de servicios, porque esa casi siempre se contrata de forma directa y taparía lo demás. La contratación directa es legal en los casos que define la ley: el indicador muestra cuánto pesa, no si cada contrato está bien o mal hecho.</p>
  <p>Un proceso competitivo tiene un solo oferente cuando solo una empresa presentó oferta. Los nombres de personas naturales no se publican. ${ANIOS.at(-1)} va hasta el ${CORTE}.</p>
  <p class="nota">Datos: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a> y <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Procesos-de-Contrataci-n/p6dx-8zbt">SECOP II, Procesos de Contratación</a>, Colombia Compra Eficiente, licencia CC BY-SA 4.0. Límites municipales: <a href="https://geoportal.dane.gov.co/">DANE, Marco Geoestadístico Nacional 2025</a>.</p>
</section>
