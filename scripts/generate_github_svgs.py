#!/usr/bin/env python3
"""Fetch live GitHub metrics & 52-week contribution calendar and render
flat-cel anime dual-theme SVGs (light & dark) with zero third-party deps.

Generates:
  - assets/live-github-stats-{light,dark}.svg
  - assets/live-top-languages-{light,dark}.svg
  - assets/live-pond-contrib-{light,dark}.svg

Works both in GitHub Actions (using GITHUB_TOKEN via GraphQL API) and
locally without a token (falling back to public REST + contributions HTML).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

USERNAME = os.environ.get("GITHUB_USERNAME", "longdaydream40")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

FONT_SANS = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans CJK SC', 'Segoe UI', system-ui, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, monospace"

THEMES = {
    "light": {
        "card_bg": "#FFFFFF",
        "sub_bg": "#F7FBFE",
        "stroke": "#64829E",
        "stroke_soft": "#C5DFEE",
        "shadow": "#DCEEF9",
        "ink": "#2B4055",
        "ink_mid": "#536E87",
        "ink_muted": "#829CB3",
        "orange": "#FFB56F",
        "orange_deep": "#E78C3E",
        "orange_soft": "#FFF2E4",
        "blue": "#84CBF0",
        "blue_deep": "#4EA5D6",
        "blue_soft": "#E9F6FE",
        "green": "#94D6A8",
        "green_deep": "#58B376",
        "green_soft": "#EBF8EF",
        "ruby": "#DF5D6B",
        "white": "#FFFFFF",
        "pond_bg": "#F4FAFE",
        "levels": ["#E8F4FC", "#C6E8FA", "#96DABF", "#6AC0E8", "#FFA85E"],
        "lang_colors": ["#6AC0E8", "#FFB46E", "#8AD6A6", "#9AAEE8", "#F4CA6E", "#A6BACD"],
    },
    "dark": {
        "card_bg": "#141D2B",
        "sub_bg": "#1B283B",
        "stroke": "#446180",
        "stroke_soft": "#283D56",
        "shadow": "#090F18",
        "ink": "#EDF4FA",
        "ink_mid": "#B0C5DA",
        "ink_muted": "#7A93AD",
        "orange": "#FFBC7D",
        "orange_deep": "#FFB067",
        "orange_soft": "#2F241D",
        "blue": "#8AD2F5",
        "blue_deep": "#7AC7EE",
        "blue_soft": "#182D41",
        "green": "#94DDB0",
        "green_deep": "#7FD19E",
        "green_soft": "#172E25",
        "ruby": "#F07A87",
        "white": "#F4F8FC",
        "pond_bg": "#101A28",
        "levels": ["#1B2A3E", "#234360", "#2F6C77", "#4DA5CC", "#FFB873"],
        "lang_colors": ["#7CC9EE", "#FFBC7D", "#94DDB0", "#A6B9F2", "#F5D282", "#7E96AE"],
    },
}


def http_get(url: str, headers: dict[str, str] | None = None) -> str:
    hdrs = {"User-Agent": "XI-AUTOMATION-Profile-Updater"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8", errors="replace")


def http_post_json(url: str, payload: dict, headers: dict[str, str]) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_via_graphql(username: str, token: str) -> dict:
    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            isFork
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    resp = http_post_json(
        "https://api.github.com/graphql",
        {"query": query, "variables": {"login": username}},
        {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "XI-AUTOMATION-Profile-Updater",
        },
    )
    if "errors" in resp:
        raise RuntimeError(f"GraphQL error: {resp['errors']}")

    user = resp["data"]["user"]
    repos = user["repositories"]["nodes"]
    own_repos = [r for r in repos if not r["isFork"]]
    stars = sum(r["stargazerCount"] for r in own_repos)

    lang_bytes: Counter[str] = Counter()
    for r in own_repos:
        if r["name"].lower() == username.lower():
            continue
        for edge in r["languages"]["edges"]:
            lang_bytes[edge["node"]["name"]] += edge["size"]

    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = []
    for w in cal["weeks"]:
        days = []
        for d in w["contributionDays"]:
            days.append(
                {
                    "date": d["date"],
                    "count": d["contributionCount"],
                    "level": level_map.get(d["contributionLevel"], 0),
                }
            )
        weeks.append(days)

    return {
        "public_repos": user["repositories"]["totalCount"],
        "stars": stars,
        "followers": user["followers"]["totalCount"],
        "total_contributions": cal["totalContributions"],
        "lang_bytes": lang_bytes,
        "weeks": weeks,
    }


def fetch_via_public(username: str) -> dict:
    user = json.loads(http_get(f"https://api.github.com/users/{username}"))
    repos = json.loads(http_get(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner"))
    own_repos = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own_repos)

    lang_bytes: Counter[str] = Counter()
    for r in own_repos:
        if r["name"].lower() == username.lower():
            continue
        try:
            langs = json.loads(http_get(r["languages_url"]))
            for k, v in langs.items():
                lang_bytes[k] += v
        except Exception:
            if r.get("language"):
                lang_bytes[r["language"]] += max(1000, r.get("size", 1) * 100)

    # Parse public GitHub contribution calendar
    html = http_get(f"https://github.com/users/{username}/contributions")
    pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not pairs:
        pairs = [(d, lv) for lv, d in re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)]

    m_total = re.search(r"([\d,]+)\s+contributions\s+in\s+the\s+last\s+year", html)
    total_contribs = int(m_total.group(1).replace(",", "")) if m_total else 0

    day_map = {d: int(lv) for d, lv in pairs}
    sorted_dates = sorted(day_map.keys())
    weeks: list[list[dict]] = []
    if sorted_dates:
        current_week: list[dict] = []
        for date_str in sorted_dates:
            d_obj = dt.date.fromisoformat(date_str)
            dow = (d_obj.weekday() + 1) % 7  # Sunday=0 .. Saturday=6
            if dow == 0 and current_week:
                weeks.append(current_week)
                current_week = []
            current_week.append({"date": date_str, "count": day_map[date_str], "level": day_map[date_str]})
        if current_week:
            weeks.append(current_week)

    return {
        "public_repos": user.get("public_repos", len(repos)),
        "stars": stars,
        "followers": user.get("followers", 0),
        "total_contributions": total_contribs,
        "lang_bytes": lang_bytes,
        "weeks": weeks,
    }


def fetch_github_data() -> dict:
    if GITHUB_TOKEN:
        try:
            return fetch_via_graphql(USERNAME, GITHUB_TOKEN)
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed ({exc}), falling back to public endpoints.")
    return fetch_via_public(USERNAME)


def save_svg(filename: str, content: str) -> None:
    (ASSETS / filename).write_text(content.strip() + "\n", encoding="utf-8")


# =============================================================================
# 1. Flat-Cel GitHub Stats Card (474 x 216)
# =============================================================================

def render_stats_card(data: dict, t: dict) -> str:
    repos = data["public_repos"]
    stars = data["stars"]
    contribs = data["total_contributions"]
    top_lang = data["lang_bytes"].most_common(1)[0][0] if data["lang_bytes"] else "Python"
    updated = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y.%m.%d")

    tiles = [
        ("公开仓库", "PUBLIC REPOS", str(repos), t["blue"], t["blue_deep"], t["blue_soft"]),
        ("收获星标", "TOTAL STARS", str(stars), t["orange"], t["orange_deep"], t["orange_soft"]),
        ("年度贡献", "YEAR CONTRIBS", str(contribs), t["green"], t["green_deep"], t["green_soft"]),
    ]

    tiles_svg = []
    for idx, (zh, en, val, fill_c, deep_c, soft_c) in enumerate(tiles):
        x = 24 + idx * 144
        tiles_svg.append(f"""
  <g transform="translate({x}, 76)">
    <rect x="2" y="3" width="132" height="90" rx="15" fill="{t['shadow']}" opacity="0.65"/>
    <rect width="132" height="90" rx="15" fill="{soft_c}" stroke="{t['stroke']}" stroke-width="1.3"/>
    <circle cx="18" cy="20" r="4" fill="{fill_c}"/>
    <text x="29" y="24" fill="{t['ink_mid']}" font-size="11.5" class="label">{zh}</text>
    <text x="16" y="61" fill="{t['ink']}" font-size="28" class="num">{escape(val)}</text>
    <text x="16" y="79" fill="{deep_c}" font-size="9" class="mono">{en}</text>
  </g>""")

    return f"""<svg width="474" height="216" viewBox="0 0 474 216" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .heading {{ font-family: {FONT_SANS}; font-weight: 700; }}
    .label {{ font-family: {FONT_SANS}; font-weight: 600; }}
    .num {{ font-family: {FONT_SANS}; font-weight: 800; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; letter-spacing: 0.7px; }}
  </style>

  <!-- Card Shell -->
  <rect x="10" y="10" width="456" height="198" rx="20" fill="{t['shadow']}"/>
  <rect x="6" y="6" width="456" height="198" rx="20" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.55"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <rect width="10" height="24" rx="5" fill="{t['orange']}"/>
    <text x="20" y="18" fill="{t['ink']}" font-size="16" class="heading">GitHub 概览</text>
    <text x="122" y="17.5" fill="{t['ink_muted']}" font-size="11" class="mono">@{escape(USERNAME)}</text>
  </g>
  <!-- Main stack pill -->
  <g transform="translate(332, 24)">
    <rect width="112" height="24" rx="12" fill="{t['blue_soft']}" stroke="{t['blue']}" stroke-width="1.15"/>
    <circle cx="14" cy="12" r="3.5" fill="{t['blue_deep']}"/>
    <text x="64" y="16" text-anchor="middle" fill="{t['ink']}" font-size="11" class="mono">{escape(top_lang)}</text>
  </g>

  {''.join(tiles_svg)}

  <!-- Footer meta -->
  <text x="24" y="189" fill="{t['ink_muted']}" font-size="10.5" class="mono">XI AUTOMATION · LIVE SYNC {updated}</text>
  <circle cx="436" cy="185" r="3.2" fill="{t['green']}"/>
  <circle cx="424" cy="185" r="3.2" fill="{t['blue']}"/>
  <circle cx="412" cy="185" r="3.2" fill="{t['orange']}"/>
