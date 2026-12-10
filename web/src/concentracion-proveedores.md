---
title: Concentración de proveedores en Urabá
---

```js
import {ANIO_TITULAR, ANIOS, MUNICIPIOS, MIN_CONTRATOS, fmt, pct, millones, milMillones, fecha, nombre, lista, segmentos, selector, enlaceCSV, comoCitar, encabezado, barrasEtiquetadas, otrasAlertas, enlaceImagen} from "./components/comun.js";

const top = FileAttachment("data/concentracion_proveedores.json").json();
const resumen = FileAttachment("data/concentracion_por_municipio.json").json();
const meta = FileAttachment("data/meta.json").json();
```

```js
const CORTE = fecha(meta.corte);
const URL_CONTRATOS = "https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h";
const PERSONA = "Persona natural"; // así llega del pipeline (pipeline/publico.py)

// Municipio inicial: el más concentrado entre los comparables del año del titular.
const masConcentrado = resumen
  .filter((d) => d.anio === ANIO_TITULAR && d.comparable)
  .sort((a, b) => b.cuota_tres_primeros - a.cuota_tres_primeros)[0];
const controlMuni = selector(MUNICIPIOS, masConcentrado ? nombre(masConcentrado.ciudad) : MUNICIPIOS[0], "Municipio", "municipio");
const controlAnio = segmentos(ANIOS, ANIO_TITULAR, "Año", "anio");
```

```js
const muni = Generators.input(controlMuni);
const anio = Generators.input(controlAnio);
```

```js
const parcial = anio === 2026 ? ` (hasta el ${CORTE})` : "";
const fila = resumen.find((d) => d.anio === anio && nombre(d.ciudad) === muni);
const noComparable = fila && !fila.comparable;
const lideres = top.filter((d) => d.anio === anio && nombre(d.ciudad) === muni).sort((a, b) => a.puesto - b.puesto);
const hayPersonas = lideres.some((d) => d.proveedor_adjudicado === PERSONA);

const comparables = resumen
  .filter((d) => d.anio === anio && d.comparable)
  .map((d) => ({municipio: nombre(d.ciudad), tres: d.cuota_tres_primeros, primero: d.cuota_primero, proveedores: d.proveedores}))
  .sort((a, b) => b.tres - a.tres);
const fuera = MUNICIPIOS.filter((m) => !comparables.some((d) => d.municipio === m));

const serie = resumen
  .filter((d) => nombre(d.ciudad) === muni && ANIOS.includes(d.anio) && d.comparable)
  .sort((a, b) => a.anio - b.anio)
  .map((d) => ({anio: d.anio, tres: d.cuota_tres_primeros}));

const csvResumen = resumen.filter((d) => ANIOS.includes(d.anio)).map((d) => ({
  municipio: nombre(d.ciudad),
  anio: d.anio,
  contratos: d.contratos,
  proveedores: d.proveedores,
  valor_total: d.valor_total,
  cuota_primero: +d.cuota_primero.toFixed(4),
  cuota_tres_primeros: +d.cuota_tres_primeros.toFixed(4),
  hhi: +d.hhi.toFixed(4),
  comparable: d.comparable
}));
const csvLideres = lideres.map((d) => ({
  municipio: muni,
  anio,
  puesto: d.puesto,
  proveedor: d.proveedor_adjudicado,
  contratos: d.contratos,
  valor: d.valor_total,
  participacion: +d.participacion.toFixed(4)
}));
```

<div>${encabezado("./concentracion-proveedores")}</div>

<section class="pagina-cabeza">
  <p class="migas"><a href="./">Inicio</a> / Alertas</p>
  <h1>Concentración de proveedores</h1>
  <p class="contexto">En un municipio con competencia sana, la plata de los contratos se reparte entre muchos proveedores. Cuando unos pocos se llevan la mayor parte año tras año, la entidad depende de ellos y los demás tienen menos oportunidad de ganar.</p>
  <p class="contexto">Que una empresa gane mucho no es irregular: puede ser la única que hace cierto trabajo en la región, o la que mejor oferta presentó. La concentración es una señal para mirar con más cuidado, no una conclusión. Aquí no se cuentan los contratos entre entidades públicas, que no compiten en el mercado.</p>
  <p class="firma">Actualizado el ${fecha(meta.construido)} · Datos de SECOP II con corte al ${CORTE} · <a href="#como-se-mide">Cómo se mide</a></p>
</section>

<section class="cifras" aria-label="Cifras del municipio y año elegidos">
  <div class="cifras-barra">
    ${controlMuni}
    ${controlAnio}
  </div>
  <div class="cifras-fila">
    <div class="dato"><div class="valor">${!fila ? "Sin datos" : noComparable ? "No se compara" : pct(fila.cuota_tres_primeros)}</div><div class="etiqueta">${!fila ? `${muni} no tiene contratos con proveedores privados en ${anio}` : noComparable ? `${muni} tiene muy pocos contratos en ${anio} para comparar su concentración` : `de la plata contratada en ${muni} en ${anio}${parcial} se la llevaron los 3 proveedores más grandes`}</div></div>
    <div class="dato"><div class="valor">${fila ? pct(fila.cuota_primero) : "-"}</div><div class="etiqueta">se la llevó el primero</div></div>
    <div class="dato"><div class="valor">${fila ? fmt.format(fila.proveedores) : "-"}</div><div class="etiqueta">proveedores distintos, en ${fila ? fmt.format(fila.contratos) : 0} contratos</div></div>
  </div>
