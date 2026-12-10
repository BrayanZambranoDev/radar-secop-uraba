---
title: Sobre el proyecto
---

```js
import {encabezado, otrasAlertas} from "./components/comun.js";
```

<div>${encabezado("./sobre")}</div>

<section class="pagina-cabeza">
  <p class="migas"><a href="./">Inicio</a> / Sobre el proyecto</p>
  <h1>Sobre el proyecto</h1>
  <p class="contexto">El Radar SECOP Urabá revisa cada semana los contratos públicos de los 11 municipios de Urabá y marca los patrones que vale la pena mirar con más cuidado. Es un proyecto independiente, sin afiliación con ninguna entidad, partido ni empresa.</p>
</section>

<section class="bloque" id="por-que">
  <h2>Por qué existe</h2>
  <div class="texto">
    <p>Toda la contratación pública de Colombia está en SECOP II, a la vista de cualquiera. Pero son miles de contratos, y revisarlos uno por uno en la página del SECOP no es práctico para una veeduría, un periodista o un concejal. El radar hace ese trabajo pesado: descarga los contratos, los limpia, calcula las alertas y deja cada cifra con su fuente y su enlace al contrato original.</p>
    <p>Está pensado para Urabá porque las comparaciones solo tienen sentido entre pares: municipios de la misma región, con presupuestos y necesidades parecidas.</p>
  </div>
</section>

<section class="bloque" id="principios">
  <h2>Principios</h2>
  <div class="texto">
    <p><strong>Alertas, no acusaciones.</strong> Una alerta muestra un patrón. Para saber si hubo un problema hay que leer el expediente, y por eso cada caso enlaza a su contrato en SECOP.</p>
    <p><strong>Fuente en cada cifra.</strong> Todo número tiene debajo de dónde sale, cómo se calculó y un archivo para descargarlo.</p>
    <p><strong>Comparar solo lo comparable.</strong> Un municipio con 4 contratos no se pone al lado de uno con 1.500. Cada alerta dice qué mínimo usa y por qué.</p>
    <p><strong>Sin nombres de personas.</strong> Las personas naturales que contratan con su cédula aparecen como «Persona natural». Más en <a href="./privacidad">Privacidad y datos</a>.</p>
    <p><strong>Los errores se escriben.</strong> Cuando algo sale mal y se corrige, queda en la <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/docs/bitacora.md">bitácora de casos</a>: qué se vio, por qué pasó, cómo se comprobó y qué prueba evita que vuelva.</p>
  </div>
</section>

<section class="bloque" id="como-funciona">
  <h2>Cómo funciona</h2>
  <div class="texto">
    <p>Por dentro, el radar es un pipeline de datos con tres capas, como se hace en la industria:</p>
  </div>
  <ol class="capas">
    <li><strong>Bronce</strong><span>Descarga de la API de datos abiertos de SECOP II, tal como llega. Solo lo nuevo o actualizado desde la última corrida.</span></li>
    <li><strong>Plata</strong><span>Limpieza con Polars: tipos correctos, una sola versión por contrato, documentos normalizados.</span></li>
    <li><strong>Oro</strong><span>Una tabla por pregunta, calculada con SQL en DuckDB. Cada regla de las alertas vive aquí, con sus pruebas.</span></li>
  </ol>
  <div class="texto">
    <p><strong>Pruebas.</strong> Cada regla tiene pruebas automáticas (pytest) con contratos inventados: si un cambio rompe una regla, las pruebas fallan en GitHub en cuanto se sube el cambio.</p>
    <p><strong>Publicación automática.</strong> Cada lunes a las 7 a. m. (hora de Colombia), GitHub Actions corre el pipeline completo, compila esta web con Observable Framework, revisa que no haya nombres de personas en los datos y, si todo pasa, la publica.</p>
    <p><strong>Código abierto.</strong> Todo el código, las pruebas y la bitácora están en <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba">GitHub</a>.</p>
  </div>
</section>

<section class="bloque" id="limites">
  <h2>Lo que el radar no ve</h2>
  <div class="texto">
    <p><strong>Lo que no está en SECOP II.</strong> Si una entidad publica en SECOP I, o no publica, el radar no lo ve.</p>
    <p><strong>Los datos mal digitados.</strong> El radar corrige lo que puede detectar (un NIT con el dígito de verificación pegado, un proveedor escrito de dos formas), pero si la entidad registró mal el valor de un contrato, ese error llega hasta aquí.</p>
    <p><strong>El presupuesto de cada entidad.</strong> SECOP no lo trae, así que el tope de mínima cuantía se estima con los contratos de la propia entidad.</p>
    <p><strong>Antes de 2021.</strong> Hasta ese año casi ninguna entidad de Urabá publicaba en SECOP II, así que las comparaciones arrancan en 2021.</p>
  </div>
</section>

<section class="bloque" id="quien">
  <h2>Quién lo hace</h2>
  <div class="texto">
    <p>Brayan Zambrano, ingeniero de sistemas enfocado en ingeniería de datos. Este proyecto es también una muestra de cómo trabajo: datos limpios, reglas con pruebas y cada decisión escrita.</p>
    <p>Si tienes una pregunta, una corrección o una idea para una alerta nueva, escribe en el <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/issues">repositorio del proyecto</a>. Para hablar de trabajo o de datos, estoy en <a href="https://www.linkedin.com/in/brayanzambranodev">LinkedIn</a>.</p>
  </div>
</section>

<div>${otrasAlertas("")}</div>
