#!/usr/bin/env python3
"""Build dual-theme Living-Ink v6 plates for github.com/ceminson:
  1. assets/v6-mind-constellation-{dark,light}.svg  (replaces 50-week flatline seismograph)
  2. assets/v6-themis-flagship-{dark,light}.svg     (Invitation-Only Private Legal OS plate)
"""
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "dark": {
        "bg0": "#111216",
        "bg1": "#090A0D",
        "bg2": "#0E0F13",
        "bvl0": "#2D2924",
        "bvl1": "#171513",
        "ink": "#F4EFE3",
        "muted": "#9E9587",
        "subtle": "#665E54",
        "hair": "#1E1C19",
        "card_bg": "#0E1015",
        "card_stroke": "#24211D",
        "red": "#D92B1C",
        "red_soft": "rgba(217,43,28,0.14)",
        "arc": "#38332C",
        "rule_op": "0.22",
    },
    "light": {
        "bg0": "#F7F0E0",
        "bg1": "#EEE4CE",
        "bg2": "#F7F0E0",
        "bvl0": "#CFC3AC",
        "bvl1": "#DDD2BC",
        "ink": "#211B16",
        "muted": "#54473D",
        "subtle": "#85786B",
        "hair": "#D8CCB6",
        "card_bg": "#FAF5E8",
        "card_stroke": "#D6C9B2",
        "red": "#B0180E",
        "red_soft": "rgba(176,24,14,0.10)",
        "arc": "#C8BAA1",
        "rule_op": "0.20",
    },
}