</section>

<section class="bloque" id="quienes">
  <p class="antetitulo">Quiénes</p>
  <h2>${lideres.length ? `Los ${lideres.length} proveedores que más plata recibieron en ${muni}, ${anio}` : `Proveedores de ${muni}, ${anio}`}</h2>
  <p class="bajada">Porcentaje de la plata contratada en el municipio que se llevó cada proveedor${parcial}. Sin contratos entre entidades públicas.</p>
  <div class="lienzo">

```js
display(
  !lideres.length
    ? html`<p class="nota">No hay contratos con proveedores privados en ${muni} en ${anio}.</p>`
    : resize((ancho) =>
        barrasEtiquetadas({
          datos: lideres,
          clave: (d) => `${d.puesto}·${d.proveedor_adjudicado}`,
          valor: "participacion",
          maximo: lideres[0].participacion,
          nombre: (d) => `${d.puesto}. ${d.proveedor_adjudicado}`,
          cifra: (d) => `${pct(d.participacion)} · ${millones(d.valor_total)}${ancho >= 560 ? ` · ${fmt.format(d.contratos)} ${d.contratos === 1 ? "contrato" : "contratos"}` : ""}`,
          color: (d) => (d.puesto <= 3 ? "var(--accent)" : "var(--bar)"),
          titulo: (d) => `${d.proveedor_adjudicado}: ${pct(d.participacion)} de la plata, ${millones(d.valor_total)} en ${fmt.format(d.contratos)} contratos`,
          ancho
        })
      )
);
```

  </div>
  <p class="nota">En color, los 3 primeros.${hayPersonas ? " «Persona natural» es un proveedor que contrata con su cédula (por ejemplo, un comerciante): su nombre no se publica aquí, aunque sus contratos sí son públicos en SECOP." : ""}</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    <span class="acciones">${enlaceImagen(`concentracion-proveedores_quienes_${anio}.png`)}${lideres.length ? enlaceCSV(csvLideres, `proveedores_${muni.replaceAll(" ", "_")}_${anio}.csv`) : ""}</span>
  </div>
</section>

<section class="bloque" id="comparacion">
  <p class="antetitulo">Entre municipios</p>
  <h2>${comparables.length ? `En ${anio}, ${comparables[0].municipio} fue el municipio con la contratación más concentrada` : `Concentración por municipio, ${anio}`}</h2>
  <p class="bajada">Parte de la plata que se llevaron los 3 proveedores más grandes de cada municipio${parcial}.</p>
  <div class="lienzo">

```js
display(resize((ancho) =>
  Plot.plot({
    width: ancho,
    height: comparables.length * 34 + 10,
    marginLeft: 136,
    marginRight: 48,
    marginTop: 0,
    marginBottom: 10,
    style: {background: "transparent", color: "var(--ink-2)", fontSize: "13px"},
    x: {domain: [0, 1], axis: null},
    y: {domain: comparables.map((d) => d.municipio), label: null, tickSize: 0, tickPadding: 12},
    marks: [
      Plot.barX(comparables, {x: 1, y: "municipio", fill: "var(--track)", insetTop: 10, insetBottom: 10, rx: 2}),
      Plot.barX(comparables, {x: "tres", y: "municipio", fill: (d) => (d.municipio === muni ? "var(--accent)" : "var(--bar)"), insetTop: 10, insetBottom: 10, rx: 2, tip: true, title: (d) => `${d.municipio}: los 3 primeros se llevaron ${pct(d.tres)}; el primero, ${pct(d.primero)} (${fmt.format(d.proveedores)} proveedores)`}),
      Plot.text(comparables, {x: "tres", y: "municipio", text: (d) => pct(d.tres), textAnchor: "start", dx: 8, fill: "var(--ink)"})
    ]
  })
));
```

  </div>
  <p class="nota">En color, ${muni}.${fuera.length ? ` ${lista(fuera)} no se muestran: en ${anio} tienen menos de ${MIN_CONTRATOS} contratos o menos de 1.000 millones con proveedores privados.` : ""}</p>
</section>

<section class="bloque" id="tiempo">
  <p class="antetitulo">En el tiempo</p>
  <h2>Cuánto se han llevado los 3 primeros en ${muni}, 2021 a 2026</h2>
  <p class="bajada">Solo los años con datos suficientes para comparar.</p>
  <div class="lienzo">

