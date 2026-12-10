// Piezas comunes de todas las páginas del radar: formatos, nombres, controles y gráficos.
import * as Plot from "npm:@observablehq/plot";
import {html} from "npm:htl";

export const ANIO_TITULAR = 2025; // último año completo

export const MIN_CONTRATOS = 50; // solo para los textos; la regla está en pipeline/cargar_gold.py (MIN_CONTRATOS_COMPARABLE)

export const ANIOS = [2021, 2022, 2023, 2024, 2025, 2026]; // antes de 2021 casi nadie publicaba en SECOP II

export const MUNICIPIOS = ["Apartadó", "Arboletes", "Carepa", "Chigorodó", "Murindó", "Mutatá", "Necoclí", "San Juan de Urabá", "San Pedro de Urabá", "Turbo", "Vigía del Fuerte"];

export const fmt = new Intl.NumberFormat("es-CO", {maximumFractionDigits: 0});
export const pct = (x) => `${fmt.format(x * 100)} %`;
export const millones = (x) => `$${fmt.format(x / 1e6)} millones`;
export const milMillones = (x) => `$${fmt.format(x / 1e9)} mil millones`;
export const fecha = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString("es-CO", {day: "numeric", month: "long", year: "numeric"});

// Nombres de entidades como vienen de SECOP (mayúsculas, sin tildes) -> legibles.
export const TILDES = {Alcaldia: "Alcaldía", Apartado: "Apartadó", Necocli: "Necoclí", Chigorodo: "Chigorodó", Murindo: "Murindó", Mutata: "Mutatá", Uraba: "Urabá", Institucion: "Institución", Recreacion: "Recreación", Personeria: "Personería", Corporacion: "Corporación", Asociacion: "Asociación", Ciudadania: "Ciudadanía", Direccion: "Dirección", Batallon: "Batallón", Jose: "José", Maria: "María", Florez: "Flórez", Narvaez: "Narváez", Antioqueno: "Antioqueño"};
export const SIGLAS = new Set(["ASOATRATO", "ASOMURA", "INPEC", "SENA", "CTAPT", "A.S.P.C"]);
export const PREPOSICIONES = new Set(["de", "del", "para", "y", "e"]);
export const ARTICULOS = new Set(["la", "las", "el", "los"]); // en minúscula solo después de preposición: "para el", pero "La Paz"
export function entidadLimpia(crudo) {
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
export const nombre = (c) => c.replace(/ De /g, " de ").replace(/Del /g, "del ").replace(/Uraba$/, "Urabá");
export const suma = (filas, campo) => filas.reduce((s, d) => s + (d[campo] ?? 0), 0);
export const lista = (xs) => (xs.length > 1 ? `${xs.slice(0, -1).join(", ")} y ${xs.at(-1)}` : xs.join(""));

export const shareDirecto = (filas) => suma(filas, "valor_directo_sin_prestacion") / suma(filas, "valor_sin_prestacion");

// Botones segmentados (año, gráfico/tabla). Devuelven un elemento con .value para Generators.input.
// Estado en el enlace (como Our World in Data): ?municipio=Turbo&anio=2025.
// Así un enlace compartido abre con la misma selección. Solo se escribe lo que
// difiere del valor inicial de la página, para que los enlaces queden cortos.
function desdeURL(param, opciones, inicial) {
  const v = param && new URLSearchParams(location.search).get(param);
  return opciones.find((o) => String(o) === v) ?? inicial;
}

function guardarEnURL(param, valor, inicial) {
  if (!param) return;
  const url = new URL(location.href);
  if (valor === inicial) url.searchParams.delete(param);
  else url.searchParams.set(param, valor);
  history.replaceState(null, "", url);
}

export function segmentos(opciones, inicial, etiqueta, param) {
  const valor = desdeURL(param, opciones, inicial);
  const el = html`<div class="segmentos" role="group" aria-label=${etiqueta}>${opciones.map(
    (o) => html`<button type="button" aria-pressed=${String(o === valor)}>${o}</button>`
  )}</div>`;
  el.value = valor;
  el.addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    el.value = opciones[[...el.children].indexOf(b)];
    for (const x of el.children) x.setAttribute("aria-pressed", x === b);
    guardarEnURL(param, el.value, inicial);
    el.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return el;
}

// CSV para descargar: mismas cifras que se ven, con encabezados claros.
export function enlaceCSV(filas, archivo) {
  const cols = Object.keys(filas[0] ?? {});
  const celda = (v) => (typeof v === "string" && /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v ?? "");
  const texto = [cols.join(","), ...filas.map((f) => cols.map((c) => celda(f[c])).join(","))].join("\n");
  const url = URL.createObjectURL(new Blob(["﻿" + texto], {type: "text/csv;charset=utf-8"}));
  return html`<a class="accion" href=${url} download=${archivo}><span class="ico ico-descarga" aria-hidden="true"></span>Descargar CSV</a>`;
}

export const URL_WEB = "https://brayanzambranodev.github.io/radar-secop-uraba/";
export const URL_CODIGO = "https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py";

// Línea en el tiempo: el total en bermellón, los municipios en gris. Eje en %, 0 a 100.
export function lineaTiempo({total, municipios = [], ancho, etiquetaTotal}) {
  return Plot.plot({
    width: ancho,
    height: 300,
    marginLeft: 44,
    marginRight: 70,
    marginTop: 16,
    style: {background: "transparent", color: "var(--ink-3)", fontSize: "12px"},
    x: {domain: [ANIOS[0], ANIOS.at(-1)], tickFormat: (a) => (a === 2026 ? "2026*" : String(a)), ticks: ANIOS, label: null},
    y: {domain: [0, 1], tickFormat: (v) => `${fmt.format(v * 100)} %`, ticks: 5, grid: true, label: null},
    marks: [
      Plot.line(municipios, {x: "anio", y: "pct", z: "municipio", stroke: "var(--line-2)", strokeWidth: 1.5}),
      Plot.dot(municipios, {x: "anio", y: "pct", fill: "var(--line-2)", r: 2.5, tip: true, title: (d) => `${d.municipio}, ${d.anio}: ${pct(d.pct)}`}),
      Plot.line(total.filter((d) => d.pct != null), {x: "anio", y: "pct", stroke: "var(--accent)", strokeWidth: 2.5}),
      Plot.dot(total.filter((d) => d.pct != null), {x: "anio", y: "pct", fill: "var(--accent)", r: 4, tip: true, title: (d) => `${etiquetaTotal}, ${d.anio}: ${pct(d.pct)}`}),
      Plot.text(total.filter((d) => d.pct != null).slice(-1), {x: "anio", y: "pct", text: () => etiquetaTotal, textAnchor: "start", dx: 9, fill: "var(--accent)", fontWeight: 600})
    ]
  });
}

export function comoCitar(tema) {
  return html`<p><strong>Cómo citar:</strong> Zambrano, B. (2026). <em>Radar SECOP Urabá: ${tema}</em>. Datos de SECOP II, Colombia Compra Eficiente. ${URL_WEB}</p>`;
}

// Si un municipio-año entra a las comparaciones lo decide el pipeline (columna comparable del gold).
export const comparable = (d) => d.comparable;

// Encabezado de todas las páginas; "actual" marca la página abierta en el menú.
// En celular el menú pasa a una segunda fila que se desliza de lado (sin menú hamburguesa:
// todas las secciones quedan a la vista y a un toque).
export const SECCIONES = [
  ["./contratacion-directa", "Contratación directa"],
  ["./un-solo-oferente", "Un solo oferente"],
  ["./concentracion-proveedores", "Concentración"],
  ["./contratos-partidos", "Contratos partidos"],
  ["./sobre", "Sobre el proyecto"]
];

export function encabezado(actual) {
  const nav = html`<nav class="secciones" aria-label="Secciones">${SECCIONES.map(
    ([href, texto]) => html`<a href=${href} aria-current=${actual === href ? "page" : null}>${texto}</a>`
  )}</nav>`;
  // Deja la sección abierta a la vista cuando el menú se desliza (celular).
  requestAnimationFrame(() => {
    const activo = nav.querySelector("[aria-current]");
    if (activo && nav.scrollWidth > nav.clientWidth) nav.scrollLeft = activo.offsetLeft - nav.clientWidth / 2 + activo.offsetWidth / 2;
  });
  return html`<header class="top">
    <a class="marca" href="./"><svg class="logo" viewBox="0 0 16 16" aria-hidden="true"><rect x="1" y="8" width="3" height="7"/><rect x="6.5" y="5" width="3" height="10"/><rect class="logo-alerta" x="12" y="1" width="3" height="14"/></svg>Radar SECOP Urabá</a>
    ${nav}
    <a class="boton" href="https://github.com/BrayanZambranoDev/radar-secop-uraba">Ver el código</a>
  </header>`;
}

// Lista desplegable con el mismo contrato que segmentos(): un elemento con .value.
export function selector(opciones, inicial, etiqueta, param) {
  const valor = desdeURL(param, opciones, inicial);
  const el = html`<label class="selector"><span>${etiqueta}</span><select>${opciones.map(
    (o) => html`<option selected=${o === valor}>${o}</option>`
  )}</select></label>`;
  const sel = el.querySelector("select");
  el.value = valor;
  sel.addEventListener("change", () => {
    el.value = sel.value;
    guardarEnURL(param, el.value, inicial);
    el.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return el;
}

// Barras con el nombre a la izquierda y la cifra a la derecha en la misma línea, y la
// barra debajo a todo el ancho. Sirve igual en computador y en celular: nada se sale.
export function barrasEtiquetadas({datos, clave, valor, maximo, nombre, cifra, color, titulo, fondo = false, ancho}) {
  const fila = 46;
  return Plot.plot({
    width: ancho,
    height: datos.length * fila + 6,
    marginLeft: 0,
    marginRight: 0,
    marginTop: 18,
    marginBottom: 6,
    style: {background: "transparent", color: "var(--ink-2)", fontSize: "13px"},
    x: {domain: [0, maximo], axis: null},
    y: {domain: datos.map(clave), axis: null, paddingInner: 0.1},
    marks: [
      fondo ? Plot.barX(datos, {x: maximo, y: clave, fill: "var(--track)", insetTop: 20, insetBottom: 6, rx: 2}) : null,
      Plot.barX(datos, {x: valor, y: clave, fill: color, insetTop: 20, insetBottom: 6, rx: 2, tip: true, title: titulo}),
      Plot.text(datos, {x: 0, y: clave, text: nombre, textAnchor: "start", dy: -12, fill: "var(--ink)", fontWeight: 500, lineWidth: (ancho * 0.62) / 13, textOverflow: "ellipsis-end"}),
      Plot.text(datos, {x: maximo, y: clave, text: cifra, textAnchor: "end", dy: -12, fill: "var(--ink-2)"})
    ]
  });
}

// Leyenda en HTML para gráficos de varias series: en pantallas angostas reemplaza
// las etiquetas al final de cada línea, que no caben.
export function leyenda(series) {
  return html`<div class="leyenda">${series.map(([texto, colorVar]) => html`<span class="clave"><i style=${`background: ${colorVar}`}></i>${texto}</span>`)}</div>`;
}

// Al final de cada alerta, las demás (como "Related" en Our World in Data).
const ALERTAS = [
  ["./contratacion-directa", "Contratación directa", "Cuánta plata se entrega sin competencia."],
  ["./un-solo-oferente", "Un solo oferente", "Procesos con competencia a los que llegó una sola oferta."],
  ["./concentracion-proveedores", "Concentración de proveedores", "Cuánto se llevan los proveedores más grandes de cada municipio."],
  ["./contratos-partidos", "Posibles contratos partidos", "Contratos pequeños que juntos pasan el tope de mínima cuantía."]
];

export function otrasAlertas(actual) {
  return html`<section class="bloque otras" aria-label="Otras alertas">
    <p class="antetitulo">Otras alertas</p>
    <div class="otras-lista">${ALERTAS.filter(([href]) => href !== actual).map(
      ([href, titulo, texto]) => html`<a class="otra" href=${href}><strong>${titulo}</strong><span>${texto}</span></a>`
    )}</div>
  </section>`;
}

// Descarga del gráfico como PNG, con título y fuente, como en Our World in Data.
// El SVG de Plot usa variables CSS y las fuentes de la página; al pasarlo a imagen
// se copian los estilos ya calculados y se incrustan las fuentes.
export function enlaceImagen(archivo) {
  const boton = html`<button type="button" class="accion"><span class="ico ico-descarga" aria-hidden="true"></span>Descargar imagen</button>`;
  boton.addEventListener("click", async () => {
    const seccion = boton.closest("section");
    const original = seccion?.querySelector(".lienzo svg");
    if (!original) return;
    const ancho = original.clientWidth;
    const alto = original.clientHeight;
    const css = getComputedStyle(document.documentElement);
    const color = (v) => css.getPropertyValue(v).trim();

    const copia = original.cloneNode(true);
    const origen = [original, ...original.querySelectorAll("*")];
    [copia, ...copia.querySelectorAll("*")].forEach((el, i) => {
      const cs = getComputedStyle(origen[i]);
      for (const p of ["fill", "stroke", "stroke-width", "font-family", "font-size", "font-weight", "opacity"]) el.style.setProperty(p, cs.getPropertyValue(p));
    });
    copia.removeAttribute("class");

    const fuentes = [...document.styleSheets].flatMap((h) => { try { return [...h.cssRules]; } catch { return []; } })
      .filter((r) => r instanceof CSSFontFaceRule).map((r) => r.cssText).join("\n");
    const titulo = seccion.querySelector("h2")?.textContent.trim() ?? "";
    const fuente = seccion.querySelector(".pie-grafico span")?.textContent.trim() ?? "";
    const margen = 32;
    const lineas = partirTexto(titulo, Math.floor((ancho) / 13));
    const arriba = margen + lineas.length * 32 + 16;
    const total = {w: ancho + margen * 2, h: arriba + alto + 64};
    const esc = (t) => t.replace(/&/g, "&amp;").replace(/</g, "&lt;");
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${total.w}" height="${total.h}">
      <style>${fuentes}</style>
      <rect width="100%" height="100%" fill="${color("--bg")}"/>
      ${lineas.map((l, i) => `<text x="${margen}" y="${margen + 26 + i * 32}" font-family="Sofia Sans Condensed" font-weight="800" font-size="28" fill="${color("--ink")}">${esc(l)}</text>`).join("")}
      <g transform="translate(${margen},${arriba})">${new XMLSerializer().serializeToString(copia)}</g>
      <text x="${margen}" y="${total.h - 28}" font-family="Instrument Sans" font-size="13" fill="${color("--ink-3")}">${esc(fuente)} · Radar SECOP Urabá · ${location.href.split("#")[0]}</text>
    </svg>`;
    const img = new Image();
    img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
    await img.decode();
    const lienzo = document.createElement("canvas");
    lienzo.width = total.w * 2;
    lienzo.height = total.h * 2;
    const ctx = lienzo.getContext("2d");
    ctx.scale(2, 2);
    ctx.drawImage(img, 0, 0);
    const a = document.createElement("a");
    a.download = archivo;
    a.href = lienzo.toDataURL("image/png");
    a.click();
  });
  return boton;
}

function partirTexto(texto, maximo) {
  const lineas = [];
  let actual = "";
  for (const palabra of texto.split(/\s+/)) {
    if ((actual + " " + palabra).trim().length > maximo && actual) {
      lineas.push(actual);
      actual = palabra;
    } else actual = (actual + " " + palabra).trim();
  }
  if (actual) lineas.push(actual);
  return lineas;
}
