# ruff: noqa: E501  (la plantilla HTML va en líneas largas a propósito)
"""Imágenes de vista previa (1200 x 630) para compartir cada página en WhatsApp o LinkedIn.

Se corren a mano cuando cambia el diseño o hay una página nueva:
    python og/generar_og.py
Usan la hoja de estilos del radar, así que tienen las mismas fuentes y colores.
No llevan cifras que cambien cada semana: solo el tema de la página.
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

WEB = Path(__file__).resolve().parents[1]
SALIDA = WEB / "src" / "og"

TARJETAS = {
    "portada": (
        "¿Cómo contratan las entidades de Urabá?",
        "Alertas con datos abiertos de SECOP II para los 11 municipios, con fuente en cada cifra.",
    ),
    "contratacion-directa": (
        "Contratación directa",
        "¿Cuánta plata entregan las entidades de Urabá sin que nadie compita por el contrato?",
    ),
    "un-solo-oferente": (
        "Un solo oferente",
        "¿Cuántos procesos que debían tener competencia terminaron con una sola oferta?",
    ),
    "concentracion-proveedores": (
        "Concentración de proveedores",
        "¿Cuánta plata de cada municipio se llevan sus tres proveedores más grandes?",
    ),
    "contratos-partidos": (
        "Posibles contratos partidos",
        "Contratos pequeños al mismo proveedor que juntos pasan el tope de mínima cuantía.",
    ),
    "sobre": (
        "Sobre el proyecto",
        "Un radar independiente de la contratación pública en los 11 municipios de Urabá.",
    ),
    "privacidad": (
        "Privacidad y datos",
        "Sin cookies, sin rastreo y sin nombres de personas naturales.",
    ),
}

PLANTILLA = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<style>{css}</style>
<style>
  html, body {{ margin: 0; background: var(--bg); color: var(--ink); }}
  .tarjeta {{ width: 1200px; height: 630px; box-sizing: border-box; padding: 64px 72px;
             display: flex; flex-direction: column; font-family: var(--font); }}
  .marca {{ display: flex; align-items: center; gap: 12px; font-family: var(--titular);
           font-weight: 800; font-size: 34px; padding-bottom: 28px; border-bottom: 4px solid var(--ink); }}
  .marca svg {{ width: 30px; height: 30px; fill: var(--ink); }}
  .marca .logo-alerta {{ fill: var(--accent); }}
  .ante {{ margin-top: auto; font-size: 30px; font-weight: 600; color: var(--accent-texto); }}
  h1 {{ font-family: var(--titular); font-weight: 800; font-size: 96px; line-height: 0.95;
        letter-spacing: -0.015em; margin: 12px 0 0; }}
  p {{ font-size: 34px; line-height: 1.3; color: var(--ink-2); margin: 28px 0 0; max-width: 30ch; }}
  .pie {{ margin-top: auto; font-size: 24px; color: var(--ink-3); }}
</style></head><body><div class="tarjeta">
  <div class="marca"><svg viewBox="0 0 16 16"><rect x="1" y="8" width="3" height="7"/><rect x="6.5" y="5" width="3" height="10"/><rect class="logo-alerta" x="12" y="1" width="3" height="14"/></svg>Radar SECOP Urabá</div>
  <div class="ante">{ante}</div>
  <h1>{titulo}</h1>
  <p>{texto}</p>
  <div class="pie">Datos abiertos de SECOP II · brayanzambranodev.github.io/radar-secop-uraba</div>
</div></body></html>"""


def main() -> None:
    SALIDA.mkdir(exist_ok=True)
    css = (WEB / "src" / "style.css").read_text(encoding="utf-8")
    with sync_playwright() as p:
        navegador = p.chromium.launch()
        pagina = navegador.new_page(viewport={"width": 1200, "height": 630})
        for nombre, (titulo, texto) in TARJETAS.items():
            ante = (
                "Alerta"
                if nombre not in ("portada", "sobre", "privacidad")
                else "Contratación pública"
            )
            pagina.set_content(PLANTILLA.format(css=css, ante=ante, titulo=titulo, texto=texto))
            pagina.wait_for_timeout(300)
            pagina.screenshot(path=SALIDA / f"{nombre}.png")
        navegador.close()
    print("Listo:", sorted(f.name for f in SALIDA.glob("*.png")))


if __name__ == "__main__":
    main()
