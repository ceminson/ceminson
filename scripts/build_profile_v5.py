#!/usr/bin/env python3
"""v5.2 — Archival Horology & Living Ledger dual-theme SVG generator for github.com/ceminson.

Zero external dependencies (Python 3.9+ stdlib only).
Uses pre-extracted genuine TrueType EB Garamond outlines (data/glyph_cache.json),
Apple Vision studio duotone photogravure portrait + official Emanet mark
(data/portrait_duotone.json), live GitHub telemetry (data/telemetry.json),
and the RFC-6962 cryptographic visitor ledger (data/receipts.json).
"""
from __future__ import annotations

import datetime
import html
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
DATA = ROOT / "data"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archival_calendar import EN_MONTHS, moon_svg_icon, triple_date_info  # noqa: E402

MONO = "ui-monospace, 'SF Mono', SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif"

# =====================================================================
# DUAL-THEME TOKENS (Pure Emanet Single-Ink: Gece #090A0D vs. Ahar #EEE4CE)
# =====================================================================
THEMES: Dict[str, Dict[str, str]] = {
    "dark": {
        "bg0": "#090A0D",
        "bg1": "#111216",
        "surface": "#0E0F13",
        "surface2": "#161513",
        "bevel_top": "#2D2924",
        "bevel_bot": "#171513",
        "border": "#26231F",
        "border_soft": "#1C1A17",
        "contour": "#24211D",
        "ink": "#F4EFE3",
        "ink_sub": "#CFC7B8",
        "ink_muted": "#9E9587",
        "ink_faint": "#665E54",
        "brass": "#DDD4C4",
        "brass_soft": "rgba(244,239,227,0.08)",
        "vermilion": "#D92B1C",
        "vermilion_soft": "rgba(217,43,28,0.12)",
        "vermilion_wax": "#8E251B",
        "ink_wax": "#211B16",
        "brass_wax": "#54473D",
        "live": "#F4EFE3",
        "live_soft": "rgba(244,239,227,0.12)",
        "ring_main": "#38332D",
        "ring_fine": "#23201C",
        "pill_bg": "#151412",
        "pill_border": "#2D2924",
        "glass_top": "rgba(244,239,227,0.06)",
        "cell0": "#151412",
        "cell1": "#2E2A25",
        "cell2": "#5C544B",
        "cell3": "#A69B8D",
        "cell4": "#D92B1C",
        "moon_lit": "#F4EFE3",
        "moon_dark": "#151412",
    },
    "light": {
        "bg0": "#EEE4CE",
        "bg1": "#F7F0E0",
        "surface": "#F7F0E0",
        "surface2": "#E7DBC3",
        "bevel_top": "#CFC3AC",
        "bevel_bot": "#DDD2BC",
        "border": "#CEC1A8",
        "border_soft": "#DDD2BC",
        "contour": "#D6C9B0",
        "ink": "#211B16",
        "ink_sub": "#3E342C",
        "ink_muted": "#54473D",
        "ink_faint": "#85786B",
        "brass": "#54473D",
        "brass_soft": "rgba(33,27,22,0.07)",
        "vermilion": "#B0180E",
        "vermilion_soft": "rgba(176,24,14,0.09)",
        "vermilion_wax": "#8E251B",
        "ink_wax": "#211B16",
        "brass_wax": "#54473D",
        "live": "#211B16",
        "live_soft": "rgba(33,27,22,0.09)",
        "ring_main": "#BEB098",
        "ring_fine": "#D7CAB2",
        "pill_bg": "#E7DBC3",
        "pill_border": "#CEC1A8",
        "glass_top": "rgba(247,240,224,0.75)",
        "cell0": "#E5D9C0",
        "cell1": "#CBBDA3",
        "cell2": "#8F8070",
        "cell3": "#473C33",
        "cell4": "#B0180E",
        "moon_lit": "#211B16",
        "moon_dark": "#E7DBC3",
    },
}


# =====================================================================
# PRE-CACHED GENUINE EB GARAMOND VECTOR GLYPH RENDERER
# =====================================================================
class CachedFont:
    def __init__(self, payload: dict) -> None:
        self.upm: float = float(payload["upm"])
        self.glyphs: Dict[str, dict] = payload["glyphs"]

    def _contours_to_d(self, contours: list, ox: float, oy: float, scale: float) -> str:
        parts: List[str] = []
        for pts in contours:
            if len(pts) < 2:
                continue

            def tf(px: float, py: float) -> Tuple[float, float]:
                return (ox + px * scale, oy - py * scale)

            first_on = next((i for i, p in enumerate(pts) if p[2]), None)
            if first_on is None:
                sx = (pts[-1][0] + pts[0][0]) * 0.5
                sy = (pts[-1][1] + pts[0][1]) * 0.5
                mx, my = tf(sx, sy)
                parts.append(f"M{mx:.1f} {my:.1f}")
                n = len(pts)
                for i in range(n):
                    cx, cy, _ = pts[i]
                    nx, ny, _ = pts[(i + 1) % n]
                    qcx, qcy = tf(cx, cy)
                    qex, qey = tf((cx + nx) * 0.5, (cy + ny) * 0.5)
                    parts.append(f"Q{qcx:.1f} {qcy:.1f} {qex:.1f} {qey:.1f}")
                parts.append("Z")
                continue

            ordered = pts[first_on:] + pts[:first_on]
            mx, my = tf(ordered[0][0], ordered[0][1])
            parts.append(f"M{mx:.1f} {my:.1f}")
            i = 1
            n = len(ordered)
            while i < n:
                px, py, on = ordered[i]
                if on:
                    lx, ly = tf(px, py)
                    parts.append(f"L{lx:.1f} {ly:.1f}")
                    i += 1
                else:
                    if i + 1 < n and ordered[i + 1][2]:
                        qcx, qcy = tf(px, py)
                        qex, qey = tf(ordered[i + 1][0], ordered[i + 1][1])
                        parts.append(f"Q{qcx:.1f} {qcy:.1f} {qex:.1f} {qey:.1f}")
                        i += 2
                    elif i + 1 < n:
                        qcx, qcy = tf(px, py)
                        qex, qey = tf((px + ordered[i + 1][0]) * 0.5, (py + ordered[i + 1][1]) * 0.5)
                        parts.append(f"Q{qcx:.1f} {qcy:.1f} {qex:.1f} {qey:.1f}")
                        i += 1
                    else:
                        qcx, qcy = tf(px, py)
                        qex, qey = tf(ordered[0][0], ordered[0][1])
                        parts.append(f"Q{qcx:.1f} {qcy:.1f} {qex:.1f} {qey:.1f}")
                        i += 1
            parts.append("Z")
        return "".join(parts)

    def render(
        self,
        text: str,
        x: float,
        baseline_y: float,
        size: float,
        fill: str,
        letter_spacing: float = 0.0,
    ) -> Tuple[str, float]:
        scale = size / self.upm
        cx = x
        paths: List[str] = []
        fallback = self.glyphs.get(" ", {"adv": 300, "c": []})
        for ch in text:
            g = self.glyphs.get(ch, fallback)
            if ch != " " and g["c"]:
                d = self._contours_to_d(g["c"], cx, baseline_y, scale)
                if d:
                    paths.append(d)
            cx += g["adv"] * scale + letter_spacing
        svg = f'<path d="{"".join(paths)}" fill="{fill}"/>' if paths else ""
        return svg, cx - x


# =====================================================================
# SHARED GEOMETRY HELPERS
# =====================================================================
def diamond_drop(cx: float, cy: float, size: float, fill: str) -> str:
    """Exact Emanet calligraphy diamond drop polygon (et.NK geometry)."""
    pts = [(100.0, 36.8), (42.1, 0.0), (0.0, 52.5), (57.9, 89.3)]
    coords = " ".join(
        f"{cx + (px - 50.0) / 100.0 * size:.1f},{cy + (py - 44.65) / 100.0 * size:.1f}"
        for px, py in pts
    )
    return f'<polygon points="{coords}" fill="{fill}"/>'


def bevel_defs(theme: str, uid: str) -> str:
    t = THEMES[theme]
    return (
        f'<linearGradient id="bg-{uid}-{theme}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{t["bg1"]}"/>'
        f'<stop offset="55%" stop-color="{t["bg0"]}"/>'
        f'<stop offset="100%" stop-color="{t["surface"]}"/>'
        f'</linearGradient>'
        f'<linearGradient id="bvl-{uid}-{theme}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{t["bevel_top"]}"/>'
        f'<stop offset="100%" stop-color="{t["bevel_bot"]}"/>'
        f'</linearGradient>'
    )


def corner_ticks(w: float, h: float, color: str, pad: int = 12, ln: int = 7) -> str:
    return (
        f'<g stroke="{color}" stroke-width="0.95" fill="none" opacity="0.65">'
        f'<path d="M{pad} {pad+ln} V{pad} H{pad+ln}"/>'
        f'<path d="M{w-pad-ln} {pad} H{w-pad} V{pad+ln}"/>'
        f'<path d="M{pad} {h-pad-ln} V{h-pad} H{pad+ln}"/>'
        f'<path d="M{w-pad-ln} {h-pad} H{w-pad} V{h-pad-ln}"/>'
        f'</g>'
    )