def build_mind_constellation(mode: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="278" viewBox="0 0 900 278" role="img" aria-label="Tek Beyin Beş Oda — Living Mind Architecture and Measured Empirical Benchmarks">
  <defs>
    <linearGradient id="bg-mind-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="55%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="bvl-mind-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['bvl0']}"/>
      <stop offset="100%" stop-color="{t['bvl1']}"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes pulseRing {{ 0%, 100% {{ opacity: 0.9; }} 50% {{ opacity: 0.35; }} }}
    .ring-pulse {{ animation: pulseRing 3.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ .ring-pulse {{ animation: none; }} }}
  </style>

  <rect x="1" y="1" width="898" height="262" rx="4" fill="url(#bg-mind-{mode})" stroke="url(#bvl-mind-{mode})" stroke-width="1.0"/>

  <!-- Header -->
  <text x="36" y="42" fill="{t['ink']}" font-family="Georgia, 'Times New Roman', serif" font-size="22" font-weight="600">Tek Beyin, <tspan fill="{t['red']}" font-style="italic">Beş Oda.</tspan></text>
  <text x="292" y="42" fill="{t['muted']}" font-family="Georgia, 'Times New Roman', serif" font-size="13.5" font-style="italic">One living mind, five converging rooms.</text>
  <polygon points="622.5,35.6 619.6,33.8 617.5,36.4 620.4,38.2" fill="{t['red']}"/>
  <text x="630" y="39.5" fill="{t['muted']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.5" letter-spacing="0.9">EMPIRICAL TELEMETRY · 0 RUNTIME DEPS</text>

  <!-- Subtle Hairline -->
  <path d="M36.0 60.0 Q267.8 59.2 599.0 59.6 Q846.0 59.9 864.0 60.0 Q599.0 60.7 267.8 60.5 Z" fill="{t['ink']}" opacity="{t['rule_op']}"/>
  <line x1="604" y1="74" x2="604" y2="244" stroke="{t['hair']}" stroke-width="1"/>

  <!-- Left: 5-Room Constellation converging on central Surh nucleus -->
  <text x="36" y="82" fill="{t['subtle']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.0" letter-spacing="1.1">LIVING MIND ARCHITECTURE · FIVE INTERCONNECTED ROOMS</text>

  <!-- Orbital rings & spokes around nucleus (310, 166) -->
  <circle cx="310" cy="166" r="56" fill="none" stroke="{t['arc']}" stroke-width="0.8" stroke-dasharray="2 4"/>
  <circle cx="310" cy="166" r="24" fill="{t['red_soft']}" stroke="{t['red']}" stroke-width="1.1" class="ring-pulse"/>
  <circle cx="310" cy="166" r="5.5" fill="{t['red']}"/>

  <!-- Spokes to 5 rooms -->
  <line x1="310" y1="166" x2="178" y2="114" stroke="{t['arc']}" stroke-width="1.0"/>
  <line x1="310" y1="166" x2="178" y2="218" stroke="{t['arc']}" stroke-width="1.0"/>
  <line x1="310" y1="166" x2="442" y2="114" stroke="{t['arc']}" stroke-width="1.0"/>
  <line x1="310" y1="166" x2="442" y2="218" stroke="{t['arc']}" stroke-width="1.0"/>
  <line x1="310" y1="166" x2="310" y2="104" stroke="{t['arc']}" stroke-width="1.0"/>

  <!-- Center Label -->
  <text x="310" y="210" text-anchor="middle" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.2" font-weight="700" letter-spacing="1.1">EMYNUS · OCT 2027</text>
  <text x="310" y="224" text-anchor="middle" fill="{t['subtle']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="7.4">CONVERGENCE NUCLEUS</text>

  <!-- Node 01: Top-Left (Law & Arbitration) -->
  <rect x="36" y="96" width="150" height="44" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <circle cx="186" cy="118" r="3.2" fill="{t['ink']}"/>
  <text x="48" y="113" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="7.6" font-weight="700">01 · LAW &amp; ARBITRATION</text>
  <text x="48" y="128" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">TR · ICC · EDAC · Paris</text>

  <!-- Node 02: Bottom-Left (Ottoman Archives) -->
  <rect x="36" y="196" width="150" height="44" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <circle cx="186" cy="218" r="3.2" fill="{t['ink']}"/>
  <text x="48" y="213" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="7.6" font-weight="700">02 · OTTOMAN ARCHIVES</text>
  <text x="48" y="228" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">1,687 pp · 16,296 villages</text>

  <!-- Node 03: Top-Center (Single-Ink Craft) -->
  <rect x="234" y="88" width="152" height="36" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <circle cx="310" cy="124" r="3.2" fill="{t['ink']}"/>
  <text x="310" y="103" text-anchor="middle" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="7.4" font-weight="700">03 · SINGLE-INK CRAFT</text>
  <text x="310" y="116" text-anchor="middle" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.2" font-weight="600">emanetarsiv.com · 0 Slop</text>

  <!-- Node 04: Top-Right (Verification) -->
  <rect x="434" y="96" width="150" height="44" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <circle cx="434" cy="118" r="3.2" fill="{t['ink']}"/>
  <text x="446" y="113" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="7.6" font-weight="700">04 · PROOF &amp; AUDIT</text>
  <text x="446" y="128" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">2+ Sources · Disk Claims</text>

  <!-- Node 05: Bottom-Right (Open Source) -->
  <rect x="434" y="196" width="150" height="44" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <circle cx="434" cy="218" r="3.2" fill="{t['ink']}"/>
  <text x="446" y="213" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="7.6" font-weight="700">05 · OPEN-SOURCE VAULT</text>
  <text x="446" y="228" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">6 Live · 6 Sealed · MIT</text>

  <!-- Right Panel: Measured Live Telemetry (No Flatlines, Pure Verified Proof) -->
  <text x="626" y="82" fill="{t['subtle']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.0" letter-spacing="1.1">LIVE MEASURED BENCHMARKS</text>

  <text x="626" y="114" fill="{t['ink']}" font-family="Georgia, 'Times New Roman', serif" font-size="22" font-weight="600">0.13 <tspan font-size="11" fill="{t['red']}" font-family="ui-monospace, Menlo, monospace">ms</tspan></text>
  <text x="720" y="106" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.4" font-weight="600">Mod-11 / Mod-97 Firewall</text>
  <text x="720" y="119" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.8">0 B leak · 0 false alarms</text>
  <line x1="626" y1="130" x2="864" y2="130" stroke="{t['hair']}" stroke-width="0.9"/>

  <text x="626" y="156" fill="{t['ink']}" font-family="Georgia, 'Times New Roman', serif" font-size="22" font-weight="600">0.30 <tspan font-size="11" fill="{t['red']}" font-family="ui-monospace, Menlo, monospace">ms</tspan></text>
  <text x="720" y="148" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.4" font-weight="600">Decimal Arithmetic Gate</text>
  <text x="720" y="161" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.8">0 float drift · leap-year</text>
  <line x1="626" y1="172" x2="864" y2="172" stroke="{t['hair']}" stroke-width="0.9"/>

  <text x="626" y="198" fill="{t['ink']}" font-family="Georgia, 'Times New Roman', serif" font-size="22" font-weight="600">185 <tspan font-size="11" fill="{t['red']}" font-family="ui-monospace, Menlo, monospace">KB</tspan></text>
  <text x="720" y="190" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.4" font-weight="600">Apple Silicon Swift MCP</text>
  <text x="720" y="203" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.8">on-device LLM · 0 deps</text>
  <line x1="626" y1="214" x2="864" y2="214" stroke="{t['hair']}" stroke-width="0.9"/>

  <text x="626" y="240" fill="{t['red']}" font-family="Georgia, 'Times New Roman', serif" font-size="22" font-weight="600">100<tspan font-size="11" fill="{t['muted']}" font-family="ui-monospace, Menlo, monospace">/100</tspan></text>
  <text x="720" y="232" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.4" font-weight="600">Pre-Push Repo Hygiene</text>
  <text x="720" y="245" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.8">3 live web labs · 0 404s</text>
</svg>'''


def build_themis_flagship(mode: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="218" viewBox="0 0 900 218" role="img" aria-label="themis-is-overrated — Private Office Legal OS Flagship (Istanbul, Paris, London)">
  <defs>
    <linearGradient id="bg-themis-{mode}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['bg0']}"/>
      <stop offset="55%" stop-color="{t['bg1']}"/>
      <stop offset="100%" stop-color="{t['bg2']}"/>
    </linearGradient>
    <linearGradient id="bvl-themis-{mode}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['bvl0']}"/>
      <stop offset="100%" stop-color="{t['bvl1']}"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="898" height="202" rx="4" fill="url(#bg-themis-{mode})" stroke="url(#bvl-themis-{mode})" stroke-width="1.0"/>
  <rect x="1" y="1" width="4" height="202" rx="2" fill="{t['red']}"/>

  <!-- Eyebrow -->
  <polygon points="39.5,27.6 36.6,25.8 34.5,28.4 37.4,30.2" fill="{t['red']}"/>
  <text x="48" y="31.5" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.6" font-weight="700" letter-spacing="1.2">PRIVATE OFFICE FLAGSHIP · INVITATION ONLY · OPEN CORE</text>
  <text x="864" y="31.5" text-anchor="end" fill="{t['muted']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.5" letter-spacing="1.0">ISTANBUL · PARIS · LONDON · TR / EN / FR</text>

  <!-- Title & Subtitle -->
  <text x="36" y="68" fill="{t['ink']}" font-family="Georgia, 'Times New Roman', serif" font-size="28" font-weight="600">themis-is-overrated<tspan fill="{t['red']}">.</tspan></text>
  <rect x="366" y="49" width="96" height="20" rx="2" fill="{t['red_soft']}" stroke="{t['red']}" stroke-width="0.9"/>
  <text x="414" y="62.5" text-anchor="middle" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.2" font-weight="700" letter-spacing="0.8">PRIVATE · v3.2</text>
  <text x="36" y="90" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="11.5">Sovereign Legal OS for domestic litigation &amp; international arbitration — private firm distribution, zero cloud document lock-in.</text>

  <!-- 4 Pillar Cells -->
  <rect x="36" y="106" width="198" height="58" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <text x="48" y="125" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.2" font-weight="700">22 LIVE TR LEGAL TOOLS</text>
  <text x="48" y="141" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">High Courts &amp; 11 Agencies</text>
  <text x="48" y="154" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.6">full-text proof · daily RG</text>

  <rect x="246" y="106" width="198" height="58" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <text x="258" y="125" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.2" font-weight="700">26 PRACTICE PROTOCOLS</text>
  <text x="258" y="141" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">ICC · EDAC · FIDIC · Paris</text>
  <text x="258" y="154" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.6">IBA 2024 · Redfern · 3 langs</text>

  <rect x="456" y="106" width="198" height="58" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <text x="468" y="125" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.2" font-weight="700">11 ZERO-CLOUD ENGINES</text>
  <text x="468" y="141" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">PII · Decimal · Cross-Exam</text>
  <text x="468" y="154" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.6">FTS5 impeachment · 0-100 gate</text>

  <rect x="666" y="106" width="198" height="58" rx="3" fill="{t['card_bg']}" stroke="{t['card_stroke']}" stroke-width="1"/>
  <text x="678" y="125" fill="{t['red']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.2" font-weight="700">OPEN CORE MODEL</text>
  <text x="678" y="141" fill="{t['ink']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" font-weight="600">Core Private · Atoms MIT</text>
  <text x="678" y="154" fill="{t['subtle']}" font-family="ui-monospace, Menlo, monospace" font-size="7.6">9/9 cross-OS CI · 100/100</text>

  <!-- Footer -->
  <text x="36" y="187" fill="{t['subtle']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.0" letter-spacing="0.6">PUBLIC ATOMIC MODULES EXTRACTED FROM THIS SYSTEM: kvkk-ai-guard · atma-ziya · divan-i-humayun · bilirkisi-matematik-bilmiyor (sealed)</text>
  <text x="864" y="187" text-anchor="end" fill="{t['muted']}" font-family="ui-monospace, 'SF Mono', Menlo, Consolas, monospace" font-size="8.0">ACCESS: PRIVATE REPO</text>
</svg>'''


def main():
    for mode in ("dark", "light"):
        (ASSETS / f"v6-mind-constellation-{mode}.svg").write_text(build_mind_constellation(mode), encoding="utf-8")
        (ASSETS / f"v6-themis-flagship-{mode}.svg").write_text(build_themis_flagship(mode), encoding="utf-8")
    print("Generated 4 v6 dual-theme SVG plates.")


if __name__ == "__main__":
    main()