```js
display(
  !serie.length
    ? html`<p class="nota">${muni} no tiene ningún año con datos suficientes.</p>`
    : resize((ancho) =>
        Plot.plot({
          width: ancho,
          height: 260,
          marginLeft: 44,
          marginRight: 40,
          marginTop: 16,
          style: {background: "transparent", color: "var(--ink-3)", fontSize: "12px"},
          x: {domain: [ANIOS[0], ANIOS.at(-1)], tickFormat: (a) => (a === 2026 ? "2026*" : String(a)), ticks: ANIOS, label: null},
          y: {domain: [0, 1], tickFormat: (v) => `${fmt.format(v * 100)} %`, ticks: 5, grid: true, label: null},
          marks: [
            Plot.line(serie, {x: "anio", y: "tres", stroke: "var(--accent)", strokeWidth: 2.5}),
            Plot.dot(serie, {x: "anio", y: "tres", fill: "var(--accent)", r: 4, tip: true, title: (d) => `${muni}, ${d.anio}: ${pct(d.tres)}`})
          ]
        })
      )
);
```

  </div>
  <p class="nota">* 2026 va hasta el ${CORTE}.</p>
  <div class="pie-grafico">
    <span>Fuente: <a href="https://www.datos.gov.co/Gastos-Gubernamentales/SECOP-II-Contratos-Electr-nicos/jbjy-vk9h">SECOP II, Contratos Electrónicos</a></span>
    <span class="acciones">${enlaceImagen(`concentracion-proveedores_tiempo_${muni.replaceAll(" ", "_")}.png`)}${enlaceCSV(csvResumen, "concentracion_municipios_2021_2026.csv")}</span>
  </div>
</section>

<section class="bloque" id="como-se-mide">
  <p class="antetitulo">Método</p>
  <h2>Cómo se mide</h2>
  <div class="texto">
    <p><strong>De dónde salen los datos.</strong> SECOP II, Contratos Electrónicos, publicado por Colombia Compra Eficiente en datos.gov.co. Contratos de las entidades con sede en los 11 municipios de Urabá, por año de firma. Se actualiza cada lunes.</p>
    <p><strong>Qué se cuenta.</strong> Para cada municipio y año, la plata que recibió cada proveedor dividida por toda la plata contratada con proveedores privados. Se muestra cuánto se llevó el primero y cuánto los tres primeros juntos. El CSV trae también el índice Herfindahl-Hirschman (la suma de las cuotas al cuadrado): cerca de 0 es un mercado repartido; 1 es un solo proveedor con todo.</p>
    <p><strong>Un proveedor es su documento, no su nombre.</strong> SECOP escribe el mismo proveedor de varias formas («S.A.S», «SAS») y el mismo NIT con y sin dígito de verificación. Por eso se agrupa por número de documento.</p>
    <p><strong>Qué se deja por fuera.</strong> Los contratos interadministrativos y los proveedores que son entidades públicas: alcaldías, hospitales, empresas de desarrollo, asociaciones de municipios, el IDEA, la Universidad de Antioquia. Esa plata pasa entre entidades del Estado y no compite en el mercado; si se dejara, llenaría los primeros puestos. Las asociaciones de municipios y las empresas de desarrollo tienen su propio indicador en el radar, porque a veces subcontratan lo que reciben.</p>
    <p><strong>Cuándo un municipio no se compara.</strong> Si ese año tiene menos de ${MIN_CONTRATOS} contratos o menos de 1.000 millones con proveedores privados. Con 4 contratos, el primero se lleva casi todo por fuerza.</p>
    <p><strong>Código.</strong> <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/pipeline/cargar_gold.py">pipeline/cargar_gold.py</a>, tablas <code>concentracion_proveedores</code> y <code>concentracion_por_municipio</code>, con sus pruebas en <code>tests/test_gold.py</code>.</p>
  </div>
  <details class="fuentes">
    <summary>Preguntas frecuentes</summary>
    <p><strong>¿Que una empresa se lleve mucho prueba algo?</strong> No. Muestra dónde mirar. Cada contrato está en SECOP con su proceso; para saber si hubo un problema hay que revisarlos.</p>
    <p><strong>¿Por qué un solo contrato puede poner a un proveedor de primero?</strong> Porque en un municipio pequeño una obra grande (una planta de tratamiento, una vía) puede valer más que todo lo demás junto. Por eso al lado de cada barra va el número de contratos.</p>
    <p><strong>¿Por qué aparece «Persona natural» sin nombre?</strong> Porque el radar no publica nombres de personas. Son proveedores que contratan con cédula, por ejemplo comerciantes. Sus contratos sí son públicos en SECOP.</p>
    <p><strong>Encontré un error, ¿qué hago?</strong> Abre un reporte en el <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/issues">repositorio del proyecto</a>. Los errores corregidos quedan en la <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/docs/bitacora.md">bitácora de casos</a>.</p>
  </details>
  <details class="fuentes">
    <summary>Cómo citar</summary>
    ${comoCitar("concentración de proveedores en Urabá")}
  </details>
</section>

<div>${otrasAlertas("./concentracion-proveedores")}</div>
