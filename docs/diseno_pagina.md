# Notas: página web profesional para el Radar SECOP (Streamlit)

Investigación que se va ampliando. Primera versión: 24-nov-2026.

## 1. Cómo se ve una página de datos profesional hoy

- **Claridad antes que decoración.** Pocos adornos, cada elemento tiene un para qué.
- **Jerarquía.** Arriba lo más importante (3 o 4 cifras clave), después gráficos, al final detalle y tablas.
- **Densidad justa.** Menos tarjetas gigantes con mucho relleno; márgenes moderados (16 px).
- **Tipografía cuidada.** Una sola familia para todo (máximo dos), tamaños consistentes, números alineados a la derecha.
- **Modo claro y oscuro**, los dos pensados, no uno invertido.
- **Accesibilidad.** Contraste suficiente, colores que funcionen con daltonismo, nada que dependa solo del color.
- **Se ve bien en el celular.**

## 2. Lo que delata que algo lo hizo una IA (evitar)

- Emojis en títulos o botones.
- Frases infladas: "Descubre", "insights poderosos", "transforma tus datos".
- Degradados morados, tarjetas con sombras exageradas, todo centrado.
- Textos largos que dicen poco. Mejor títulos cortos que digan qué muestra el gráfico.

## 3. Streamlit: cómo hacerlo bien (documentación oficial)

- **Tema en `.streamlit/config.toml`, no CSS a mano.** Colores, fuente, bordes y espaciado van en el tema. El CSS inyectado se rompe cuando Streamlit se actualiza.
- **Comandos nativos** (`st.metric`, `st.columns`, `st.tabs`, `st.dataframe`) en vez de HTML propio: siguen el tema, soportan modo oscuro y son accesibles.
- **Fuentes propias** declaradas en `[[theme.fontFaces]]` (archivos en la carpeta `static/`) o de Google Fonts, siempre con fuente de respaldo.
- **Barra lateral** con su propio estilo en `[theme.sidebar]`.
- **Íconos** de Material Symbols (sobrios), no emojis.
- **Caché** de datos (`st.cache_data`) para que cargue rápido.

## 4. Reglas de visualización

- El gráfico se elige por lo que muestra: ranking = barras; tiempo = línea; partes de un total = dona o barra apilada.
- Nunca dos ejes Y en un gráfico.
- Paleta validada para daltonismo; los colores de estado (alerta) no se usan para otra cosa.
- Tooltip al pasar el mouse; leyenda si hay más de una serie.
- Cada cifra con fuente, fecha de corte y enlace al proceso en SECOP.

## 5. Skill oficial de Anthropic "frontend-design" (leída, no instalada)

Repositorio github.com/anthropics/skills, archivo skills/frontend-design/SKILL.md. Ideas que sirven:

- **Pensar como director de diseño:** identidad propia según el tema, el público y la función principal (para el radar: veedurías, periodistas, ciudadanos de Urabá).
- **Tipografía:** una o dos familias; si son dos, bien distintas. Escala tipográfica definida. Máximo unos 80 caracteres por línea. No resaltar una sola palabra del título ni poner etiquetas en mayúsculas.
- **Color:** paleta base de 4 a 6 colores con nombre. Clichés a evitar: fondo crema + serif + acento terracota; casi negro + verde ácido; negros tipo #111.
- **Composición:** "la estructura es información". Evitar el kit de tarjetas idénticas con la misma sombra y gradientes de adorno. Un solo elemento memorable y el resto sobrio. Dibujar el esquema (wireframe) antes de construir.
- **Movimiento:** poco. Nada de animar cada sección al aparecer; sí responder a lo que hace el usuario.
- **Textos:** voz activa ("Ver proceso en SECOP", no "Enviar"), mayúscula solo al inicio, errores que dicen cómo arreglarlos.
- **Proceso:** 1) plan con colores, tipografía y layout; 2) revisar el plan y cambiar lo genérico; 3) construir; 4) mirar capturas y "quitar un accesorio"; 5) base de calidad: celular, teclado, accesibilidad.

## 6. Referentes para mirar

Aprobados por Brayan (24-nov):
- **ourworldindata.org**: el modelo principal. Fuente y descarga debajo de cada gráfico, diseño sobrio, se entiende sin ser experto.
- **linear.app**: inspiración visual de producto moderno (tipografía, modo oscuro, nada sobra).
- **pudding.cool**: cómo contar un hallazgo con gráficos (para una historia de Urabá).

Otros:

- Integrity Watch Red Flags (Transparencia Internacional): misma idea, alertas por proceso.
- Opentender.eu: indicadores como "un solo oferente" por entidad.
- Visor de Alertas Tempranas de Bogotá (SATI).
- Galería de Streamlit: streamlit.io/gallery

## Fuentes

- https://docs.streamlit.io/develop/concepts/design/best-practices
- https://docs.streamlit.io/develop/concepts/configuration/theming
- https://docs.streamlit.io/develop/concepts/configuration/theming-customize-fonts
- https://infogram.com/blog/10-trends-in-data-visualization-to-watch-in-2026/
- https://www.muz.li/blog/best-dashboard-design-examples-inspirations-for-2026
- https://dev.to/thekitbase/saas-dashboard-design-trends-in-2026-with-examples-121m

## Pendiente de investigar después

- Ejemplos reales de apps Streamlit bien diseñadas (galería) y qué tienen en común.
- Escala tipográfica concreta y fuente para el radar.
- Cómo publicar en Streamlit Community Cloud sin exponer nada sensible.

## Ideas de buenas prácticas vistas en otros proyectos (24-nov-2026)

Tomadas como idea, sin copiar código ni textos:

- Contar abiertamente cuántos registros no se pudieron ubicar (con municipio, solo departamento, sin lugar).
- Decir lo que la página todavía no mide y aclarar que el gris (sin alerta) no significa "sin problemas".
- Licencia de cada fuente al pie (SECOP: CC BY-SA 4.0; DANE: CC BY 4.0).
- Tabla alternativa ("ver la tabla") para cada mapa o gráfico.
- Número grande con una frase que lo explica en palabras simples.