</svg>"""


# =============================================================================
# 2. Flat-Cel Top Languages Card (430 x 216)
# =============================================================================

def render_languages_card(data: dict, t: dict) -> str:
    lang_bytes: Counter[str] = data["lang_bytes"]
    total = sum(lang_bytes.values()) or 1
    top5 = lang_bytes.most_common(5)
    top5_sum = sum(v for _, v in top5)
    entries = list(top5)
    if total > top5_sum:
        entries.append(("Other", total - top5_sum))

    colors = t["lang_colors"]
    bar_x = 24
    bar_w = 376
    bar_segments = []
    cur_x = float(bar_x)
    for idx, (lang, val) in enumerate(entries):
        seg_w = max(4.0, bar_w * (val / total))
        if idx == len(entries) - 1:
            seg_w = max(2.0, bar_x + bar_w - cur_x)
        color = colors[idx % len(colors)]
        bar_segments.append(
            f'<rect x="{cur_x:.1f}" y="76" width="{seg_w:.1f}" height="15" fill="{color}"/>'
        )
        cur_x += seg_w

    legend_svg = []
    for idx, (lang, val) in enumerate(entries):
        col = idx % 2
        row = idx // 2
        lx = 26 + col * 194
        ly = 116 + row * 24
        pct = f"{(val / total) * 100:.1f}%"
        color = colors[idx % len(colors)]
        legend_svg.append(f"""
  <g transform="translate({lx}, {ly})">
    <circle cx="6" cy="-4" r="5" fill="{color}" stroke="{t['stroke']}" stroke-width="1"/>
    <text x="19" y="0" fill="{t['ink']}" font-size="12.5" class="label">{escape(lang)}</text>
    <text x="174" y="0" text-anchor="end" fill="{t['ink_mid']}" font-size="11.5" class="mono">{pct}</text>
  </g>""")

    return f"""<svg width="430" height="216" viewBox="0 0 430 216" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .heading {{ font-family: {FONT_SANS}; font-weight: 700; }}
    .label {{ font-family: {FONT_SANS}; font-weight: 600; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; letter-spacing: 0.5px; }}
  </style>

  <!-- Card Shell -->
  <rect x="10" y="10" width="412" height="198" rx="20" fill="{t['shadow']}"/>
  <rect x="6" y="6" width="412" height="198" rx="20" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.55"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <rect width="10" height="24" rx="5" fill="{t['blue']}"/>
    <text x="20" y="18" fill="{t['ink']}" font-size="16" class="heading">语言配色</text>
    <text x="98" y="17.5" fill="{t['ink_muted']}" font-size="11" class="mono">TOP LANGUAGES</text>
  </g>

  <!-- Rounded Pastel Stacked Bar -->
  <clipPath id="lang-bar-clip">
    <rect x="24" y="76" width="376" height="15" rx="7.5"/>
  </clipPath>
  <rect x="24" y="76" width="376" height="15" rx="7.5" fill="{t['sub_bg']}"/>
  <g clip-path="url(#lang-bar-clip)">
    {''.join(bar_segments)}
  </g>
  <rect x="24" y="76" width="376" height="15" rx="7.5" stroke="{t['stroke']}" stroke-width="1.2" fill="none"/>

  <!-- Two-column Legend -->
  {''.join(legend_svg)}

  <text x="24" y="191" fill="{t['ink_muted']}" font-size="10.5" class="mono">BY PUBLIC REPOSITORY CODE BYTES</text>
