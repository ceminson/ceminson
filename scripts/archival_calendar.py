#!/usr/bin/env python3
"""Pure-stdlib Gregorian <-> Hijri (Tabular/Kuwaiti) <-> Rumi <-> Lunar Phase engine.

Zero external dependencies. Used identically on local macOS and GitHub Actions Linux.
"""
from __future__ import annotations

import datetime
import math
from typing import Dict, Tuple

HIJRI_MONTHS = [
    "Muharrem", "Safer", "Rebiulevvel", "Rebiulahir",
    "Cemaziyelevvel", "Cemaziyelahir", "Receb", "Saban",
    "Ramazan", "Sevval", "Zilkade", "Zilhicce",
]

RUMI_MONTHS = [
    "Kanunusani", "Subat", "Mart", "Nisan", "Mayis", "Haziran",
    "Temmuz", "Agustos", "Eylul", "Tesrinievvel", "Tesrinisani", "Kanunuevvel",
]

EN_MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def gregorian_to_jd(y: int, m: int, d: int) -> int:
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524


def date_to_hijri(dt: datetime.date) -> Tuple[int, int, int, str]:
    jd = gregorian_to_jd(dt.year, dt.month, dt.day)
    l = jd - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    m = (24 * l) // 709
    d = l - (709 * m) // 24
    y = 30 * n + j - 30
    return y, m, d, HIJRI_MONTHS[m - 1]


def date_to_rumi(dt: datetime.date) -> Tuple[int, int, int, str]:
    # Post-1917 Ottoman Rumi calendar: 13-day Julian offset, year = Julian year - 584
    jul = dt - datetime.timedelta(days=13)
    ry = jul.year - 584
    return ry, jul.month, jul.day, RUMI_MONTHS[jul.month - 1]


def lunar_phase(dt: datetime.date) -> Tuple[float, str]:
    # Known new moon: 2000-01-06 18:14 UTC
    synodic = 29.53058867
    days = (dt - datetime.date(2000, 1, 6)).days - 0.76
    phase = (days % synodic) / synodic
    if phase < 0.03 or phase >= 0.97:
        name = "New Moon"
    elif phase < 0.22:
        name = "Waxing Crescent"
    elif phase < 0.28:
        name = "First Quarter"
    elif phase < 0.47:
        name = "Waxing Gibbous"
    elif phase < 0.53:
        name = "Full Moon"
    elif phase < 0.72:
        name = "Waning Gibbous"
    elif phase < 0.78:
        name = "Last Quarter"
    else:
        name = "Waning Crescent"
    return round(phase, 4), name


def moon_svg_icon(cx: float, cy: float, r: float, phase: float, lit_color: str, dark_color: str, ring_color: str) -> str:
    """Render an accurate waxing/waning lunar phase disc as clean SVG geometry."""
    # Waxing: right side lit (0 -> 0.5); Waning: left side lit (0.5 -> 1.0)
    angle = phase * 2.0 * math.pi
    rx = abs(math.cos(angle)) * r
    if phase < 0.03 or phase >= 0.97:
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{dark_color}" stroke="{ring_color}" stroke-width="0.9"/>'
    if 0.47 <= phase <= 0.53:
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{lit_color}" stroke="{ring_color}" stroke-width="0.9"/>'

    top_y = cy - r
    bot_y = cy + r
    if phase < 0.5:
        # Right hemisphere is lit; terminator curves left (crescent) or right (gibbous)
        sweep_term = 0 if phase < 0.25 else 1
        d = (
            f"M{cx:.1f} {top_y:.1f} "
            f"A{r:.1f} {r:.1f} 0 0 1 {cx:.1f} {bot_y:.1f} "
            f"A{rx:.2f} {r:.1f} 0 0 {sweep_term} {cx:.1f} {top_y:.1f} Z"
        )
    else:
        # Left hemisphere is lit; terminator curves right (gibbous) or left (crescent)
        sweep_term = 1 if phase < 0.75 else 0
        d = (
            f"M{cx:.1f} {top_y:.1f} "
            f"A{r:.1f} {r:.1f} 0 0 0 {cx:.1f} {bot_y:.1f} "
            f"A{rx:.2f} {r:.1f} 0 0 {sweep_term} {cx:.1f} {top_y:.1f} Z"
        )
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{dark_color}" stroke="{ring_color}" stroke-width="0.85"/>'
        f'<path d="{d}" fill="{lit_color}"/>'
    )


def istanbul_today() -> datetime.date:
    tz_ist = datetime.timezone(datetime.timedelta(hours=3))
    return datetime.datetime.now(tz_ist).date()


def triple_date_info(dt: datetime.date | None = None) -> Dict[str, object]:
    if dt is None:
        dt = istanbul_today()
    hy, hm, hd, h_name = date_to_hijri(dt)
    ry, rm, rd, r_name = date_to_rumi(dt)
    phase, phase_name = lunar_phase(dt)
    greg_short = f"{dt.day:02d} {EN_MONTHS[dt.month - 1]} {dt.year}"
    return {
        "iso": dt.isoformat(),
        "gregorian": greg_short,
        "hijri": f"{hd} {h_name} {hy}",
        "rumi": f"{rd} {r_name} {ry}",
        "moon_phase": phase,
        "moon_name": phase_name,
    }
