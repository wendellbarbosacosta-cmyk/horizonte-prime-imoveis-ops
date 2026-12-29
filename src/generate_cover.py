"""Gerador da capa de portfólio 1280x769 — Horizonte Prime Imóveis."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HERO_IMG = ROOT / "site" / "assets" / "img" / "hero-horizonte-prime.png"
OUTPUT_COVER = ROOT / "outputs" / "capa_horizonte_prime_1280x769.png"
DOWNLOADS_COPY = Path.home() / "Downloads" / "capa_horizonte_prime_1280x769.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 769


def _encontrar_chrome() -> str:
    candidatos = (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    )
    for caminho in candidatos:
        if Path(caminho).exists():
            return caminho
    raise FileNotFoundError("Chrome/Edge não encontrado para gerar a capa.")


def _montar_html_capa(hero_uri: str) -> str:
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>Capa — Horizonte Prime Imóveis</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      width: 1280px;
      height: 769px;
      overflow: hidden;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: #0F2942;
      color: #F8F6F1;
    }}
    .canvas {{
      width: 1280px;
      height: 769px;
      padding: 46px 56px;
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 44px;
      align-items: center;
      background: linear-gradient(135deg, #091A2B 0%, #0F2942 62%, #193C5C 100%);
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 14px;
      border-radius: 999px;
      background: rgba(180, 138, 78, 0.16);
      border: 1px solid rgba(180, 138, 78, 0.45);
      color: #E4C28D;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 18px;
    }}
    .badge-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #B48A4E;
    }}
    h1 {{
      margin: 0 0 16px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 54px;
      line-height: 1.06;
      letter-spacing: -0.02em;
      color: #FFFFFF;
    }}
    h1 span {{
      color: #E4C28D;
    }}
    .subtitle {{
      margin: 0 0 28px;
      font-size: 19px;
      line-height: 1.48;
      color: #CBD5E1;
      max-width: 520px;
    }}
    .pills {{
      display: flex;
      flex-wrap: nowrap;
      gap: 10px;
      margin-bottom: 32px;
    }}
    .pill {{
      white-space: nowrap;
      padding: 9px 15px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.18);
      color: #F8F6F1;
      font-size: 14px;
      font-weight: 600;
    }}
    .kpi-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      padding: 16px 18px;
      border-radius: 16px;
      background: rgba(248, 246, 241, 0.08);
      border: 1px solid rgba(180, 138, 78, 0.35);
      margin-bottom: 26px;
    }}
    .kpi strong {{
      display: block;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 23px;
      color: #E4C28D;
      white-space: nowrap;
    }}
    .kpi span {{
      display: block;
      font-size: 12px;
      color: #CBD5E1;
      white-space: nowrap;
    }}
    .signature {{
      font-size: 14px;
      font-weight: 600;
      color: #E2E8F0;
    }}
    .signature span {{
      color: #B48A4E;
    }}
    .browser-mock {{
      width: 100%;
      border-radius: 20px;
      overflow: hidden;
      background: #F8F6F1;
      border: 1px solid rgba(180, 138, 78, 0.45);
      box-shadow: 0 28px 64px rgba(0, 0, 0, 0.45);
    }}
    .browser-bar {{
      height: 36px;
      padding: 0 16px;
      background: #091A2B;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }}
    .dot-r {{ background: #F87171; }}
    .dot-y {{ background: #FBBF24; }}
    .dot-g {{ background: #34D399; }}
    .bar-title {{
      margin-left: 10px;
      font-size: 12px;
      color: #CBD5E1;
    }}
    .hero-photo {{
      width: 100%;
      height: 400px;
      object-fit: cover;
      display: block;
    }}
    .mock-footer {{
      padding: 18px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #FFFFFF;
      color: #111827;
    }}
    .mock-footer strong {{
      display: block;
      font-family: Georgia, "Times New Roman", serif;
      font-size: 18px;
      color: #0F2942;
    }}
    .mock-footer small {{
      display: block;
      font-size: 13px;
      color: #4B5563;
    }}
    .cta-chip {{
      white-space: nowrap;
      padding: 10px 16px;
      border-radius: 999px;
      background: #B48A4E;
      color: #FFFFFF;
      font-size: 13px;
      font-weight: 700;
    }}
  </style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="badge"><span class="badge-dot"></span>Imobiliária + Simulador + BI</div>
      <h1>Horizonte<br><span>Prime Imóveis</span></h1>
      <p class="subtitle">
        Landing Page arquitetônica com simulador Price e SAC em tempo real, captação LGPD
        (SHA-256) e painel gerencial de conversão e VGV potencial.
      </p>
      <div class="pills">
        <span class="pill">Landing Page</span>
        <span class="pill">Price &amp; SAC</span>
        <span class="pill">UTMs &amp; Sheets</span>
        <span class="pill">Painel VGV</span>
      </div>
      <div class="kpi-strip">
        <div class="kpi"><strong>1.640</strong><span>Visitas (30d)</span></div>
        <div class="kpi"><strong>412</strong><span>Simulações</span></div>
        <div class="kpi"><strong>84</strong><span>Leads LGPD</span></div>
        <div class="kpi"><strong>R$ 37,7M</strong><span>VGV demo</span></div>
      </div>
      <div class="signature">
        Wendell Barbosa Costa <span>·</span> Dados, BI &amp; Automação com IA
      </div>
    </div>

    <div>
      <div class="browser-mock">
        <div class="browser-bar">
          <span class="dot dot-r"></span>
          <span class="dot dot-y"></span>
          <span class="dot dot-g"></span>
          <span class="bar-title">Horizonte Prime Imóveis · Demo Fictícia</span>
        </div>
        <img class="hero-photo" src="{hero_uri}" alt="Horizonte Prime Imóveis">
        <div class="mock-footer">
          <div>
            <strong>Lote 360m² · Apto 2Q · Casa 3 Suítes</strong>
            <small>5,1% conversão · 0 telefones brutos</small>
          </div>
          <span class="cta-chip">Simular</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def gerar_capa() -> Path:
    """Renderiza a capa PNG RGB exata 1280x769 e copia para Downloads."""
    chrome = _encontrar_chrome()
    OUTPUT_COVER.parent.mkdir(parents=True, exist_ok=True)
    hero_uri = HERO_IMG.resolve().as_uri()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "cover.html"
        raw_png = tmp_path / "raw_cover.png"
        profile_dir = tmp_path / "chrome_profile"
        html_file.write_text(_montar_html_capa(hero_uri), encoding="utf-8")

        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                f"--user-data-dir={profile_dir}",
                "--hide-scrollbars",
                f"--window-size={COVER_WIDTH},{COVER_HEIGHT}",
                f"--screenshot={raw_png}",
                html_file.as_uri(),
            ],
            check=True,
        )

        with Image.open(raw_png) as img:
            rgb = img.convert("RGB")
            if rgb.size != (COVER_WIDTH, COVER_HEIGHT):
                rgb = rgb.resize((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
            rgb.save(OUTPUT_COVER, "PNG", optimize=True)

    if DOWNLOADS_COPY.parent.exists():
        shutil.copy2(OUTPUT_COVER, DOWNLOADS_COPY)

    return OUTPUT_COVER


if __name__ == "__main__":
    destino = gerar_capa()
    with Image.open(destino) as img:
        print(f"COVER={destino} SIZE={img.size} MODE={img.mode} BYTES={destino.stat().st_size}")
