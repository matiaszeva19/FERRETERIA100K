#!/usr/bin/env python3
"""
Herramienta real del Agente 4 (Constructor de Hoja Fácil de Rodaje — 2 páginas).
Recibe un archivo JSON con los datos del cliente y los 4 a 6 videos,
arma el PDF con el diseño oficial de flujo vertical (1 columna por video)
y VALIDA automáticamente que el PDF tenga EXACTAMENTE 2 páginas.
Si se pasa a 3 páginas, devuelve código de salida 2 para que el Agente acorte y reintente.

Uso:
  python3 scripts/generar_hoja_2_paginas.py --input plan.json --out produccion/Hoja_Rodaje.pdf
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
import tempfile

PALETTES = {
    "indunor": {"primary": "#0f172a", "accent": "#0097DB", "sub": "#38bdf8"},
    "chiche":  {"primary": "#2e1a12", "accent": "#d97706", "sub": "#fbbf24"},
    "buddhi":  {"primary": "#18181b", "accent": "#dc2626", "sub": "#fbbf24"},
    "default": {"primary": "#111827", "accent": "#2563eb", "sub": "#60a5fa"},
}
CARD_COLORS = [
    ("#ea580c", "#ea580c"),
    ("#2563eb", "#2563eb"),
    ("#7c3aed", "#7c3aed"),
    ("#d97706", "#d97706"),
    ("#059669", "#059669"),
    ("#0284c7", "#0284c7"),
]


def esc(val):
    return html.escape(str(val or ""))


def render_card(v, idx):
    border_c, pill_c = CARD_COLORS[idx % len(CARD_COLORS)]
    qs = "".join(f"<li><em>“{esc(q)}”</em></li>" for q in v.get("preguntas", []))
    pills = "".join(f'<div class="data-pill">{esc(d)}</div>' for d in v.get("datos", []))
    return f"""
    <div class="vcard">
      <div class="vcard-head" style="border-left-color:{border_c}">
        <div class="vcard-title">{esc(v.get("titulo"))}</div>
        <div class="focus-pill" style="background:{pill_c}">{esc(v.get("foco"))}</div>
      </div>
      <div class="capcut-bar">
        <div class="capcut-label">TÍTULO ARRIBA CAPCUT</div>
        <div class="capcut-text">{esc(v.get("titulo_capcut"))}</div>
      </div>
      <div class="seg0"><strong>Arrancá filmando (seg 0):</strong> {esc(v.get("seg0"))}</div>
      <div class="q-box">
        <div class="q-label">VOS LE PREGUNTÁS DESDE ATRÁS DE CÁMARA:</div>
        <ol>{qs}</ol>
      </div>
      <div class="mostra"><strong>Mostrá mientras habla:</strong> {esc(v.get("mostra"))}</div>
      <div class="pills-row">{pills}</div>
      <div class="cierre"><strong>Cierre en mostrador:</strong> <em>“{esc(v.get("cierre"))}”</em></div>
    </div>
    """


def build_html(cfg):
    pal = PALETTES.get(cfg.get("tema", "default"), PALETTES["default"])
    videos = cfg.get("videos", [])
    page1_v = videos[:2]
    page2_v = videos[2:]

    checks = "".join(
        f'<div class="chk-item"><div class="chk-box"></div><div><strong>{esc(c["etiqueta"])}:</strong> {esc(c["texto"])}</div></div>'
        for c in cfg.get("checklist", [])
    )
    cards_p1 = "".join(render_card(v, i) for i, v in enumerate(page1_v))
    cards_p2 = "".join(render_card(v, i + len(page1_v)) for i, v in enumerate(page2_v))

    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><style>
  @page {{ size: A4; margin: 9mm 10mm; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #0f172a; margin: 0; font-size: 10.5px; line-height: 1.35; }}
  .page {{ position: relative; min-height: 277mm; display: flex; flex-direction: column; }}
  .page-break {{ page-break-before: always; }}
  .header {{ background: {pal['primary']}; color: #fff; padding: 12px 16px; border-radius: 10px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 9px; }}
  .header h1 {{ margin: 0; font-size: 16px; font-weight: 800; }}
  .header .sub {{ color: {pal['sub']}; font-size: 10px; font-weight: 600; margin-top: 2px; }}
  .header .pill-right {{ background: {pal['accent']}; color: #fff; font-weight: 800; font-size: 9.5px; text-align: center; padding: 6px 11px; border-radius: 7px; line-height: 1.3; }}
  .gold-rule {{ background: #fef9c3; border: 1px solid #fde047; border-left: 4px solid #eab308; border-radius: 7px; padding: 7px 11px; margin-bottom: 9px; font-size: 10px; color: #422006; }}
  .prep-box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 9px; padding: 9px 12px; margin-bottom: 10px; }}
  .prep-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }}
  .prep-head .left {{ font-size: 10.5px; font-weight: 800; text-transform: uppercase; }}
  .prep-head .right {{ font-size: 10px; font-weight: 700; color: {pal['accent']}; }}
  .prep-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5px 14px; font-size: 10px; }}
  .chk-item {{ display: flex; align-items: flex-start; gap: 6px; }}
  .chk-box {{ width: 12px; height: 12px; border: 1.5px solid #64748b; border-radius: 3px; flex-shrink: 0; margin-top: 1px; background: #fff; }}
  .vcard {{ border: 1px solid #cbd5e1; border-radius: 10px; padding: 9px 12px; margin-bottom: 9px; page-break-inside: avoid; }}
  .vcard-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; padding-left: 8px; border-left: 4px solid #0097DB; }}
  .vcard-title {{ font-size: 12px; font-weight: 800; }}
  .focus-pill {{ font-size: 8.5px; font-weight: 800; color: #fff; padding: 3px 9px; border-radius: 99px; text-transform: uppercase; }}
  .capcut-bar {{ background: #0f172a; border-radius: 6px; padding: 6px 10px; margin-bottom: 6px; display: flex; align-items: center; gap: 10px; }}
  .capcut-label {{ color: #94a3b8; font-size: 8.5px; font-weight: 800; text-transform: uppercase; white-space: nowrap; }}
  .capcut-text {{ color: #fde047; font-size: 11.8px; font-weight: 800; }}
  .seg0 {{ font-size: 10px; margin-bottom: 5px; }}
  .q-box {{ background: #fefce8; border: 1px solid #fde68a; border-radius: 6px; padding: 6px 10px; margin-bottom: 6px; }}
  .q-label {{ font-size: 8.5px; font-weight: 800; color: #b45309; text-transform: uppercase; margin-bottom: 3px; }}
  .q-box ol {{ margin: 0; padding-left: 15px; font-size: 10px; }}
  .q-box li {{ margin-bottom: 2px; }}
  .mostra {{ font-size: 9.8px; color: #334155; margin-bottom: 5px; }}
  .pills-row {{ display: flex; gap: 6px; margin-bottom: 6px; flex-wrap: wrap; }}
  .data-pill {{ background: #eff6ff; border: 1px solid #bfdbfe; color: #1e40af; font-size: 9.3px; font-weight: 700; padding: 3px 8px; border-radius: 5px; }}
  .cierre {{ background: #ecfdf5; border-left: 3.5px solid #10b981; border-radius: 0 5px 5px 0; padding: 5px 9px; font-size: 10px; color: #064e3b; }}
  .footer {{ margin-top: auto; text-align: right; font-size: 9px; color: #64748b; padding-top: 4px; }}
</style></head><body>
  <div class="page">
    <div class="header">
      <div><h1>{esc(cfg.get("titulo_hoja"))}</h1><div class="sub">{esc(cfg.get("subtitulo"))}</div></div>
      <div class="pill-right">{esc(cfg.get("badge_arriba"))}<br>{esc(cfg.get("badge_abajo"))}</div>
    </div>
    <div class="gold-rule"><strong>REGLA DE ORO (CERO MEMORIZACIÓN):</strong> {esc(cfg.get("regla_oro"))}</div>
    <div class="prep-box">
      <div class="prep-head"><div class="left">ANTES DE TOCAR REC — PEDILE ARRIBA DEL MOSTRADOR</div><div class="right">{esc(cfg.get("orden_tanda"))}</div></div>
      <div class="prep-grid">{checks}</div>
    </div>
    {cards_p1}
    <div class="footer">Hoja 1 de 2 · {esc(cfg.get("pie"))}</div>
  </div>
  <div class="page page-break">
    {cards_p2}
    <div class="footer">Hoja 2 de 2 · {esc(cfg.get("pie"))}</div>
  </div>
</body></html>"""


def main():
    parser = argparse.ArgumentParser(description="Genera y valida PDF de 2 hojas de rodaje")
    parser.add_argument("--input", required=True, help="Archivo JSON con los videos")
    parser.add_argument("--out", required=True, help="Ruta del PDF de salida")
    args = parser.parse_args()

    cfg = json.load(open(args.input, encoding="utf-8"))
    html_str = build_html(cfg)

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_str)
        tmp_path = tmp.name

    try:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        subprocess.run(
            [
                "google-chrome", "--headless", "--disable-gpu", "--no-sandbox",
                "--print-to-pdf-no-header", f"--print-to-pdf={os.path.abspath(args.out)}",
                f"file://{tmp_path}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    finally:
        os.unlink(tmp_path)

    pdf_bytes = open(args.out, "rb").read()
    pages = len(re.findall(rb"/Type\s*/Page\b", pdf_bytes))
    print(f"PDF generado: {args.out} | Páginas: {pages}")
    if pages != 2:
        print(f"QUALITY GATE FALLÓ: el PDF tiene {pages} páginas (debe ser exactamente 2). Acortá los textos y reintentá.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