</svg>"""


# =============================================================================
# 3. "溪水浮光 · 游鱼贡献图" Pond Contribution Graph (920 x 252)
# =============================================================================

def render_pond_contrib(data: dict, t: dict) -> str:
    weeks = data["weeks"]
    total = data["total_contributions"]

    # Ensure we render up to the latest 53 weeks cleanly
    if len(weeks) > 53:
        weeks = weeks[-53:]

    cell = 11.5
    gap = 3.5
    step = cell + gap  # 15px per column/row
    num_weeks = max(len(weeks), 1)
    grid_w = num_weeks * step - gap
    grid_x = round((920 - grid_w) / 2) + 12  # room on left for weekday labels
    grid_y = 86

    levels = t["levels"]
    cells_svg = []
    month_labels_svg = []
    seen_months: set[tuple[int, int]] = set()
    last_label_x = -999.0
    hot_spots: list[tuple[float, float]] = []

    month_abbr = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    for w_idx, week in enumerate(weeks):
        wx = grid_x + w_idx * step
        # Month label on first week containing a new month
        if week:
            first_d = dt.date.fromisoformat(week[0]["date"])
            key = (first_d.year, first_d.month)
            if key not in seen_months and wx - last_label_x >= 36:
                seen_months.add(key)
                last_label_x = wx
                month_labels_svg.append(
                    f'<text x="{wx:.1f}" y="{grid_y - 10}" fill="{t["ink_muted"]}" font-size="10" class="mono">{month_abbr[first_d.month]}</text>'
                )

        for day in week:
            d_obj = dt.date.fromisoformat(day["date"])
            dow = (d_obj.weekday() + 1) % 7  # Sun=0..Sat=6
            wy = grid_y + dow * step
            lv = max(0, min(4, int(day["level"])))
            fill = levels[lv]
            stroke_attr = f' stroke="{t["orange_deep"]}" stroke-width="0.9"' if lv == 4 else ""
            cells_svg.append(
                f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{cell}" height="{cell}" rx="3.4" fill="{fill}"{stroke_attr}/>'
            )
            if lv >= 3:
                hot_spots.append((wx + cell / 2, wy + cell / 2))

    # Pick up to 4 well-spaced active cells for delicate pulsing pond-ripple rings
    ripples_svg = []
    chosen_ripples: list[tuple[float, float]] = []
    for hx, hy in reversed(hot_spots):
        if all(abs(hx - cx) > 70 for cx, cy in chosen_ripples):
            chosen_ripples.append((hx, hy))
        if len(chosen_ripples) >= 4:
            break

    for idx, (rx, ry) in enumerate(chosen_ripples):
        delay = f"{idx * 1.1:.1f}s"
        ripples_svg.append(f"""
    <circle cx="{rx:.1f}" cy="{ry:.1f}" r="9" stroke="{t['orange']}" stroke-width="1.25" fill="none" class="pond-ripple" style="transform-origin: {rx:.1f}px {ry:.1f}px; animation-delay: {delay};"/>""")

    # Weekday hints on the left
    weekday_svg = []
    for row_idx, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        wy = grid_y + row_idx * step + 9
        weekday_svg.append(
            f'<text x="{grid_x - 10}" y="{wy:.1f}" text-anchor="end" fill="{t["ink_muted"]}" font-size="9.5" class="mono">{label}</text>'
        )

    # Legend swatches along bottom right
    legend_x = 708
    legend_swatches = []
    for i, c in enumerate(levels):
        sx = legend_x + 36 + i * 16
        legend_swatches.append(
            f'<rect x="{sx}" y="212" width="11.5" height="11.5" rx="3.2" fill="{c}" stroke="{t["stroke_soft"]}" stroke-width="0.8"/>'
        )

    return f"""<svg width="920" height="252" viewBox="0 0 920 252" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .heading {{ font-family: {FONT_SANS}; font-weight: 700; }}
    .label {{ font-family: {FONT_SANS}; font-weight: 600; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; letter-spacing: 0.6px; }}
    .pond-ripple {{ animation: pondRipple 4.2s ease-out infinite; }}
    .koi-glide {{ animation: koiSwim 18s ease-in-out infinite; }}
    .bubble-rise {{ animation: bubbleUp 3.6s ease-in-out infinite; }}
    @keyframes pondRipple {{
      0% {{ opacity: 0.85; transform: scale(0.55); }}
      100% {{ opacity: 0; transform: scale(1.85); }}
    }}
    @keyframes koiSwim {{
      0% {{ transform: translate(0px, 0px); opacity: 0.88; }}
      25% {{ transform: translate(240px, -10px); opacity: 0.96; }}
      50% {{ transform: translate(520px, 4px); opacity: 0.9; }}
      75% {{ transform: translate(260px, 12px); opacity: 0.95; }}
      100% {{ transform: translate(0px, 0px); opacity: 0.88; }}
    }}
    @keyframes bubbleUp {{
      0%, 100% {{ transform: translateY(0px); opacity: 0.4; }}
      50% {{ transform: translateY(-4px); opacity: 0.95; }}
    }}
  </style>

  <!-- Flat-cel Outer Card -->
  <rect x="14" y="14" width="896" height="228" rx="22" fill="{t['shadow']}"/>
  <rect x="10" y="10" width="896" height="228" rx="22" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.6"/>

  <!-- Header Bar -->
  <g transform="translate(34, 26)">
    <rect width="10" height="24" rx="5" fill="{t['green']}"/>
    <text x="20" y="17.5" fill="{t['ink']}" font-size="16" class="heading">溪水浮光 · 游鱼贡献图</text>
    <text x="200" y="17" fill="{t['ink_muted']}" font-size="11" class="mono">POND STREAM · 52 WEEKS</text>
  </g>

  <!-- Right Live Contribution Pill -->
  <g transform="translate(694, 26)">
    <rect width="188" height="24" rx="12" fill="{t['orange_soft']}" stroke="{t['orange']}" stroke-width="1.2"/>
    <circle cx="15" cy="12" r="3.8" fill="{t['orange_deep']}"/>
    <text x="100" y="16" text-anchor="middle" fill="{t['ink']}" font-size="11.5" class="mono">{total} contribs / year</text>
  </g>

  <!-- Inner Pond Basin -->
  <rect x="28" y="62" width="860" height="140" rx="16" fill="{t['pond_bg']}" stroke="{t['stroke_soft']}" stroke-width="1.2"/>

  <!-- Subtle corner lily pad & mint grass motif inside pond frame -->
  <ellipse cx="52" cy="186" rx="12" ry="4" fill="{t['green']}" opacity="0.55"/>
  <ellipse cx="862" cy="76" rx="11" ry="3.8" fill="{t['blue']}" opacity="0.45"/>

  <!-- Month & Weekday Labels -->
  {''.join(month_labels_svg)}
  {''.join(weekday_svg)}

  <!-- Contribution Water-Ripple Grid -->
  <g id="pond-cells">
    {''.join(cells_svg)}
  </g>

  <!-- Subtle Pulsing Ripples on Active Cells -->
  <g id="pond-ripples">
    {''.join(ripples_svg)}
  </g>

  <!-- Tiny Animated Pastel-Orange Fish Gliding Gently Across the Pond -->
  <g class="koi-glide">
    <g transform="translate(130, 130)">
      <path d="M12 8 C19 2 28 3 34 8 C28 13 19 14 12 8 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.15" opacity="0.92"/>
      <path d="M12 8 L4 4 L6.5 8 L4 12 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.05" stroke-linejoin="round" opacity="0.92"/>
      <circle cx="27.5" cy="7.2" r="1.2" fill="{t['ink']}"/>
      <circle cx="39" cy="4" r="1.8" fill="{t['blue']}" class="bubble-rise"/>
      <circle cx="44" cy="1" r="1.2" fill="{t['white']}" class="bubble-rise"/>
    </g>
  </g>

  <!-- Footer Legend -->
  <circle cx="40" cy="218" r="3.2" fill="{t['blue']}"/>
  <text x="51" y="222" fill="{t['ink_muted']}" font-size="10.5" class="mono">AUTO-REFRESHED EVERY 6H VIA GITHUB ACTIONS</text>

  <text x="{legend_x + 28}" y="222" text-anchor="end" fill="{t['ink_muted']}" font-size="10.5" class="label">浅水</text>
  {''.join(legend_swatches)}
  <text x="{legend_x + 124}" y="222" fill="{t['ink_muted']}" font-size="10.5" class="label">晨光</text>
</svg>"""


def main() -> None:
    data = fetch_github_data()
    print(
        f"Fetched live GitHub data for @{USERNAME}: "
        f"repos={data['public_repos']}, stars={data['stars']}, "
        f"contribs={data['total_contributions']}, weeks={len(data['weeks'])}"
    )

    for theme_name, tokens in THEMES.items():
        save_svg(f"live-github-stats-{theme_name}.svg", render_stats_card(data, tokens))
        save_svg(f"live-top-languages-{theme_name}.svg", render_languages_card(data, tokens))
        save_svg(f"live-pond-contrib-{theme_name}.svg", render_pond_contrib(data, tokens))

    print("Updated 6 live dual-theme SVGs in assets/")


if __name__ == "__main__":
    main()