def topo_contours(w: float, h: float, color: str, count: int = 5, stars_color: str = "") -> str:
    """Flowing ink horizon mist, liquid water waves & quiet starlight embers."""
    curves = []
    # Soft distant mountain-ink wash silhouettes flowing along the lower third
    mist_y = h - 78
    curves.append(
        f'<path d="M0 {mist_y+26:.1f} C120 {mist_y-14:.1f}, 240 {mist_y+10:.1f}, 370 {mist_y-6:.1f} '
        f'C500 {mist_y-22:.1f}, 640 {mist_y+12:.1f}, 760 {mist_y-10:.1f} C830 {mist_y-18:.1f}, 875 {mist_y+4:.1f}, {w} {mist_y-4:.1f} '
        f'L{w} {h} L0 {h} Z" fill="{color}" opacity="0.28"/>'
    )
    for k in range(count):
        y0 = h - 28 - k * 17
        a1 = 12 + k * 4.5
        a2 = 9 + (count - 1 - k) * 3.8
        op = 0.24 + (count - 1 - k) * 0.055
        d = (
            f"M 0 {y0:.1f} "
            f"C 160 {y0-a1:.1f}, 310 {y0+a2*0.65:.1f}, 460 {y0-a1*0.65:.1f} "
            f"S 710 {y0+a2:.1f}, {w} {y0-a1*0.30:.1f}"
        )
        curves.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="0.95" opacity="{op:.2f}"/>')
    if stars_color:
        # Quiet ink-sky stars (su, tarih, yildiz, insan ve fikir)
        star_pts = [
            (604, 82, 1.3, 0.45), (656, 68, 0.9, 0.32), (712, 76, 1.1, 0.40),
            (796, 72, 1.4, 0.48), (854, 86, 1.0, 0.36), (574, 118, 0.9, 0.28),
            (870, 134, 1.2, 0.42), (620, 152, 0.8, 0.25), (842, 194, 0.9, 0.30),
            (462, 92, 0.9, 0.22), (498, 128, 1.1, 0.26), (390, 74, 0.8, 0.18),
        ]
        for sx, sy, sr, sop in star_pts:
            curves.append(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="{stars_color}" opacity="{sop}"/>')
    return "".join(curves)


def brush_rule(x1: float, x2: float, y: float, color: str, opacity: float = 0.32, h: float = 2.0) -> str:
    """Organic tapered reed-pen stroke replacing straight ruler hairlines."""
    mid1 = x1 + (x2 - x1) * 0.28
    mid2 = x1 + (x2 - x1) * 0.68
    d = (
        f"M{x1:.1f} {y:.1f} "
        f"Q{mid1:.1f} {y - h*0.65:.1f} {mid2:.1f} {y - h*0.35:.1f} "
        f"Q{x2 - 18:.1f} {y - h*0.1:.1f} {x2:.1f} {y:.1f} "
        f"Q{mid2:.1f} {y + h*0.55:.1f} {mid1:.1f} {y + h*0.45:.1f} "
        f"Z"
    )
    return f'<path d="{d}" fill="{color}" opacity="{opacity:.2f}"/>'


def wax_seal_medallion(cx: float, cy: float, r: float, seal_kind: str, theme: str) -> str:
    t = THEMES[theme]
    color_map = {
        "vermilion": (t["vermilion_wax"], t["vermilion"], "#FBF6EE"),
        "ink": (t["ink_wax"], t["ink_sub"], "#F5F0E6"),
        "brass": (t["brass_wax"], t["brass"], "#FAF5EB"),
    }
    fill_outer, rim, center_dot = color_map.get(seal_kind, color_map["vermilion"])
    pts = []
    for i in range(36):
        ang = (2.0 * math.pi * i) / 36.0
        wobble = 1.0 + 0.08 * math.sin(ang * 12.0) + 0.03 * math.cos(ang * 5.0)
        pts.append(f"{cx + r * wobble * math.cos(ang):.1f},{cy + r * wobble * math.sin(ang):.1f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="{fill_outer}" stroke="{rim}" stroke-width="0.9"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.72:.1f}" fill="none" stroke="{center_dot}" stroke-width="0.65" opacity="0.55" stroke-dasharray="2 1.5"/>'
        f'{diamond_drop(cx, cy, r*0.58, center_dot)}'
    )


def format_short_date(iso_str: str) -> str:
    try:
        dt = datetime.date.fromisoformat(iso_str)
        return f"{dt.day:02d} {EN_MONTHS[dt.month - 1]} {dt.year}"
    except Exception:
        return iso_str


# =====================================================================
# PLATE 1 — MONUMENTAL HERO WITH DUOTONE PHOTOGRAVURE + ASTROLABE (900 x 424)
# =====================================================================
def build_hero(
    theme: str,
    f_reg: CachedFont,
    f_ita: CachedFont,
    duo: dict,
    tel: dict,
    ledger: dict,
    cal: dict,
) -> str:
    t = THEMES[theme]
    W, CH, BOT = 900, 418, 6
    H = CH + BOT

    # Monumental 2-line EB Garamond display title
    l1_svg, _ = f_reg.render("Çağrı", 44, 148, 65.0, t["ink"], letter_spacing=-0.8)
    l2_svg, l2_w = f_reg.render("Eminoğlu", 44, 217, 65.0, t["ink"], letter_spacing=-0.8)
    title_drop = diamond_drop(44 + l2_w + 10.5, 211.5, 11.6, t["vermilion"])

    # Genuine italic EB Garamond existential motto
    motto_svg, _ = f_ita.render(
        "Everything fades — unless you keep the receipts.",
        44, 336, 18.8, t["ink"], letter_spacing=-0.05,
    )

    # Duotone studio portrait placement inside right chamber (x: 538..886, y: 62..366)
    pw, ph = float(duo["width"]), float(duo["height"])
    scale_p = 0.98
    tx, ty = 544.0, 66.0
    p_tip_x, p_tip_y = duo["pen_tip"]
    p_grip_x, p_grip_y = duo["pen_grip"]
    tip_x, tip_y = tx + p_tip_x * scale_p, ty + p_tip_y * scale_p
    grip_x, grip_y = tx + p_grip_x * scale_p, ty + p_grip_y * scale_p
    vx, vy = tip_x - grip_x, tip_y - grip_y
    plen = math.hypot(vx, vy)
    ux, uy = vx / plen, vy / plen
    nx, ny = -uy, ux

    # Astrolabe center = hovering vermilion drop naturally above the real photographed pen tip
    ax, ay = tip_x + ux * 11.5, tip_y + uy * 11.5

    # Degree vernier tick marks around outer 104px astrolabe ring
    ticks = []
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        r1 = 104.0
        r2 = 96.0 if deg % 30 == 0 else (100.0 if deg % 15 == 0 else 102.0)
        col = t["brass"] if deg % 90 == 0 else t["ring_main"]
        sw = "1.1" if deg % 90 == 0 else "0.65"
        ticks.append(
            f'<line x1="{ax+r1*math.cos(rad):.1f}" y1="{ay+r1*math.sin(rad):.1f}" '
            f'x2="{ax+r2*math.cos(rad):.1f}" y2="{ay+r2*math.sin(rad):.1f}" stroke="{col}" stroke-width="{sw}"/>'
        )

    a0, a1 = math.radians(-90), math.radians(-46)
    sx0, sy0 = ax + 104 * math.cos(a0), ay + 104 * math.sin(a0)
    sx1, sy1 = ax + 104 * math.cos(a1), ay + 104 * math.sin(a1)
    wedge_d = f"M{ax:.1f} {ay:.1f} L{sx0:.1f} {sy0:.1f} A104 104 0 0 1 {sx1:.1f} {sy1:.1f} Z"

    b64_png = duo[f"{theme}_png_b64"]
    moon_svg = moon_svg_icon(742.0, 32.0, 5.6, float(cal["moon_phase"]), t["moon_lit"], t["moon_dark"], t["brass"])

    triple_date = f'{cal["gregorian"].upper()}  ·  {str(cal["hijri"]).upper()}  ·  {str(cal["rumi"]).upper()}'
    total_contrib = int(tel.get("total_contributions", 0))
    pub_repos = int(tel.get("public_repos", 2))
    seal_count = int(ledger.get("count", 1))
    root_short = str(ledger.get("merkle_root", ""))[:8]
    seal_tag = f"#{seal_count-1:04d}"

    x_c_lbl = 126 + len(str(total_contrib)) * 6.8 + 7
    x_r_sep = max(268, x_c_lbl + 98)
    x_r_val = x_r_sep + 16
    x_r_lbl = x_r_val + len(str(pub_repos)) * 6.8 + 7
    x_s_sep = max(398, x_r_lbl + 84)
    x_s_val = x_s_sep + 16
    x_s_lbl = x_s_val + len(seal_tag) * 6.8 + 7

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Çağrı Eminoğlu (@ceminson) — Hukuk, Osmanlı Arşivi ve Yerel AI">
  <defs>
    {bevel_defs(theme, "hero")}
    <radialGradient id="dropGlow-{theme}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['vermilion']}" stop-opacity="0.28"/>
      <stop offset="48%" stop-color="{t['brass']}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sweep-{theme}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['vermilion']}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{t['brass']}" stop-opacity="0.01"/>
    </linearGradient>
    <clipPath id="heroClip-{theme}">
      <rect x="1" y="1" width="{W-2}" height="{CH-2}" rx="14"/>
    </clipPath>
    <clipPath id="chamberClip-{theme}">
      <rect x="530" y="54" width="368" height="{CH-104}"/>
    </clipPath>
  </defs>
  <style>
    @keyframes spinCW {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes spinCCW {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
    @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    @keyframes coreWave {{ 0% {{ transform: scale(0.75); opacity: 0.65; }} 100% {{ transform: scale(3.4); opacity: 0; }} }}
    .rot-scan {{ transform-origin: {ax:.1f}px {ay:.1f}px; animation: spinCW 22s linear infinite; }}
    .rot-outer {{ transform-origin: {ax:.1f}px {ay:.1f}px; animation: spinCW 74s linear infinite; }}
    .rot-mid {{ transform-origin: {ax:.1f}px {ay:.1f}px; animation: spinCCW 52s linear infinite; }}
    .beacon {{ animation: pulseDot 2.8s ease-in-out infinite; }}
    .wave1 {{ transform-origin: {ax:.1f}px {ay:.1f}px; animation: coreWave 3.8s ease-out infinite; }}
    .wave2 {{ transform-origin: {ax:.1f}px {ay:.1f}px; animation: coreWave 3.8s ease-out 1.9s infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .rot-scan, .rot-outer, .rot-mid, .beacon, .wave1, .wave2 {{ animation: none; }}
    }}
  </style>

  <!-- Main Card Chassis -->
  <rect x="1" y="1" width="{W-2}" height="{CH-2}" rx="4" fill="url(#bg-hero-{theme})" stroke="url(#bvl-hero-{theme})" stroke-width="1.0"/>
  <g clip-path="url(#heroClip-{theme})">
    {topo_contours(W, CH, t["contour"], count=5, stars_color=t["ink"] if theme == "dark" else "")}
    <rect x="1" y="1" width="{W-2}" height="1" fill="{t['glass_top']}"/>
  </g>

  <!-- Top Live Archival Chronometer Bar -->
  {brush_rule(34, W-34, 52, t['ink'], opacity=0.20, h=1.4)}
  <text x="44" y="35.5" fill="{t['ink_muted']}" font-family="{MONO}" font-size="9.2" letter-spacing="1.0">41°00&#x27;N · 28°58&#x27;E · ISTANBUL</text>

  {diamond_drop(252, 32, 5.2, t['vermilion'])}
  <text x="262" y="35.5" fill="{t['ink_sub']}" font-family="{MONO}" font-size="9.0" letter-spacing="0.8">{html.escape(triple_date)}</text>

  {moon_svg}
  <text x="856" y="35.5" text-anchor="end" fill="{t['ink']}" font-family="{MONO}" font-size="9.4" font-weight="600" letter-spacing="1.1">EMANETARSIV.COM</text>

  <!-- Left Monograph Chamber (Bilingual TR + EN) -->
  <text x="45" y="84" fill="{t['ink_muted']}" font-family="{MONO}" font-size="9.1" font-weight="600" letter-spacing="1.2">SU · TARİH · YILDIZ · İNSAN · FİKİR  ·  LAW &amp; ARCHIVES</text>

  <g aria-label="Çağrı Eminoğlu.">
    {l1_svg}
    {l2_svg}
    {title_drop}
  </g>

  <text x="45" y="246" fill="{t['ink_muted']}" font-family="{MONO}" font-size="10.2" letter-spacing="0.9">@ceminson  ·  ORCID 0009-0003-1820-1951</text>

  {brush_rule(44, 504, 264, t['ink'], opacity=0.28, h=1.8)}
  {brush_rule(44, 114, 264, t['vermilion'], opacity=0.92, h=2.4)}

  <text x="44" y="290" fill="{t['ink']}" font-family="{SANS}" font-size="13.5" font-weight="600">Tarihi koda, belgeyi kanıta dönüştürüyorum.</text>
  <text x="44" y="309" fill="{t['ink_muted']}" font-family="{SANS}" font-size="11.7">500 years of Ottoman registers &amp; legal rigor, distilled into zero-dependency code.</text>
  <g aria-label="Everything fades — unless you keep the receipts.">
    {motto_svg}
  </g>

  <!-- Right Chamber: Kinetic Astrolabe Centered on Pen Tip + Apple Vision Duotone Photogravure Portrait -->
  <g clip-path="url(#chamberClip-{theme})">
    <circle cx="{ax:.1f}" cy="{ay:.1f}" r="118" fill="url(#dropGlow-{theme})"/>

    <line x1="{ax-128:.1f}" y1="{ay:.1f}" x2="{ax+128:.1f}" y2="{ay:.1f}" stroke="{t['border_soft']}" stroke-width="0.8"/>
    <line x1="{ax:.1f}" y1="{ay-128:.1f}" x2="{ax:.1f}" y2="{ay+128:.1f}" stroke="{t['border_soft']}" stroke-width="0.8"/>

    <g class="rot-scan">
      <path d="{wedge_d}" fill="url(#sweep-{theme})"/>
      <line x1="{ax:.1f}" y1="{ay:.1f}" x2="{ax:.1f}" y2="{ay-104:.1f}" stroke="{t['vermilion']}" stroke-width="0.85" opacity="0.65"/>
    </g>

    <g opacity="0.72">{"".join(ticks)}</g>

    <ellipse cx="{ax:.1f}" cy="{ay:.1f}" rx="98" ry="30" transform="rotate(-24 {ax:.1f} {ay:.1f})" fill="none" stroke="{t['brass']}" stroke-width="0.8" opacity="0.42"/>
    <ellipse cx="{ax:.1f}" cy="{ay:.1f}" rx="98" ry="30" transform="rotate(28 {ax:.1f} {ay:.1f})" fill="none" stroke="{t['ring_main']}" stroke-width="0.75" opacity="0.40"/>

    <circle cx="{ax:.1f}" cy="{ay:.1f}" r="104" fill="none" stroke="{t['ring_main']}" stroke-width="0.9" opacity="0.75"/>
    <g class="rot-outer">
      <circle cx="{ax:.1f}" cy="{ay:.1f}" r="82" fill="none" stroke="{t['ring_main']}" stroke-width="0.9" stroke-dasharray="5 6" opacity="0.75"/>
      <circle cx="{ax+82:.1f}" cy="{ay:.1f}" r="2.4" fill="{t['brass']}"/>
      <circle cx="{ax-82:.1f}" cy="{ay:.1f}" r="1.9" fill="{t['ink_muted']}"/>
    </g>
    <g class="rot-mid">
      <circle cx="{ax:.1f}" cy="{ay:.1f}" r="54" fill="none" stroke="{t['brass']}" stroke-width="0.85" stroke-dasharray="12 7 2 7" opacity="0.65"/>
      <circle cx="{ax:.1f}" cy="{ay-54:.1f}" r="2.5" fill="{t['vermilion']}"/>
    </g>
    <circle cx="{ax:.1f}" cy="{ay:.1f}" r="24" fill="none" stroke="{t['vermilion']}" stroke-width="0.8" opacity="0.45"/>

    <!-- Embedded Retina Duotone Photogravure Portrait (Inline Base64 PNG, 100% CSP Safe) -->
    <image href="data:image/png;base64,{b64_png}" x="{tx:.1f}" y="{ty:.1f}" width="{pw*scale_p:.1f}" height="{ph*scale_p:.1f}"/>

    <!-- Breathing Vermilion Drop above the real pen tip (zero artificial drawn pen!) -->
    <circle cx="{ax:.1f}" cy="{ay:.1f}" r="7" fill="none" stroke="{t['vermilion']}" stroke-width="1" class="wave1"/>
    <circle cx="{ax:.1f}" cy="{ay:.1f}" r="7" fill="none" stroke="{t['vermilion']}" stroke-width="0.8" class="wave2"/>
    {diamond_drop(ax, ay, 10.6, t["vermilion"])}
  </g>

  <!-- Bottom Live Telemetry Strip -->
  <line x1="34" y1="368" x2="{W-34}" y2="368" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="44" y="392" fill="{t['ink']}" font-family="{MONO}" font-size="10.0" font-weight="700">0</text>
  <text x="56" y="392" fill="{t['ink_muted']}" font-family="{MONO}" font-size="9.1" letter-spacing="0.9">DEPS</text>

  <line x1="110" y1="380" x2="110" y2="396" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="126" y="392" fill="{t['ink']}" font-family="{MONO}" font-size="10.0" font-weight="700">{total_contrib}</text>
  <text x="{x_c_lbl:.1f}" y="392" fill="{t['ink_muted']}" font-family="{MONO}" font-size="9.1" letter-spacing="0.9">CANLI KATKI</text>

  <line x1="{x_r_sep:.1f}" y1="380" x2="{x_r_sep:.1f}" y2="396" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="{x_r_val:.1f}" y="392" fill="{t['ink']}" font-family="{MONO}" font-size="10.0" font-weight="700">{pub_repos}</text>
  <text x="{x_r_lbl:.1f}" y="392" fill="{t['ink_muted']}" font-family="{MONO}" font-size="9.1" letter-spacing="0.9">PUBLIC MIT</text>

  <line x1="{x_s_sep:.1f}" y1="380" x2="{x_s_sep:.1f}" y2="396" stroke="{t['border_soft']}" stroke-width="1"/>
  <text x="{x_s_val:.1f}" y="392" fill="{t['ink']}" font-family="{MONO}" font-size="10.0" font-weight="700">{seal_tag}</text>
  <text x="{x_s_lbl:.1f}" y="392" fill="{t['ink_muted']}" font-family="{MONO}" font-size="9.1" letter-spacing="0.9">MERKLE {root_short}</text>

  <text x="856" y="392" text-anchor="end" fill="{t['vermilion']}" font-family="{MONO}" font-size="9.1" font-weight="600" letter-spacing="1.1">PROOF OVER PROMPTS · ZERO TELEMETRY</text>
</svg>'''


# =====================================================================
# PLATE 2 — LIVE INK SEISMOGRAPH & ARCHIVAL PULSE (900 x 288)
# =====================================================================
def build_pulse(
    theme: str,
    f_reg: CachedFont,
    f_ita: CachedFont,
    tel: dict,
    cal: dict,
) -> str:
    t = THEMES[theme]
    W, CH, BOT = 900, 274, 14
    H = CH + BOT

    # Bilingual Editorial Title: "Her satır, mürekkeple. · Every commit, in ink."
    t1_svg, t1_w = f_reg.render("Her satır, ", 36, 56, 29.0, t["ink"], letter_spacing=-0.3)
    t2_svg, t2_w = f_ita.render("mürekkeple.", 36 + t1_w, 56, 29.0, t["vermilion"], letter_spacing=-0.2)
    t3_svg, _ = f_ita.render("Every commit, in ink.", 36 + t1_w + t2_w + 18, 56, 18.5, t["ink_muted"], letter_spacing=-0.1)

    weeks: List[List[int]] = tel.get("weeks", [])
    week_months: List[str] = tel.get("week_months", [])
    if len(weeks) < 52:
        weeks = [[0] * 7 for _ in range(52 - len(weeks))] + weeks
        week_months = ["" for _ in range(52 - len(week_months))] + week_months
    weeks = weeks[-52:]
    week_months = week_months[-52:]

    week_totals = [sum(w) for w in weeks]
    max_week = max(max(week_totals), 1)
    max_day_val = max((c for w in weeks for c in w), default=1) or 1

    x0, pitch, base_y = 36.0, 11.0, 150.0
    seismo_elems = [
        f'<line x1="{x0:.1f}" y1="{base_y:.1f}" x2="{x0 + 51*pitch + 8:.1f}" y2="{base_y:.1f}" stroke="{t["border"]}" stroke-width="1"/>',
        f'<line x1="{x0:.1f}" y1="{base_y-22:.1f}" x2="{x0 + 51*pitch + 8:.1f}" y2="{base_y-22:.1f}" stroke="{t["border_soft"]}" stroke-width="0.7" stroke-dasharray="2 4"/>',
    ]
    poly_pts = []
    for wi, wt in enumerate(week_totals):
        cx = x0 + wi * pitch + 4.0
        if wt == 0:
            poly_pts.append(f"{cx:.1f},{base_y:.1f}")
            seismo_elems.append(f'<circle cx="{cx:.1f}" cy="{base_y:.1f}" r="1.1" fill="{t["ink_faint"]}" opacity="0.45"/>')
        else:
            h_px = 12.0 + 30.0 * (math.sqrt(wt) / math.sqrt(max_week))
            ty = base_y - h_px
            is_peak = wt == max_week
            col = t["vermilion"] if is_peak else t["brass"]
            poly_pts.append(f"{cx:.1f},{ty:.1f}")
            seismo_elems.append(
                f'<line x1="{cx:.1f}" y1="{base_y:.1f}" x2="{cx:.1f}" y2="{ty:.1f}" stroke="{col}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{cx:.1f}" cy="{ty:.1f}" r="{3.1 if is_peak else 2.2}" fill="{col}"/>'
            )
            if is_peak:
                anchor = "end" if wi > 40 else "middle"
                tx_lbl = cx - 6.0 if wi > 40 else cx
                seismo_elems.append(
                    f'<text x="{tx_lbl:.1f}" y="{ty+3:.1f}" text-anchor="{anchor}" fill="{t["vermilion"]}" font-family="{MONO}" font-size="8.2" font-weight="700">{wt} / HAFTA</text>'
                )

    mat_y0, cell_w, cell_h = 162.0, 8.4, 7.4
    mat_elems = []
    for wi, w in enumerate(weeks):
        rx = x0 + wi * pitch
        for di, cnt in enumerate(w[:7]):
            ry = mat_y0 + di * 9.6
            if cnt == 0:
                fill = t["cell0"]
            elif cnt <= max(1, max_day_val * 0.2):
                fill = t["cell2"]
            elif cnt <= max(2, max_day_val * 0.55):
                fill = t["cell3"]
            else:
                fill = t["cell4"]
            mat_elems.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{cell_w}" height="{cell_h}" rx="1.8" fill="{fill}"/>')

    month_elems = []
    seen_m = set()
    last_lx = -999.0
    for wi, ym in enumerate(week_months):
        if len(ym) == 7 and ym not in seen_m:
            seen_m.add(ym)
            m_idx = int(ym[5:7]) - 1
            lx = x0 + wi * pitch
            if lx - last_lx >= 28.0:
                month_elems.append(
                    f'<text x="{lx:.1f}" y="247" fill="{t["ink_muted"]}" font-family="{MONO}" font-size="8.2">{EN_MONTHS[m_idx]}</text>'
                )
                last_lx = lx

    legend = []
    lx0 = 514.0
    legend.append(f'<text x="{lx0-7:.1f}" y="94" text-anchor="end" fill="{t["ink_faint"]}" font-family="{MONO}" font-size="7.8">quiet</text>')
    for idx, ck in enumerate(("cell0", "cell1", "cell2", "cell3", "cell4")):
        legend.append(f'<rect x="{lx0 + idx*11:.1f}" y="87.2" width="7.8" height="7.8" rx="1.6" fill="{t[ck]}"/>')
    legend.append(f'<text x="{lx0 + 59:.1f}" y="94" fill="{t["ink_faint"]}" font-family="{MONO}" font-size="7.8">ink</text>')

    total_c = str(tel.get("total_contributions", 0))
    busiest = tel.get("busiest_day", {"date": cal["iso"], "count": 0})
    busiest_cnt = str(busiest.get("count", 0))
    busiest_lbl = format_short_date(str(busiest.get("date", cal["iso"])))
    hijri_parts = str(cal["hijri"]).split()
    hijri_big = " ".join(hijri_parts[:2]) if len(hijri_parts) >= 2 else str(cal["hijri"])
    hijri_yr = hijri_parts[2] if len(hijri_parts) >= 3 else ""

    k1_svg, _ = f_reg.render(total_c, 650, 114, 34.0, t["ink"], letter_spacing=-0.4)
    k2_svg, _ = f_reg.render(busiest_cnt, 650, 178, 34.0, t["vermilion"], letter_spacing=-0.4)
    k3_svg, _ = f_reg.render(hijri_big, 650, 238, 26.0, t["brass"], letter_spacing=-0.2)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Her satır mürekkeple · Every commit, in ink — live GitHub contribution seismograph">
  <defs>{bevel_defs(theme, "pulse")}</defs>
  <style>
    @keyframes dotBeat {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .beat {{ animation: dotBeat 2.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .beat {{ animation: none; }} }}
  </style>

  <rect x="1" y="1" width="{W-2}" height="{CH-2}" rx="4" fill="url(#bg-pulse-{theme})" stroke="url(#bvl-pulse-{theme})" stroke-width="1.0"/>

  <g>{t1_svg}{t2_svg}{t3_svg}</g>
  {diamond_drop(645, 45, 5.0, t['vermilion'])}
  <text x="655" y="48.5" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.6" letter-spacing="0.9">DAILY GITHUB ACTIONS · UTC 00:05</text>

  {brush_rule(36, W-36, 74, t['ink'], opacity=0.22, h=1.4)}
  <line x1="628" y1="86" x2="628" y2="250" stroke="{t['border_soft']}" stroke-width="1"/>

  <text x="36" y="94" fill="{t['ink_faint']}" font-family="{MONO}" font-size="8.0" letter-spacing="1.1">52-WEEK INK SEISMOGRAPH · CANLI GRAPHQL AKIŞI</text>
  <polyline points="{" ".join(poly_pts)}" fill="none" stroke="{t['brass']}" stroke-width="1.0" opacity="0.45"/>
  {"".join(seismo_elems)}
  {"".join(mat_elems)}
  {"".join(month_elems)}
  {"".join(legend)}

  <g>{k1_svg}</g>
  <text x="650" y="131" fill="{t['ink_muted']}" font-family="{SANS}" font-size="10.8">katkı · contributions (12m)</text>
  <line x1="650" y1="143" x2="862" y2="143" stroke="{t['border_soft']}" stroke-width="1"/>

  <g>{k2_svg}</g>
  <text x="650" y="195" fill="{t['ink_muted']}" font-family="{SANS}" font-size="10.8">zirve gün · {html.escape(busiest_lbl)}</text>
  <line x1="650" y1="207" x2="862" y2="207" stroke="{t['border_soft']}" stroke-width="1"/>

  <g>{k3_svg}</g>
  <text x="650" y="254" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4" letter-spacing="0.6">{html.escape(hijri_yr)} AH · {html.escape(str(cal['rumi']))}</text>
</svg>'''


# =====================================================================
# PLATE 3 — THREE CLICKABLE EDITORIAL WORLD CARDS (300 x 272 each, zero-gap)
# =====================================================================
def _world_shell(pos: int, theme: str, uid: str, inner: str, aria: str, extra_css: str = "") -> str:
    left = [0, 4, 8][pos]
    cw, ch, bot = 292, 258, 14
    W, H = 300, ch + bot
    t = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(aria)}">
  <defs>{bevel_defs(theme, uid)}</defs>
  <style>
    {extra_css}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <g transform="translate({left} 0)">
    <rect x="1" y="1" width="{cw-2}" height="{ch-2}" rx="4" fill="url(#bg-{uid}-{theme})" stroke="url(#bvl-{uid}-{theme})" stroke-width="1.0"/>
    {inner}
  </g>
</svg>'''


def build_world_guard(theme: str, f_reg: CachedFont, tel: dict) -> str:
    t = THEMES[theme]
    title_svg, _ = f_reg.render("kvkk-ai-guard", 22, 74, 28.0, t["ink"], letter_spacing=-0.3)
    kvkk = tel.get("kvkk_ai_guard", {})
    ver = str(kvkk.get("version", "v0.1.0"))
    css = """
    @keyframes beam { from { stroke-dashoffset: 36; } to { stroke-dashoffset: 0; } }
    @keyframes dot { 0%,100%{opacity:1} 50%{opacity:0.35} }
    .flow-r { stroke-dasharray: 5 5; animation: beam 1.4s linear infinite; }
    .flow-g { stroke-dasharray: 7 5; animation: beam 1.8s linear infinite; }
    .live { animation: dot 2.4s ease-in-out infinite; }
    """
    inner = f'''
    <circle cx="27" cy="27" r="3.0" fill="{t['live']}" class="live"/>
    <text x="37" y="30.5" fill="{t['live']}" font-family="{MONO}" font-size="8.4" font-weight="600" letter-spacing="1.0">01 · HUKUK &amp; KALKAN</text>
    <text x="270" y="30.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO}" font-size="11">↗</text>

    <g>{title_svg}</g>

    <rect x="22" y="92" width="248" height="86" rx="8" fill="{t['surface']}" stroke="{t['border_soft']}" stroke-width="1"/>
    <text x="34" y="113" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4">TCKN</text>
    <line x1="68" y1="110" x2="176" y2="110" stroke="{t['vermilion']}" stroke-width="1.5" class="flow-r"/>
    <text x="210" y="113" fill="{t['vermilion']}" font-family="{MONO}" font-size="8.4" font-weight="700">DENY</text>

    <text x="34" y="137" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4">IBAN</text>
    <line x1="68" y1="134" x2="176" y2="134" stroke="{t['vermilion']}" stroke-width="1.5" class="flow-r"/>
    <text x="210" y="137" fill="{t['vermilion']}" font-family="{MONO}" font-size="8.4" font-weight="700">DENY</text>

    <text x="34" y="161" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4">CODE</text>
    <line x1="68" y1="158" x2="202" y2="158" stroke="{t['live']}" stroke-width="1.5" class="flow-g"/>
    <text x="210" y="161" fill="{t['live']}" font-family="{MONO}" font-size="8.4" font-weight="700">PASS</text>

    <line x1="184" y1="100" x2="184" y2="170" stroke="{t['vermilion']}" stroke-width="2.0" opacity="0.88"/>
    <circle cx="184" cy="110" r="2.8" fill="{t['vermilion']}"/>
    <circle cx="184" cy="134" r="2.8" fill="{t['vermilion']}"/>
    <circle cx="184" cy="158" r="2.8" fill="{t['live']}"/>

    <text x="22" y="200" fill="{t['ink']}" font-family="{SANS}" font-size="10.8" font-weight="600">Türkçe PII, TCKN ve IBAN güvenlik duvarı.</text>
    <text x="22" y="216" fill="{t['ink_muted']}" font-family="{SANS}" font-size="10.5">Fail-closed PreToolUse firewall for AI agents.</text>

    <line x1="22" y1="230" x2="270" y2="230" stroke="{t['border_soft']}" stroke-width="0.9"/>
    <text x="22" y="245" fill="{t['live']}" font-family="{MONO}" font-size="8.3" font-weight="600" letter-spacing="0.9">LIVE {html.escape(ver)} · 0 DEPS · MIT</text>
    '''
    return _world_shell(0, theme, "wguard", inner, "kvkk-ai-guard — Türkçe PII ve KVKK güvenlik duvarı", css)


def build_world_archive(theme: str, f_reg: CachedFont, duo: dict, craft: dict) -> str:
    t = THEMES[theme]
    title_svg, tw = f_reg.render("Emanet", 22, 74, 28.0, t["ink"], letter_spacing=-0.3)
    tdrop = diamond_drop(22 + tw + 5.5, 71.0, 6.8, t["vermilion"])
    pages_s = f'{int(craft.get("authored_pages_total", 1687)):,}'.replace(",", ".")
    folios_s = f'{int(craft.get("primary_archive_folios", 3239)):,}'.replace(",", ".")

    em_paths = duo.get("emanet_mark", {}).get("paths", [])
    mark_svg = ""
    if len(em_paths) >= 2:
        mark_svg = (
            f'<g transform="translate(146 144) scale(0.185)">'
            f'<path d="{em_paths[0]}" fill="{t["ink"]}" fill-rule="evenodd"/>'
            f'<path d="{em_paths[1]}" fill="{t["vermilion"]}"/>'
            f'</g>'
        )

    css = """
    @keyframes orbit { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    .em-ring { transform-origin: 146px 135px; animation: orbit 54s linear infinite; }
    """
    inner = f'''
    <circle cx="27" cy="27" r="3.0" fill="{t['vermilion']}"/>
    <text x="37" y="30.5" fill="{t['vermilion']}" font-family="{MONO}" font-size="8.4" font-weight="600" letter-spacing="1.0">02 · ARŞİV &amp; SOY</text>
    <text x="270" y="30.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO}" font-size="11">↗</text>

    <g>{title_svg}{tdrop}</g>

    <rect x="22" y="92" width="248" height="86" rx="8" fill="{t['surface']}" stroke="{t['border_soft']}" stroke-width="1"/>
    <path d="M24 160 C82 146, 134 170, 198 150 S248 158, 268 148" fill="none" stroke="{t['contour']}" stroke-width="0.9"/>
    <path d="M24 146 C86 132, 138 156, 202 136 S248 144, 268 134" fill="none" stroke="{t['contour']}" stroke-width="0.8"/>
    <circle cx="146" cy="135" r="36" fill="none" stroke="{t['ring_main']}" stroke-width="0.85" stroke-dasharray="4 4" class="em-ring"/>
    <circle cx="146" cy="135" r="29" fill="none" stroke="{t['brass']}" stroke-width="0.7" opacity="0.55"/>
    {mark_svg}
    <text x="34" y="110" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.6" letter-spacing="0.9">1500s–1923</text>
    <text x="258" y="168" text-anchor="end" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.6" letter-spacing="0.8">PRIMARY REGISTERS</text>

    <text x="22" y="200" fill="{t['ink']}" font-family="{SANS}" font-size="10.8" font-weight="600">Osmanlı defterlerinden belgeli aile tarihi.</text>
    <text x="22" y="216" fill="{t['ink_muted']}" font-family="{SANS}" font-size="10.5">Archival paleography &amp; verified provenance.</text>

    <line x1="22" y1="230" x2="270" y2="230" stroke="{t['border_soft']}" stroke-width="0.9"/>
    <text x="22" y="245" fill="{t['brass']}" font-family="{MONO}" font-size="8.2" font-weight="600" letter-spacing="0.8">{pages_s} S. · {folios_s} POZ · EMANETARSIV.COM</text>
    '''
    return _world_shell(1, theme, "warch", inner, "Emanet — Osmanlı arşiv ve soy tarihi araştırmaları", css)


def build_world_kernel(theme: str, f_reg: CachedFont) -> str:
    t = THEMES[theme]
    title_svg, tw = f_reg.render("Divan-i Humayun", 22, 74, 24.5, t["ink"], letter_spacing=-0.3)
    tdrop = diamond_drop(22 + tw + 5.0, 71.0, 6.0, t["vermilion"])

    iso_layers = []
    ix, base_y = 146.0, 163.0
    for idx in range(5):
        ly = base_y - idx * 10.5
        is_top = idx == 4
        fill = t["vermilion_soft"] if is_top else t["surface2"]
        stroke = t["vermilion"] if is_top else t["ring_main"]
        sw = "1.35" if is_top else "0.9"
        pts = f"{ix:.1f},{ly-10.2:.1f} {ix+35:.1f},{ly:.1f} {ix:.1f},{ly+10.2:.1f} {ix-35:.1f},{ly:.1f}"
        cls = "lev-top" if is_top else f"lev-{idx % 3}"
        iso_layers.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" class="{cls}"/>')

    css = """
    @keyframes floatA { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-2.5px)} }
    @keyframes floatTop { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4.5px)} }
    .lev-0 { animation: floatA 4.6s ease-in-out infinite; }
    .lev-1 { animation: floatA 4.6s ease-in-out 0.6s infinite; }
    .lev-2 { animation: floatA 4.6s ease-in-out 1.2s infinite; }
    .lev-top { animation: floatTop 3.6s ease-in-out infinite; }
    """
    inner = f'''
    {diamond_drop(27, 27, 5.4, t['vermilion'])}
    <text x="37" y="30.5" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4" font-weight="600" letter-spacing="1.0">03 · DİVAN &amp; FİKİR</text>
    <text x="270" y="30.5" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO}" font-size="11">↗</text>

    <g>{title_svg}{tdrop}</g>

    <rect x="22" y="92" width="248" height="86" rx="3" fill="{t['surface']}" stroke="{t['border_soft']}" stroke-width="1"/>
    <g>{"".join(iso_layers)}</g>
    <text x="34" y="109" fill="{t['vermilion']}" font-family="{MONO}" font-size="7.4" font-weight="600">BLIND JUDGE</text>
    <text x="34" y="169" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.3">5 MODELS</text>
    <text x="258" y="169" text-anchor="end" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.3">EMYNUS · OCT 2027</text>

    <text x="22" y="200" fill="{t['ink']}" font-family="{SANS}" font-size="10.8" font-weight="600">5 modelli çapraz sorgu, disk kanıtı ve mühür.</text>
    <text x="22" y="216" fill="{t['ink_muted']}" font-family="{SANS}" font-size="10.5">All streams converge into Emynus (Oct 2027).</text>

    {brush_rule(22, 270, 230, t['ink'], opacity=0.22, h=1.2)}
    <text x="22" y="245" fill="{t['vermilion']}" font-family="{MONO}" font-size="8.3" font-weight="600" letter-spacing="0.9">LIVE v0.1.0 · 0 DEPS · MIT</text>
    '''
    return _world_shell(2, theme, "wkern", inner, "Divan-i Humayun — Çok Modelli Çapraz Sorgu ve Ekim 2027 Emynus Finali", css)


# =====================================================================
# PLATE 3B — EMANET VERIFIED ARCHIVAL OUTPUT & CRAFT LEDGER (900 x 216)
# =====================================================================
def build_craft(theme: str, f_reg: CachedFont, f_ita: CachedFont, craft: dict) -> str:
    t = THEMES[theme]
    W, CH, BOT = 900, 202, 14
    H = CH + BOT

    h1_svg, h1_w = f_reg.render("Emanet Arşiv Emeği", 36, 48, 25.0, t["ink"], letter_spacing=-0.25)
    h2_svg, _ = f_ita.render("Verified Archival Output", 36 + h1_w + 13, 48, 19.0, t["brass"], letter_spacing=-0.1)

    pages_tot = f'{int(craft["authored_pages_total"]):,}'.replace(",", ".")
    books_c = int(craft["authored_books_count"])
    books_p = f'{int(craft["authored_books_pages"]):,}'.replace(",", ".")
    rpts_c = int(craft["authored_reports_count"])
    folios = f'{int(craft["primary_archive_folios"]):,}'.replace(",", ".")
    dossiers = int(craft["family_dossiers"])
    mp_tot = str(int(craft["maps_and_plates_total"]))
    maps_c = int(craft["topographic_maps"])
    plates_c = int(craft["annotated_plates"])
    lex_k = f'{int(craft["ottoman_lexicon_entries"]) // 1000}K+'
    places_k = f'{int(craft["historical_places_gazetteer"]) // 1000}K'
    edges_s = f'{int(craft["proof_graph_edges"]):,}'.replace(",", ".")

    cols = [
        (pages_tot, t["vermilion"], "sayfa yazılan eser", f"{books_c} kitap ({books_p} s.) · {rpts_c} rapor", "authored books & reports"),
        (folios, t["ink"], "birincil arşiv pozu", f"{dossiers} soy dosyası · 1500–1923", "primary Ottoman folios"),
        (mp_tot, t["ink"], "harita & belge levhası", f"{maps_c} DEM harita · {plates_c} kanıt levhası", "WGS84 maps & plates"),
        (lex_k, t["brass"], "sözlük & kanıt ağı", f"{places_k} yer · {edges_s} kanıt bağı", "offline Ottoman KB & DAG"),
    ]

    col_svgs = []
    col_w = (W - 72) / 4.0  # 207px each
    for i, (num, num_col, tr_lbl, detail, en_lbl) in enumerate(cols):
        cx0 = 36.0 + i * col_w
        if i > 0:
            col_svgs.append(f'<line x1="{cx0-10:.1f}" y1="78" x2="{cx0-10:.1f}" y2="168" stroke="{t["border_soft"]}" stroke-width="1"/>')
        nsvg, _ = f_reg.render(num, cx0 + 2, 114, 36.0, num_col, letter_spacing=-0.5)
        col_svgs.append(
            f'<g>{nsvg}</g>'
            f'<text x="{cx0+2:.1f}" y="135" fill="{t["ink"]}" font-family="{SANS}" font-size="11.2" font-weight="600">{html.escape(tr_lbl)}</text>'
            f'<text x="{cx0+2:.1f}" y="152" fill="{t["ink_sub"]}" font-family="{MONO}" font-size="8.4">{html.escape(detail)}</text>'
            f'<text x="{cx0+2:.1f}" y="167" fill="{t["ink_muted"]}" font-family="{SANS}" font-size="9.6" font-style="italic">{html.escape(en_lbl)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Emanet Arşiv Emeği — 1.687 sayfa yazılan eser, 3.239 birincil arşiv pozu, 105 harita ve levha, 380K+ Osmanlıca bilgi bankası">
  <defs>{bevel_defs(theme, "craft")}</defs>
  <rect x="1" y="1" width="{W-2}" height="{CH-2}" rx="4" fill="url(#bg-craft-{theme})" stroke="url(#bvl-craft-{theme})" stroke-width="1.0"/>

  <g>{h1_svg}{h2_svg}</g>
  <text x="{W-36}" y="44" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.6" font-weight="600" letter-spacing="1.1">EMANETARSIV.COM · 1500s–1923 ↗</text>

  {brush_rule(36, W-36, 68, t['ink'], opacity=0.22, h=1.4)}
  {"".join(col_svgs)}

  {brush_rule(36, W-36, 179, t['ink'], opacity=0.18, h=1.2)}
  <text x="36" y="193" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.8" letter-spacing="0.8">ÖLÇÜLMÜŞ TOPLAM EMEK · KOPYA BASKILAR, TASLAKLAR VE 3. PARTİ MAKALELER HARİÇ · ZERO LIVING PII</text>
  <text x="{W-36}" y="193" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO}" font-size="7.8" letter-spacing="0.8">MEASURED FROM LOCAL ARCHIVE</text>
</svg>'''


# =====================================================================
# PLATE 4A — INTERACTIVE CRYPTOGRAPHIC VISITOR LEDGER (900 x 304)
# =====================================================================
def build_ledger(theme: str, f_reg: CachedFont, f_ita: CachedFont, ledger: dict) -> str:
    t = THEMES[theme]
    W, CH, BOT = 900, 294, 10
    H = CH + BOT

    hdr_svg, hdr_w = f_reg.render("Defter-i Ziyaretçiyan", 36, 52, 28.0, t["ink"], letter_spacing=-0.3)
    sub_svg, _ = f_ita.render("Signed Receipts", 36 + hdr_w + 14, 52, 21.0, t["brass"], letter_spacing=-0.1)

    entries = ledger.get("entries", [])
    total_seals = int(ledger.get("count", len(entries)))
    root_hex = str(ledger.get("merkle_root", "0" * 64))

    display_rows = list(reversed(entries[-4:]))
    row_svgs = []
    start_y, step = 122, 40

    if len(display_rows) > 1:
        row_svgs.append(
            f'<line x1="52" y1="{start_y-4}" x2="52" y2="{start_y + (len(display_rows)-1)*step - 4}" '
            f'stroke="{t["brass"]}" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.7"/>'
        )

    for idx in range(4):
        y = start_y + idx * step
        if idx > 0:
            row_svgs.append(f'<line x1="36" y1="{y-22}" x2="{W-36}" y2="{y-22}" stroke="{t["border_soft"]}" stroke-width="0.8"/>')
        if idx < len(display_rows):
            e = display_rows[idx]
            seq_str = f"#{int(e['seq']):04d}"
            user_str = "@" + str(e["user"])[:18]
            note_str = str(e["note"])
            if len(note_str) > 48:
                note_str = note_str[:47] + "…"
            date_str = f"{format_short_date(str(e['gregorian']))} · {e['hijri']}"
            leaf_short = str(e["leaf_hash"])[:10]
            seal_med = wax_seal_medallion(52.0, y - 4.0, 10.5, str(e.get("seal", "vermilion")), theme)
            is_genesis = int(e["seq"]) == 0
            badge_col = t["vermilion"] if is_genesis else t["brass"]
            row_svgs.append(
                f'{seal_med}'
                f'<text x="80" y="{y}" fill="{badge_col}" font-family="{MONO}" font-size="9.4" font-weight="700">{seq_str}</text>'
                f'<text x="128" y="{y}" fill="{t["ink"]}" font-family="{MONO}" font-size="10.4" font-weight="700">{html.escape(user_str)}</text>'
                f'<text x="246" y="{y}" fill="{t["ink_sub"]}" font-family="{SANS}" font-size="11.2">{html.escape(note_str)}</text>'
                f'<text x="596" y="{y}" fill="{t["ink_muted"]}" font-family="{MONO}" font-size="8.6">{html.escape(date_str)}</text>'
                f'<rect x="782" y="{y-13}" width="82" height="19" rx="4" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="0.8"/>'
                f'<text x="823" y="{y-0.5}" text-anchor="middle" fill="{t["brass"]}" font-family="{MONO}" font-size="8.3">{leaf_short}</text>'
            )
        else:
            next_slot = total_seals + (idx - len(display_rows))
            prompt_txt = (
                "Açık satır · Aşağıdan mühür seç, ~20 sn içinde RFC-6962 makbuzun kazınsın →"
                if idx == len(display_rows)
                else "Open slot · Pick a wax seal below to engrave your cryptographic receipt"
            )
            row_svgs.append(
                f'<circle cx="52" cy="{y-4}" r="8.5" fill="none" stroke="{t["border"]}" stroke-width="1" stroke-dasharray="2.5 2.5"/>'
                f'<text x="80" y="{y}" fill="{t["ink_faint"]}" font-family="{MONO}" font-size="9.2">#{next_slot:04d}</text>'
                f'<text x="128" y="{y}" fill="{t["ink_faint"]}" font-family="{SANS}" font-size="10.9" font-style="italic">{html.escape(prompt_txt)}</text>'
                f'<text x="864" y="{y}" text-anchor="end" fill="{t["ink_faint"]}" font-family="{MONO}" font-size="8.2">OPEN SLOT</text>'
            )

    seal_word = "MÜHÜR" if total_seals == 1 else "MÜHÜR"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Defter-i Ziyaretçiyan — Etkileşimli Kriptografik Mühür Defteri">
  <defs>{bevel_defs(theme, "ledger")}</defs>
  <style>
    @keyframes dotBeat {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .beat {{ animation: dotBeat 2.4s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .beat {{ animation: none; }} }}
  </style>

  <rect x="1" y="1" width="{W-2}" height="{CH-2}" rx="4" fill="url(#bg-ledger-{theme})" stroke="url(#bvl-ledger-{theme})" stroke-width="1.0"/>

  <g>{hdr_svg}{sub_svg}</g>

  <rect x="612" y="26" width="252" height="28" rx="3" fill="{t['surface']}" stroke="{t['border']}" stroke-width="0.9"/>
  {diamond_drop(627, 40, 5.2, t['vermilion'])}
  <text x="637" y="43.5" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4" letter-spacing="0.7">ROOT</text>
  <text x="668" y="43.5" fill="{t['brass']}" font-family="{MONO}" font-size="8.8" font-weight="700">{root_hex[:12]}</text>
  <line x1="762" y1="32" x2="762" y2="48" stroke="{t['border']}" stroke-width="0.9"/>
  <text x="854" y="43.5" text-anchor="end" fill="{t['vermilion']}" font-family="{MONO}" font-size="8.4" font-weight="700" letter-spacing="0.8">{total_seals} {seal_word}</text>

  <line x1="36" y1="88" x2="{W-36}" y2="88" stroke="{t['border']}" stroke-width="1"/>
  <text x="52" y="80" text-anchor="middle" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.9" letter-spacing="1.1">SEAL</text>
  <text x="80" y="80" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.9" letter-spacing="1.1">NO</text>
  <text x="128" y="80" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.9" letter-spacing="1.1">SIGNATORY</text>
  <text x="246" y="80" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.9" letter-spacing="1.1">NOT · INSCRIPTION</text>
  <text x="596" y="80" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.9" letter-spacing="1.1">TARİH · ARCHIVAL DATE</text>
  <text x="864" y="80" text-anchor="end" fill="{t['ink_faint']}" font-family="{MONO}" font-size="7.9" letter-spacing="1.1">LEAF SHA-256</text>

  {"".join(row_svgs)}

  <text x="36" y="276" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.1" letter-spacing="0.6">BİR MÜHÜR SEÇ · PICK A WAX SEAL BELOW → GITHUB ACTIONS ~20 SN İÇİNDE RFC-6962 MAKBUZUNU DEFTERE KAZIR</text>
</svg>'''


# =====================================================================
# PLATE 4B — THREE BILINGUAL CLICKABLE WAX-SEAL BUTTONS (300 x 84 each)
# =====================================================================
def build_stamp_button(pos: int, seal_kind: str, theme: str, f_reg: CachedFont) -> str:
    t = THEMES[theme]
    left = [0, 4, 8][pos]
    cw, ch, bot = 292, 68, 16
    W, H = 300, ch + bot

    meta = {
        "vermilion": ("Sürh Mühür", "Stamp Vermilion Seal · Issue", t["vermilion"], t["vermilion_soft"]),
        "ink": ("Mürekkep Mühür", "Stamp Ink Seal · Issue", t["ink"], t["pill_bg"]),
        "brass": ("Ahar Mühür", "Stamp Ahar Seal · Issue", t["ink_muted"], t["brass_soft"]),
    }
    title, sub, accent, badge_bg = meta[seal_kind]
    t_svg, _ = f_reg.render(title, 62, 33, 19.5, t["ink"], letter_spacing=-0.15)
    med = wax_seal_medallion(32.0, 34.0, 15.0, seal_kind, theme)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)} — {html.escape(sub)}">
  <defs>{bevel_defs(theme, f"st-{seal_kind}")}</defs>
  <g transform="translate({left} 0)">
    <rect x="1" y="1" width="{cw-2}" height="{ch-2}" rx="4" fill="url(#bg-st-{seal_kind}-{theme})" stroke="{accent}" stroke-width="1.0" stroke-opacity="0.52"/>
    <rect x="2" y="2" width="{cw-4}" height="{ch-4}" rx="3" fill="{badge_bg}" opacity="0.32"/>
    {med}
    <g>{t_svg}</g>
    <text x="62" y="50" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.4" letter-spacing="0.4">{html.escape(sub)}</text>
    <text x="274" y="39" text-anchor="end" fill="{accent}" font-family="{MONO}" font-size="13" font-weight="700">↗</text>
  </g>
</svg>'''


# =====================================================================
# PLATE 5 — SIMPLIFIED 3-STAGE VERIFICATION CONDUIT (900 x 214)
# =====================================================================
def build_conduit(theme: str, f_reg: CachedFont) -> str:
    t = THEMES[theme]
    W, CH, BOT = 900, 200, 14
    H = CH + BOT

    stages = [
        ("01 · KALKAN · SU", "kvkk-ai-guard · silicon", "Sıfır PII sızıntısı · Mod-11 & Apple Silicon", "ZERO CLOUD LEAKS", False),
        ("02 · DİVAN · DENETİM", "divan · is-it-trash", "5 model çapraz sorgu · 8 motor ön-denetim", "AUTHOR != REVIEWER", False),
        ("03 · FİNAL · EKİM 2027", "Emynus Horizon", "Tüm araçların birleşeceği epistemik çekirdek", "CONVERGING OCT 2027", True),
    ]

    nodes, conduits = [], []
    bw, bh = 250, 92
    start_x, gap, y0 = 36, 39, 52
    for i, (tag, main, sub, foot, is_seal) in enumerate(stages):
        x = start_x + i * (bw + gap)
        stroke = t["vermilion"] if is_seal else t["border"]
        fill = t["vermilion_soft"] if is_seal else t["surface"]
        tag_col = t["vermilion"] if is_seal else t["brass"]
        main_svg, _ = f_reg.render(main, x + 16, y0 + 47, 19.5, t["ink"], letter_spacing=-0.2)
        nodes.append(
            f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{"1.45" if is_seal else "1.05"}"/>'
            f'<text x="{x+16}" y="{y0+21}" fill="{tag_col}" font-family="{MONO}" font-size="8.4" font-weight="700" letter-spacing="1.0">{html.escape(tag)}</text>'
            f'<g>{main_svg}</g>'
            f'<text x="{x+16}" y="{y0+66}" fill="{t["ink_sub"]}" font-family="{SANS}" font-size="10.4">{html.escape(sub)}</text>'
            f'<text x="{x+16}" y="{y0+82}" fill="{t["ink_faint"]}" font-family="{MONO}" font-size="7.6" letter-spacing="0.9">{foot}</text>'
        )
        if i < len(stages) - 1:
            x1, x2, ym = x + bw, x + bw + gap, y0 + bh / 2
            conduits.append(
                f'<line x1="{x1}" y1="{ym}" x2="{x2}" y2="{ym}" stroke="{t["ring_main"]}" stroke-width="1.3"/>'
                f'<line x1="{x1}" y1="{ym}" x2="{x2}" y2="{ym}" stroke="{t["brass"]}" stroke-width="2.0" class="pulse-fwd"/>'
                f'<polygon points="{x2-1},{ym} {x2-7},{ym-3.8} {x2-7},{ym+3.8}" fill="{t["brass"]}"/>'
            )

    x_seal = start_x + 2 * (bw + gap) + bw / 2
    x_audit = start_x + 1 * (bw + gap) + bw / 2
    y_bot = y0 + bh
    arc_d = f"M{x_seal:.1f} {y_bot} V{y_bot+28} H{x_audit:.1f} V{y_bot+4}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Yerel Doğrulama Hattı — Guard, Blind Audit, Seal">
  <defs>{bevel_defs(theme, "cond")}</defs>
  <style>
    @keyframes flowFwd {{ from {{ stroke-dashoffset: 24; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes flowBack {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: 32; }} }}
    .pulse-fwd {{ stroke-dasharray: 6 6; animation: flowFwd 1.2s linear infinite; }}
    .pulse-back {{ stroke-dasharray: 6 6; animation: flowBack 2.2s linear infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .pulse-fwd, .pulse-back {{ animation: none; }} }}
  </style>

  <rect x="1" y="1" width="{W-2}" height="{CH-2}" rx="4" fill="url(#bg-cond-{theme})" stroke="url(#bvl-cond-{theme})" stroke-width="1.0"/>

  <text x="36" y="32" fill="{t['brass']}" font-family="{MONO}" font-size="9.0" font-weight="600" letter-spacing="1.5">YEREL DOĞRULAMA HATTI · LOCAL VERIFICATION PIPELINE</text>
  <text x="{W-36}" y="32" text-anchor="end" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.7" letter-spacing="1.1">GUARD → AUDIT → SEAL</text>

  {"".join(conduits)}
  {"".join(nodes)}

  <path d="{arc_d}" fill="none" stroke="{t['vermilion']}" stroke-width="1.3" opacity="0.82" class="pulse-back"/>
  <polygon points="{x_audit:.1f},{y_bot+1} {x_audit-4.2:.1f},{y_bot+8} {x_audit+4.2:.1f},{y_bot+8}" fill="{t['vermilion']}"/>
  <rect x="466" y="{y_bot+17}" width="254" height="22" rx="4" fill="{t['bg0']}" stroke="{t['border_soft']}" stroke-width="0.9"/>
  <text x="593" y="{y_bot+31}" text-anchor="middle" fill="{t['vermilion']}" font-family="{MONO}" font-size="8.3" font-weight="600" letter-spacing="1.0">KÖR ÇAPRAZ DENETİM · AUTHOR != REVIEWER</text>
</svg>'''


# =====================================================================
# PLATE 6 — MINIMAL SEALED COLOPHON (900 x 64)
# =====================================================================
def build_colophon(theme: str, f_reg: CachedFont, cal: dict) -> str:
    t = THEMES[theme]
    W, H = 900, 64
    sig_svg, sig_w = f_reg.render("ceminson", 36, 44, 21.5, t["ink"], letter_spacing=-0.2)
    drop_svg = diamond_drop(36 + sig_w + 5.5, 41.5, 5.8, t["vermilion"])
    sep_x = 36 + sig_w + 22
    synced = f'{str(cal["gregorian"]).upper()} · {str(cal["hijri"]).upper()}'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="ceminson — Istanbul, ORCID 0009-0003-1820-1951, emanetarsiv.com">
  <style>
    @keyframes beat {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .hb {{ animation: beat 3.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .hb {{ animation: none; }} }}
  </style>
  {brush_rule(36, W-36, 10, t['ink'], opacity=0.25, h=1.5)}
  <g class="hb">{diamond_drop(W / 2, 10, 6.8, t['vermilion'])}</g>

  <g>{sig_svg}{drop_svg}</g>
  <line x1="{sep_x:.1f}" y1="28" x2="{sep_x:.1f}" y2="46" stroke="{t['border']}" stroke-width="1"/>
  <text x="{sep_x+15:.1f}" y="41" fill="{t['ink_muted']}" font-family="{MONO}" font-size="8.9" letter-spacing="0.9">İSTANBUL · ORCID 0009-0003-1820-1951 · {html.escape(synced)}</text>
  <text x="{W-36}" y="41" text-anchor="end" fill="{t['brass']}" font-family="{MONO}" font-size="9.2" font-weight="600" letter-spacing="1.3">EMANETARSIV.COM</text>
</svg>'''


def validate_svg(path: Path) -> None:
    ET.fromstring(path.read_text(encoding="utf-8"))


def main() -> None:
    gc = json.loads((DATA / "glyph_cache.json").read_text(encoding="utf-8"))
    f_reg = CachedFont(gc["regular"])
    f_ita = CachedFont(gc["italic"])
    duo = json.loads((DATA / "portrait_duotone.json").read_text(encoding="utf-8"))
    tel = json.loads((DATA / "telemetry.json").read_text(encoding="utf-8"))
    ledger = json.loads((DATA / "receipts.json").read_text(encoding="utf-8"))
    craft = json.loads((DATA / "emanet_metrics.json").read_text(encoding="utf-8"))

    dt_iso = tel.get("date_istanbul")
    cal_dt = datetime.date.fromisoformat(dt_iso) if dt_iso else None
    cal = triple_date_info(cal_dt)

    ASSETS.mkdir(parents=True, exist_ok=True)
    written: List[Path] = []
    for theme in ("dark", "light"):
        files = {
            f"v5-hero-{theme}.svg": build_hero(theme, f_reg, f_ita, duo, tel, ledger, cal),
            f"v5-pulse-{theme}.svg": build_pulse(theme, f_reg, f_ita, tel, cal),
            f"v5-world-guard-{theme}.svg": build_world_guard(theme, f_reg, tel),
            f"v5-world-archive-{theme}.svg": build_world_archive(theme, f_reg, duo, craft),
            f"v5-world-kernel-{theme}.svg": build_world_kernel(theme, f_reg),
            f"v5-craft-{theme}.svg": build_craft(theme, f_reg, f_ita, craft),
            f"v5-ledger-{theme}.svg": build_ledger(theme, f_reg, f_ita, ledger),
            f"v5-stamp-vermilion-{theme}.svg": build_stamp_button(0, "vermilion", theme, f_reg),
            f"v5-stamp-ink-{theme}.svg": build_stamp_button(1, "ink", theme, f_reg),
            f"v5-stamp-brass-{theme}.svg": build_stamp_button(2, "brass", theme, f_reg),
            f"v5-conduit-{theme}.svg": build_conduit(theme, f_reg),
            f"v5-colophon-{theme}.svg": build_colophon(theme, f_reg, cal),
        }
        for fname, content in files.items():
            out = ASSETS / fname
            out.write_text(content, encoding="utf-8")
            validate_svg(out)
            written.append(out)

    print(f"OK: built & XML-validated {len(written)} v5.2 dual-theme editorial SVGs (root={ledger['merkle_root'][:12]})")


if __name__ == "__main__":
    main()
