"""Builds hero.svg and private-section.svg from the brand logo.

Usage: python3 assets/build-brand.py   (works from any directory)
The logo paths are inlined so the SVGs stay self-contained when GitHub
renders them inside an <img> tag (no external references allowed).
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE / "wachangaCorporation.svg").read_text(encoding="utf-8")
paths = re.findall(r"<path\b[^>]*/>", src, re.S)
assert paths, "no paths found in logo"
paths = ["  " + p.strip() for p in paths]
PATHS = "\n".join(paths)

HERO = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 686" width="1600" height="686" role="img">
  <title>Peter Wachanga</title>
  <defs>
    <radialGradient id="glow" cx="50%" cy="50%" r="52%">
      <stop offset="0%" stop-color="#03ABA1" stop-opacity="0.30"/>
      <stop offset="45%" stop-color="#066C7B" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#03ABA1" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#03ABA1" stop-opacity="0"/>
      <stop offset="70%" stop-color="#03ABA1" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#03ABA1" stop-opacity="0.9"/>
    </linearGradient>
    <linearGradient id="ruleR" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#03ABA1" stop-opacity="0.9"/>
      <stop offset="30%" stop-color="#03ABA1" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#03ABA1" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="topfade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#080B11" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#080B11" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="34" height="34" patternUnits="userSpaceOnUse">
      <path d="M34 0H0V34" fill="none" stroke="#8FA6B2" stroke-opacity="0.075" stroke-width="1"/>
    </pattern>
    <clipPath id="emblem">
      <rect x="150" y="180" width="800" height="600"/>
    </clipPath>
  </defs>

  <rect width="1600" height="686" fill="#080B11"/>
  <rect width="1600" height="686" fill="url(#grid)"/>
  <ellipse cx="800" cy="340" rx="700" ry="340" fill="url(#glow)"/>

  <!-- hairlines either side of the mark -->
  <rect x="80" y="359" width="330" height="1.5" fill="url(#rule)"/>
  <rect x="1190" y="359" width="330" height="1.5" fill="url(#ruleR)"/>
  <circle cx="410" cy="359.7" r="3" fill="#03ABA1"/>
  <circle cx="1190" cy="359.7" r="3" fill="#03ABA1"/>

  <!-- corner ticks -->
  <g stroke="#03ABA1" stroke-opacity="0.45" stroke-width="2" fill="none">
    <path d="M64 96V64h32"/><path d="M1536 96V64h-32"/>
    <path d="M64 590v32h32"/><path d="M1536 590v32h-32"/>
  </g>

  <!-- the mark -->
  <g clip-path="url(#emblem)" transform="translate(800 343) scale(0.80) translate(-550 -475)">
{PATHS}
  </g>
</svg>
'''

DIVIDER = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 460" width="1600" height="460" role="img">
  <title>Closed work</title>
  <defs>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#03ABA1" stop-opacity="0.18"/>
      <stop offset="35%" stop-color="#066C7B" stop-opacity="0.07"/>
      <stop offset="70%" stop-color="#066C7B" stop-opacity="0.02"/>
      <stop offset="100%" stop-color="#03ABA1" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="rule" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#03ABA1" stop-opacity="0"/>
      <stop offset="55%" stop-color="#03ABA1" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#03ABA1" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="ruleR" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#03ABA1" stop-opacity="0.85"/>
      <stop offset="45%" stop-color="#03ABA1" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#03ABA1" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="34" height="34" patternUnits="userSpaceOnUse">
      <path d="M34 0H0V34" fill="none" stroke="#8FA6B2" stroke-opacity="0.05" stroke-width="1"/>
    </pattern>
    <clipPath id="emblem2">
      <rect x="150" y="180" width="800" height="600"/>
    </clipPath>
  </defs>

  <rect width="1600" height="460" fill="#080B11"/>
  <rect width="1600" height="460" fill="url(#grid)"/>
  <ellipse cx="800" cy="228" rx="760" ry="300" fill="url(#glow)"/>

  <rect x="90" y="229" width="300" height="1.5" fill="url(#rule)"/>
  <rect x="1210" y="229" width="300" height="1.5" fill="url(#ruleR)"/>
  <circle cx="390" cy="229.7" r="3" fill="#03ABA1"/>
  <circle cx="1210" cy="229.7" r="3" fill="#03ABA1"/>

  <g clip-path="url(#emblem2)" transform="translate(800 226) scale(0.50) translate(-550 -475)">
{PATHS}
  </g>
</svg>
'''

(HERE / "hero.svg").write_text(HERO, encoding="utf-8")
(HERE / "private-section.svg").write_text(DIVIDER, encoding="utf-8")
print("written")
