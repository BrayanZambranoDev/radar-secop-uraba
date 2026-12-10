---
title: Privacidad y datos
---

```js
import {encabezado} from "./components/comun.js";
```

<div>${encabezado("./privacidad")}</div>

<section class="pagina-cabeza">
  <p class="migas"><a href="./">Inicio</a> / Privacidad y datos</p>
  <h1>Privacidad y datos</h1>
  <p class="contexto">Qué datos usa el radar, cuáles no publica y qué pasa cuando visitas la página.</p>
</section>

<section class="bloque" id="visitantes">
  <h2>Si visitas esta página</h2>
  <div class="texto">
    <p><strong>No usamos cookies.</strong> La página no guarda nada en tu navegador, no tiene analítica, no tiene publicidad y no sabe quién eres. Por eso no te pide aceptar cookies.</p>
    <p><strong>No hay servicios de terceros.</strong> Las tipografías, los gráficos y los datos se sirven desde la misma web. Tu navegador no se conecta a Google ni a ningún otro servicio mientras la ves.</p>
    <p><strong>Dónde está alojada.</strong> En GitHub Pages. Como cualquier servidor, GitHub puede registrar la dirección IP de quien visita la página por razones de seguridad, según su <a href="https://docs.github.com/es/site-policy/privacy-policies/github-general-privacy-statement">declaración de privacidad</a>. El radar no recibe esos registros.</p>
    <p><strong>Las descargas.</strong> Los archivos CSV se arman en tu propio navegador con los datos que ya estás viendo; no se envía nada a ningún lado.</p>
  </div>
</section>

<section class="bloque" id="datos">
  <h2>Los datos que publica el radar</h2>
  <div class="texto">
    <p><strong>De dónde salen.</strong> De SECOP II, el sistema donde las entidades públicas de Colombia publican sus procesos y contratos. Colombia Compra Eficiente los libera como datos abiertos en datos.gov.co. Son información pública, de acuerdo con la Ley 1712 de 2014 de transparencia y acceso a la información pública.</p>
    <p><strong>Entidades y empresas, con nombre.</strong> Las entidades públicas y las empresas (proveedores con NIT de persona jurídica) aparecen con el nombre que tienen en SECOP.</p>
    <p><strong>Personas naturales, sin nombre.</strong> Cuando el proveedor es una persona que contrata con su cédula, el radar cambia su nombre por «Persona natural» y nunca publica su número de documento. Sus cifras sí se muestran, porque son parte del gasto público. Antes de cada publicación, una revisión automática busca en todos los datos de la web nombres de personas naturales y detiene la publicación si encuentra uno.</p>
    <p><strong>Los enlaces a SECOP.</strong> Cada contrato o proceso enlaza a su página oficial en SECOP, donde la información completa es pública y la publica la entidad, no el radar.</p>
    <p><strong>Alertas, no acusaciones.</strong> Las alertas muestran patrones que vale la pena revisar. Ninguna prueba que haya habido una irregularidad, y el radar no señala a nadie de haber cometido una falta.</p>
  </div>
</section>

<section class="bloque" id="correcciones">
  <h2>Correcciones</h2>
  <div class="texto">
    <p>Si encuentras un dato mal, o eres una persona que aparece en un contrato y crees que algo no debería mostrarse, abre un reporte en el <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/issues">repositorio del proyecto</a>. No incluyas datos personales en el reporte; basta con el enlace de la página y lo que está mal. Cada corrección queda escrita en la <a href="https://github.com/BrayanZambranoDev/radar-secop-uraba/blob/main/docs/bitacora.md">bitácora de casos</a>.</p>
    <p>Si el error está en el dato original de SECOP, la corrección le corresponde a la entidad que lo publicó; el radar se actualiza cada lunes con lo que haya en SECOP.</p>
  </div>
</section>
