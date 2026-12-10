const SITIO = "https://brayanzambranodev.github.io/radar-secop-uraba/";
const DESCRIPCION = "Contratación pública de los 11 municipios de Urabá con datos abiertos de SECOP II: contratación directa, un solo oferente, concentración de proveedores y posibles contratos partidos.";
// Descripción de cada página para buscadores y para la vista previa al compartir.
const DESCRIPCIONES = {
  "/concentracion-proveedores": "Cuánta plata de cada municipio de Urabá se llevan sus proveedores más grandes, año por año, con datos de SECOP II.",
  "/contratacion-directa": "Cuánta plata entregan de forma directa, sin competencia, las entidades públicas de los 11 municipios de Urabá. Por municipio, por entidad y en el tiempo, con datos de SECOP II.",
  "/contratos-partidos": "Contratos pequeños de la misma entidad al mismo proveedor que juntos pasan el tope de mínima cuantía, en los 11 municipios de Urabá. Cada caso con sus contratos en SECOP II.",
  "/privacidad": "Qué datos usa el Radar SECOP Urabá, cuáles no publica y qué pasa cuando visitas la página: sin cookies, sin rastreo y sin nombres de personas naturales.",
  "/sobre": "Qué es el Radar SECOP Urabá, cómo funciona por dentro, sus principios y sus límites.",
  "/un-solo-oferente": "Procesos de contratación con competencia que terminaron con una sola oferta en los 11 municipios de Urabá. Por municipio, por modalidad y en el tiempo, con datos de SECOP II."
};

export default {
  title: "Radar SECOP Urabá",
  root: "src",
  style: "style.css",
  // Sin la fuente que Framework trae por defecto desde Google Fonts: la web no llama a terceros.
  globalStylesheets: [],
  sidebar: false,
  toc: false,
  pager: false,
  search: false,
  header: "",
  footer: 'Datos: SECOP II, Colombia Compra Eficiente (datos.gov.co). Proyecto independiente, sin afiliación con ninguna entidad. · <a href="./privacidad">Privacidad y datos</a>',
  interpreters: {".py": ["python"]},
  lang: "es",
  // Vista previa al compartir (WhatsApp, LinkedIn) y descripción para buscadores, por página:
  // la descripción sale de DESCRIPCIONES y la imagen de src/og/<página>.png
  // (web/og/generar_og.py). favicon y og/ los copia a dist web/copiar_estaticos.mjs.
  head: ({title, path}) => {
    const pagina = path.replace(/^\//, "").replace(/^index$/, "") || "";
    const url = `${SITIO}${pagina}`;
    const imagen = `${SITIO}og/${pagina || "portada"}.png`;
    const descripcion = DESCRIPCIONES[path] ?? DESCRIPCION;
    return `<script>document.documentElement.lang = "es";</script>
<link rel="icon" href="./favicon.svg" type="image/svg+xml">
<meta name="description" content="${descripcion}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Radar SECOP Urabá">
<meta property="og:title" content="${title && title !== "Radar SECOP Urabá" ? `${title} | Radar SECOP Urabá` : "Radar SECOP Urabá"}">
<meta property="og:description" content="${descripcion}">
<meta property="og:url" content="${url}">
<meta property="og:image" content="${imagen}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">`;
  }
};
