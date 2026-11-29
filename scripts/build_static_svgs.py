#!/usr/bin/env python3
"""Generate all static dual-theme (light/dark) flat-cel anime SVGs for XI AUTOMATION × 温曦.

Run:
    python scripts/build_static_svgs.py

You can customize HAIKU_VERSES, FOCUS_PILLARS, TECH_STACK, or PROJECTS below
and re-run this script to regenerate both light and dark SVGs cleanly.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FONT_SANS = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans CJK SC', 'Segoe UI', system-ui, sans-serif"
FONT_SERIF = "'Songti SC', 'STSong', 'Noto Serif CJK SC', 'Source Han Serif SC', 'Kaiti SC', Georgia, serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'SFMono-Regular', Consolas, monospace"

# =============================================================================
# Editable Content Configuration
# =============================================================================

# Set to True when you want to re-enable the middle Haiku poetry card
INCLUDE_HAIKU = False

HAIKU_VERSES = [
    ("秋风拂白发", "一竿静钓微澜里", "晨光落浅池"),
    ("浮漂轻未动", "繁事皆交风与律", "余暇看水明"),
    ("石清波亦浅", "一点橙红浮碧水", "静待好风来"),
]

FOCUS_PILLARS = [
    {
        "title": "自动化工作流",
        "en": "AUTOMATION",
        "desc1": "把重复繁琐的步骤",
        "desc2": "交给安静可靠的脚本",
        "accent": "orange",
        "icon": "flow",
    },
    {
        "title": "WebUI 交互界面",
        "en": "WEBUI CRAFT",
        "desc1": "为命令行工具赋予",
        "desc2": "清透顺手的交互形态",
        "accent": "blue",
        "icon": "window",
    },
    {
        "title": "图像与动效工具",
        "en": "VISUAL & MOTION",
        "desc1": "专注透明抠图、去溢色",
        "desc2": "与轻盈动态视觉实验",
        "accent": "green",
        "icon": "spark",
    },
    {
        "title": "纯净客户端体验",
        "en": "NATIVE APPS",
        "desc1": "打磨原生、克制而",
        "desc2": "可扩展的日常应用体验",
        "accent": "blue",
        "icon": "app",
    },
]

TECH_STACK = [
    ("Python", "blue"),
    ("TypeScript", "orange"),
    ("Vue", "green"),
    ("Kotlin", "blue"),
    ("Web", "orange"),
    ("Git", "green"),
    ("Linux", "blue"),
]

PROJECTS = [
    {
        "slug": "project-xi-demo",
        "name": "XI-AUTOMATION-demo",
        "badge": "品牌动效",
        "desc1": "XI AUTOMATION 开场视觉实验",
        "desc2": "头像拼装、欢迎页扫亮与扫描环收拢",
        "tags": ["Motion", "Branding"],
        "accent": "orange",
        "motif": "ring",
    },
    {
        "slug": "project-pixel-motion",
        "name": "pixel-motion",
        "badge": "视觉工具",
        "desc1": "面向二次元与素材处理的抠图小工具",
        "desc2": "移除纯青背景并精细清理边缘溢色",
        "tags": ["Python", "Imaging"],
        "accent": "blue",
        "motif": "layers",
    },
    {
        "slug": "project-chaoxing-webui",
        "name": "chaoxing-webui",
        "badge": "自动化 WebUI",
        "desc1": "基于 chaoxing-tui 构建的清爽网页端",
        "desc2": "支持一键启动与服务器多用户部署",
        "tags": ["Python", "WebUI"],
        "accent": "green",
        "motif": "browser",
    },
    {
        "slug": "project-bilipai",
        "name": "BiliPai",
        "badge": "纯净客户端",
        "desc1": "原生、纯净、可扩展的 B 站体验",
        "desc2": "去掉冗余噪音，回归轻快流畅观看",
        "tags": ["Kotlin", "Native"],
        "accent": "orange",
        "motif": "play",
    },
]

# =============================================================================
# Dual-Theme Flat-Cel Pastel Palette (harmonized with V2-C wenxi-fishing-hero)
# =============================================================================

THEMES = {
    "light": {
        "card_bg": "#FFFFFF",
        "card_bg_alt": "#FAFDFE",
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
        "wave1": "#DFF2FC",
        "wave2": "#CBEAFB",
        "wave3": "#B3E1F7",
    },
    "dark": {
        "card_bg": "#141D2B",
        "card_bg_alt": "#182334",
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
        "wave1": "#192B3F",
        "wave2": "#1F3750",
        "wave3": "#274563",
    },
}


def accent_tokens(t: dict, accent: str) -> tuple[str, str, str]:
    """Return (main_fill, deep_text_or_stroke, soft_tint)."""
    if accent == "orange":
        return t["orange"], t["orange_deep"], t["orange_soft"]
    if accent == "green":
        return t["green"], t["green_deep"], t["green_soft"]
    return t["blue"], t["blue_deep"], t["blue_soft"]


def save_svg(filename: str, content: str) -> None:
    path = ASSETS / filename
    path.write_text(content.strip() + "\n", encoding="utf-8")


# =============================================================================
# 1. Hero Title + Descending Fishing-Line Transition (920 x 136)
# =============================================================================

def render_hero_title(theme_name: str, t: dict) -> str:
    return f"""<svg width="920" height="136" viewBox="0 0 920 136" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .title {{ font-family: {FONT_SANS}; font-weight: 700; letter-spacing: 6px; }}
    .sub {{ font-family: {FONT_SANS}; font-weight: 500; letter-spacing: 2px; }}
    .bob-float {{ animation: bobFloat 3.8s ease-in-out infinite; }}
    .ripple-a {{ transform-origin: 460px 116px; animation: ripplePulse 3.8s ease-out infinite; }}
    .ripple-b {{ transform-origin: 460px 116px; animation: ripplePulse 3.8s ease-out 1.4s infinite; }}
    @keyframes bobFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(3px); }}
    }}
    @keyframes ripplePulse {{
      0% {{ opacity: 0.85; transform: scale(0.85); }}
      100% {{ opacity: 0; transform: scale(1.45); }}
    }}
  </style>

  <!-- Subtle pastel horizon accent behind title -->
  <line x1="150" y1="36" x2="296" y2="36" stroke="{t['stroke_soft']}" stroke-width="1.4" stroke-linecap="round"/>
  <line x1="624" y1="36" x2="770" y2="36" stroke="{t['stroke_soft']}" stroke-width="1.4" stroke-linecap="round"/>
  <circle cx="296" cy="36" r="3" fill="{t['orange']}"/>
  <circle cx="624" cy="36" r="3" fill="{t['blue']}"/>
  <circle cx="282" cy="36" r="2" fill="{t['green']}"/>
  <circle cx="638" cy="36" r="2" fill="{t['green']}"/>

  <!-- Brand Wordmark -->
  <text x="460" y="45" text-anchor="middle" fill="{t['ink']}" font-size="27" class="title">XI AUTOMATION</text>

  <!-- Wenxi Pill Subtitle -->
  <g transform="translate(345, 58)">
    <rect x="2" y="3" width="230" height="28" rx="14" fill="{t['shadow']}"/>
    <rect width="230" height="28" rx="14" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.35"/>
    <circle cx="20" cy="14" r="4" fill="{t['orange']}"/>
    <circle cx="31" cy="14" r="2.6" fill="{t['ruby']}"/>
    <text x="122" y="19" text-anchor="middle" fill="{t['ink_mid']}" font-size="12.5" class="sub">温曦 · WENXI</text>
    <circle cx="210" cy="14" r="4" fill="{t['blue']}"/>
  </g>

  <!-- Delicate vertical fishing line dipping into water ripple -->
  <line x1="460" y1="89" x2="460" y2="112" stroke="{t['stroke_soft']}" stroke-width="1.3" stroke-dasharray="2.5 2.5"/>
  <ellipse cx="460" cy="116" rx="28" ry="6.5" stroke="{t['blue']}" stroke-width="1.4" fill="none" class="ripple-a"/>
  <ellipse cx="460" cy="116" rx="44" ry="9.5" stroke="{t['green']}" stroke-width="1.1" fill="none" class="ripple-b"/>
  <ellipse cx="460" cy="116" rx="15" ry="4" stroke="{t['blue_deep']}" stroke-width="1.2" opacity="0.6" fill="none"/>

  <!-- Cute flat-cel bobber -->
  <g class="bob-float">
    <line x1="460" y1="103" x2="460" y2="109" stroke="{t['stroke']}" stroke-width="1.4" stroke-linecap="round"/>
    <path d="M454.5 114.5 A5.5 5.5 0 0 1 465.5 114.5 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.2"/>
    <path d="M454.5 114.5 A5.5 5.5 0 0 0 465.5 114.5 Z" fill="{t['white']}" stroke="{t['stroke']}" stroke-width="1.2"/>
  </g>
</svg>"""


# =============================================================================
# 2. Middle Haiku Flat-Cel Poetry Card (920 x 238)
# =============================================================================

def render_haiku_card(theme_name: str, t: dict) -> str:
    cols_x = [174, 460, 746]
    stanza_bg_accents = ["blue", "orange", "green"]

    stanzas_svg = []
    for idx, (verse, cx, acc) in enumerate(zip(HAIKU_VERSES, cols_x, stanza_bg_accents), start=1):
        fill_c, deep_c, soft_c = accent_tokens(t, acc)
        l1, l2, l3 = (escape(line) for line in verse)
        box_x = cx - 122
        stanzas_svg.append(f"""
  <!-- Haiku Stanza {idx} -->
  <g id="haiku-stanza-{idx}">
    <rect x="{box_x}" y="66" width="244" height="132" rx="16" fill="{soft_c}" stroke="{t['stroke_soft']}" stroke-width="1.2"/>
    <circle cx="{cx}" cy="82" r="3" fill="{fill_c}"/>
    <text id="haiku-{idx}-line-1" x="{cx}" y="112" text-anchor="middle" fill="{t['ink']}" font-size="15.5" class="poem">{l1}</text>
    <text id="haiku-{idx}-line-2" x="{cx}" y="142" text-anchor="middle" fill="{t['ink']}" font-size="15.5" class="poem">{l2}</text>
    <text id="haiku-{idx}-line-3" x="{cx}" y="172" text-anchor="middle" fill="{t['ink_mid']}" font-size="15.5" class="poem">{l3}</text>
  </g>""")

    stanzas_block = "\n".join(stanzas_svg)

    return f"""<svg width="920" height="238" viewBox="0 0 920 238" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .poem {{ font-family: {FONT_SERIF}; letter-spacing: 2.2px; }}
    .label {{ font-family: {FONT_SANS}; font-weight: 600; letter-spacing: 2px; }}
    .micro {{ font-family: {FONT_MONO}; letter-spacing: 1.4px; }}
    .petal-drift {{ animation: drift 6.5s ease-in-out infinite; }}
    .sparkle-glow {{ animation: twinkle 3.6s ease-in-out infinite; }}
    @keyframes drift {{
      0%, 100% {{ transform: translate(0px, 0px) rotate(0deg); }}
      50% {{ transform: translate(6px, -4px) rotate(8deg); }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <!-- Flat-cel offset shadow & main poetry card -->
  <rect x="14" y="14" width="896" height="214" rx="22" fill="{t['shadow']}"/>
  <rect x="10" y="10" width="896" height="214" rx="22" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.6"/>

  <!-- Soft watercolor-flat pond wave strip along card bottom -->
  <clipPath id="haiku-clip">
    <rect x="10.8" y="10.8" width="894.4" height="212.4" rx="21.2"/>
  </clipPath>
  <g clip-path="url(#haiku-clip)">
    <path d="M10 198 Q180 180 350 196 T700 192 T910 198 L910 226 L10 226 Z" fill="{t['wave1']}" opacity="0.72"/>
    <path d="M10 208 Q220 194 460 208 T910 204 L910 226 L10 226 Z" fill="{t['wave2']}" opacity="0.58"/>
  </g>

  <!-- Corner reed & leaf flat-cel ornaments -->
  <g stroke="{t['stroke']}" stroke-width="1.15" stroke-linecap="round">
    <path d="M36 218 Q30 192 22 174" stroke="{t['green_deep']}" fill="none"/>
    <path d="M44 218 Q44 196 52 180" stroke="{t['green_deep']}" fill="none"/>
    <path d="M884 218 Q890 196 898 178" stroke="{t['green_deep']}" fill="none"/>
  </g>
  <g transform="translate(838, 202)">
    <g class="petal-drift">
      <path d="M0 4 C8 -2 16 2 12 10 C7 14 -1 10 0 4 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.1"/>
    </g>
  </g>
  <path d="M174 37 L176.5 32 L179 37 L184 39.5 L179 42 L176.5 47 L174 42 L169 39.5 Z" fill="{t['blue']}" class="sparkle-glow"/>

  <!-- Top header inside poetry card -->
  <g transform="translate(34, 28)">
    <rect width="124" height="24" rx="12" fill="{t['orange_soft']}" stroke="{t['orange']}" stroke-width="1.2"/>
    <circle cx="15" cy="12" r="3.5" fill="{t['ruby']}"/>
    <text x="70" y="16.2" text-anchor="middle" fill="{t['ink']}" font-size="11.5" class="label">池畔 · 俳句</text>
  </g>
  <text x="878" y="44" text-anchor="end" fill="{t['ink_muted']}" font-size="11" class="micro">AUTUMN POND HAIKU</text>
  <line x1="194" y1="40" x2="718" y2="40" stroke="{t['stroke_soft']}" stroke-width="1" stroke-dasharray="4 4"/>
  {stanzas_block}
</svg>"""


# =============================================================================
# 3. Focus Pillars & Tech Stack Flat-Cel Card (920 x 296)
# =============================================================================

def _focus_icon(icon_type: str, fill_c: str, deep_c: str, stroke: str, white: str) -> str:
    if icon_type == "flow":
        return f"""
      <circle cx="12" cy="14" r="4.5" fill="{fill_c}" stroke="{stroke}" stroke-width="1.3"/>
      <circle cx="28" cy="14" r="4.5" fill="{white}" stroke="{stroke}" stroke-width="1.3"/>
      <path d="M16.5 14 H23.5" stroke="{stroke}" stroke-width="1.4" stroke-linecap="round"/>
      <path d="M12 24 C17 20 23 28 28 24" stroke="{deep_c}" stroke-width="1.8" stroke-linecap="round" fill="none"/>"""
    if icon_type == "window":
        return f"""
      <rect x="7" y="8" width="26" height="20" rx="5" fill="{white}" stroke="{stroke}" stroke-width="1.3"/>
      <line x1="7" y1="14.5" x2="33" y2="14.5" stroke="{stroke}" stroke-width="1.15"/>
      <circle cx="12" cy="11.3" r="1.4" fill="{fill_c}"/>
      <circle cx="16.5" cy="11.3" r="1.4" fill="{deep_c}"/>
      <rect x="12" y="18.5" width="16" height="5" rx="2.5" fill="{fill_c}"/>"""
    if icon_type == "spark":
        return f"""
      <path d="M20 6 L23 15 L32 18 L23 21 L20 30 L17 21 L8 18 L17 15 Z" fill="{fill_c}" stroke="{stroke}" stroke-width="1.3" stroke-linejoin="round"/>
      <circle cx="30" cy="9" r="2.2" fill="{deep_c}"/>"""
    return f"""
      <rect x="10" y="6" width="20" height="24" rx="5" fill="{white}" stroke="{stroke}" stroke-width="1.3"/>
      <rect x="14" y="11" width="12" height="9" rx="2.5" fill="{fill_c}"/>
      <line x1="16" y1="25" x2="24" y2="25" stroke="{deep_c}" stroke-width="1.8" stroke-linecap="round"/>"""


def render_focus_stack(theme_name: str, t: dict) -> str:
    tiles = []
    tile_w = 198
    gap = 16
    start_x = 34
    for idx, p in enumerate(FOCUS_PILLARS):
        x = start_x + idx * (tile_w + gap)
        fill_c, deep_c, soft_c = accent_tokens(t, p["accent"])
        icon_svg = _focus_icon(p["icon"], fill_c, deep_c, t["stroke"], t["white"])
        tiles.append(f"""
  <g transform="translate({x}, 72)">
    <rect x="2" y="3" width="{tile_w}" height="142" rx="16" fill="{t['shadow']}" opacity="0.65"/>
    <rect width="{tile_w}" height="142" rx="16" fill="{soft_c}" stroke="{t['stroke']}" stroke-width="1.35"/>
    <!-- Icon badge -->
    <g transform="translate(14, 12)">
      <rect width="40" height="36" rx="10" fill="{t['card_bg']}" stroke="{t['stroke_soft']}" stroke-width="1.2"/>
      {icon_svg}
    </g>
    <text x="64" y="29" fill="{deep_c}" font-size="9.5" class="mono">{escape(p['en'])}</text>
    <text x="64" y="45" fill="{t['ink']}" font-size="14" class="title">{escape(p['title'])}</text>
    <line x1="16" y1="62" x2="{tile_w - 16}" y2="62" stroke="{t['stroke_soft']}" stroke-width="1"/>
    <text x="16" y="88" fill="{t['ink_mid']}" font-size="12.5" class="body">{escape(p['desc1'])}</text>
    <text x="16" y="110" fill="{t['ink_mid']}" font-size="12.5" class="body">{escape(p['desc2'])}</text>
    <circle cx="{tile_w - 18}" cy="126" r="3" fill="{fill_c}"/>
  </g>""")

    # Tech stack pills row centered along bottom bar
    pill_widths = [92, 114, 76, 88, 76, 72, 84]
    pill_gap = 14
    total_pills_w = sum(pill_widths) + pill_gap * (len(TECH_STACK) - 1)
    px = (920 - total_pills_w) // 2 + 44  # slight shift right of "STACK" label
    pills_svg = []
    for (tech, acc), pw in zip(TECH_STACK, pill_widths):
        fill_c, deep_c, soft_c = accent_tokens(t, acc)
        pills_svg.append(f"""
    <g transform="translate({px}, 238)">
      <rect width="{pw}" height="28" rx="14" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.25"/>
      <circle cx="15" cy="14" r="4.2" fill="{fill_c}"/>
      <text x="{pw // 2 + 7}" y="18.5" text-anchor="middle" fill="{t['ink']}" font-size="12.5" class="pill">{escape(tech)}</text>
    </g>""")
        px += pw + pill_gap

    return f"""<svg width="920" height="292" viewBox="0 0 920 292" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .heading {{ font-family: {FONT_SANS}; font-weight: 700; letter-spacing: 1px; }}
    .title {{ font-family: {FONT_SANS}; font-weight: 700; }}
    .body {{ font-family: {FONT_SANS}; font-weight: 400; }}
    .pill {{ font-family: {FONT_SANS}; font-weight: 600; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; letter-spacing: 0.9px; }}
  </style>

  <!-- Main Card with Flat-Cel Offset Shadow -->
  <rect x="14" y="14" width="896" height="268" rx="22" fill="{t['shadow']}"/>
  <rect x="10" y="10" width="896" height="268" rx="22" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.6"/>

  <!-- Section Header -->
  <g transform="translate(34, 28)">
    <rect width="34" height="24" rx="12" fill="{t['blue_soft']}" stroke="{t['blue']}" stroke-width="1.2"/>
    <text x="17" y="16" text-anchor="middle" fill="{t['blue_deep']}" font-size="11" class="mono">01</text>
    <text x="46" y="17.5" fill="{t['ink']}" font-size="16" class="heading">擅长方向与技术栈</text>
    <text x="192" y="16.5" fill="{t['ink_muted']}" font-size="11.5" class="mono">CRAFT &amp; STACK</text>
  </g>
  <!-- Decorative trio dots -->
  <circle cx="852" cy="40" r="4.5" fill="{t['orange']}"/>
  <circle cx="867" cy="40" r="4.5" fill="{t['blue']}"/>
  <circle cx="882" cy="40" r="4.5" fill="{t['green']}"/>

  {''.join(tiles)}

  <!-- Bottom Tech Stack Strip -->
  <rect x="34" y="230" width="848" height="44" rx="14" fill="{t['sub_bg']}" stroke="{t['stroke_soft']}" stroke-width="1.1"/>
  <text x="54" y="256.5" fill="{t['ink_muted']}" font-size="11" class="mono">STACK</text>
  <line x1="106" y1="241" x2="106" y2="263" stroke="{t['stroke_soft']}" stroke-width="1.2"/>
  {''.join(pills_svg)}
</svg>"""


# =============================================================================
# 4. Section Header Banners (920 x 58)
# =============================================================================

def render_section_header(num: str, zh: str, en: str, accent: str, t: dict) -> str:
    fill_c, deep_c, soft_c = accent_tokens(t, accent)
    en_x = 52 + len(zh) * 19 + 14
    line_start = 14 + en_x + len(en) * 8 + 18
    return f"""<svg width="920" height="58" viewBox="0 0 920 58" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .heading {{ font-family: {FONT_SANS}; font-weight: 700; letter-spacing: 1px; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; letter-spacing: 1.2px; }}
  </style>
  <g transform="translate(14, 14)">
    <rect x="2" y="3" width="38" height="28" rx="14" fill="{t['shadow']}"/>
    <rect width="38" height="28" rx="14" fill="{soft_c}" stroke="{t['stroke']}" stroke-width="1.35"/>
    <text x="19" y="18.5" text-anchor="middle" fill="{deep_c}" font-size="11.5" class="mono">{escape(num)}</text>
    <text x="52" y="20" fill="{t['ink']}" font-size="17.5" class="heading">{escape(zh)}</text>
    <text x="{en_x}" y="19" fill="{t['ink_muted']}" font-size="11.5" class="mono">{escape(en)}</text>
  </g>
  <!-- Airy pastel horizon line with tiny wave & bobber dot -->
  <line x1="{line_start}" y1="29" x2="846" y2="29" stroke="{t['stroke_soft']}" stroke-width="1.4" stroke-linecap="round"/>
  <path d="M852 29 Q862 23 872 29 T892 29" stroke="{fill_c}" stroke-width="2" stroke-linecap="round" fill="none"/>
  <circle cx="902" cy="29" r="4" fill="{fill_c}" stroke="{t['stroke']}" stroke-width="1.15"/>
</svg>"""


# =============================================================================
# 5. Individual Clickable Project Cards (448 x 176)
# =============================================================================

def _project_motif(motif: str, fill_c: str, deep_c: str, soft_c: str, t: dict) -> str:
    if motif == "ring":
        return f"""
    <g transform="translate(364, 18)" opacity="0.92">
      <circle cx="32" cy="32" r="24" fill="{soft_c}" stroke="{fill_c}" stroke-width="2" stroke-dasharray="6 4"/>
      <circle cx="32" cy="32" r="14" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.4"/>
      <path d="M27 26 L37 32 L27 38" stroke="{deep_c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
      <circle cx="52" cy="14" r="3.5" fill="{t['ruby']}"/>
    </g>"""
    if motif == "layers":
        return f"""
    <g transform="translate(364, 18)" opacity="0.92">
      <rect x="14" y="10" width="34" height="28" rx="7" fill="{soft_c}" stroke="{fill_c}" stroke-width="1.6"/>
      <rect x="6" y="20" width="34" height="28" rx="7" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.4"/>
      <path d="M14 38 L21 30 L27 36 L31 32 L36 38" stroke="{deep_c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
      <circle cx="16" cy="27" r="2.6" fill="{t['orange']}"/>
    </g>"""
    if motif == "browser":
        return f"""
    <g transform="translate(362, 20)" opacity="0.92">
      <rect x="4" y="8" width="48" height="36" rx="8" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.4"/>
      <rect x="4" y="8" width="48" height="11" rx="8" fill="{soft_c}"/>
      <line x1="4" y1="19" x2="52" y2="19" stroke="{t['stroke']}" stroke-width="1.2"/>
      <circle cx="12" cy="13.5" r="2" fill="{t['orange']}"/>
      <circle cx="19" cy="13.5" r="2" fill="{fill_c}"/>
      <rect x="11" y="25" width="16" height="12" rx="3" fill="{soft_c}" stroke="{fill_c}" stroke-width="1.2"/>
      <line x1="32" y1="28" x2="45" y2="28" stroke="{deep_c}" stroke-width="2" stroke-linecap="round"/>
      <line x1="32" y1="34" x2="42" y2="34" stroke="{t['stroke_soft']}" stroke-width="2" stroke-linecap="round"/>
    </g>"""
    return f"""
    <g transform="translate(364, 18)" opacity="0.92">
      <rect x="6" y="12" width="46" height="34" rx="10" fill="{soft_c}" stroke="{t['stroke']}" stroke-width="1.4"/>
      <path d="M24 22 L38 29 L24 36 Z" fill="{fill_c}" stroke="{t['stroke']}" stroke-width="1.3" stroke-linejoin="round"/>
      <line x1="18" y1="6" x2="24" y2="12" stroke="{t['stroke']}" stroke-width="1.5" stroke-linecap="round"/>
      <line x1="40" y1="6" x2="34" y2="12" stroke="{t['stroke']}" stroke-width="1.5" stroke-linecap="round"/>
    </g>"""


def render_project_card(proj: dict, t: dict) -> str:
    fill_c, deep_c, soft_c = accent_tokens(t, proj["accent"])
    motif_svg = _project_motif(proj["motif"], fill_c, deep_c, soft_c, t)

    tags_svg = []
    tx = 26
    for tag in proj["tags"]:
        tw = max(62, len(tag) * 9 + 24)
        tags_svg.append(f"""
    <g transform="translate({tx}, 128)">
      <rect width="{tw}" height="24" rx="12" fill="{soft_c}" stroke="{fill_c}" stroke-width="1.15"/>
      <text x="{tw // 2}" y="15.8" text-anchor="middle" fill="{t['ink']}" font-size="11" class="mono">{escape(tag)}</text>
    </g>""")
        tx += tw + 10

    badge_w = len(proj["badge"]) * 13 + 22
    if proj["badge"] == "自动化 WebUI":
        badge_w = 104

    return f"""<svg width="448" height="176" viewBox="0 0 448 176" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .title {{ font-family: {FONT_SANS}; font-weight: 700; }}
    .body {{ font-family: {FONT_SANS}; font-weight: 400; }}
    .badge {{ font-family: {FONT_SANS}; font-weight: 600; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; }}
  </style>

  <!-- Flat-cel Offset Shadow & Card -->
  <rect x="10" y="10" width="430" height="158" rx="20" fill="{t['shadow']}"/>
  <rect x="6" y="6" width="430" height="158" rx="20" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.55"/>

  <!-- Top pastel ribbon accent -->
  <rect x="26" y="6" width="76" height="5" rx="2.5" fill="{fill_c}"/>

  <!-- Category Pill -->
  <g transform="translate(26, 22)">
    <rect width="{badge_w}" height="22" rx="11" fill="{soft_c}" stroke="{t['stroke_soft']}" stroke-width="1"/>
    <circle cx="12" cy="11" r="3.2" fill="{fill_c}"/>
    <text x="{badge_w // 2 + 6}" y="15" text-anchor="middle" fill="{deep_c}" font-size="11" class="badge">{escape(proj['badge'])}</text>
  </g>

  <!-- Corner flat-cel vector motif -->
  {motif_svg}

  <!-- Project Title & Description -->
  <text x="26" y="72" fill="{t['ink']}" font-size="18.5" class="title">{escape(proj['name'])}</text>
  <text x="26" y="96" fill="{t['ink_mid']}" font-size="13" class="body">{escape(proj['desc1'])}</text>
  <text x="26" y="115" fill="{t['ink_mid']}" font-size="13" class="body">{escape(proj['desc2'])}</text>

  <!-- Tags + View Link Cue -->
  {''.join(tags_svg)}
  <g transform="translate(334, 128)">
    <rect width="84" height="24" rx="12" fill="{t['sub_bg']}" stroke="{t['stroke_soft']}" stroke-width="1.1"/>
    <text x="42" y="15.8" text-anchor="middle" fill="{t['ink_mid']}" font-size="11" class="mono">OPEN ↗</text>
  </g>
</svg>"""


# =============================================================================
# 6. Full-Width "Next Catch · 正在垂钓中…" Banner Card (920 x 92)
# =============================================================================

def render_next_catch(theme_name: str, t: dict) -> str:
    return f"""<svg width="920" height="92" viewBox="0 0 920 92" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .title {{ font-family: {FONT_SANS}; font-weight: 700; }}
    .body {{ font-family: {FONT_SANS}; font-weight: 400; }}
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; letter-spacing: 1px; }}
    .fish-swim {{ animation: fishGlide 7s ease-in-out infinite; }}
    .bob-gentle {{ animation: bobGentle 3.4s ease-in-out infinite; }}
    @keyframes fishGlide {{
      0%, 100% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(26px); }}
    }}
    @keyframes bobGentle {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(2.5px); }}
    }}
  </style>

  <rect x="14" y="12" width="896" height="72" rx="18" fill="{t['shadow']}"/>
  <rect x="10" y="8" width="896" height="72" rx="18" fill="{t['card_bg_alt']}" stroke="{t['stroke']}" stroke-width="1.45" stroke-dasharray="7 5"/>

  <!-- Left bobber badge (outer static translate, inner CSS animation) -->
  <g transform="translate(30, 22)">
    <circle cx="22" cy="22" r="20" fill="{t['blue_soft']}" stroke="{t['blue']}" stroke-width="1.3"/>
    <ellipse cx="22" cy="29" rx="13" ry="3.5" stroke="{t['blue_deep']}" stroke-width="1.1" fill="none" opacity="0.65"/>
    <g class="bob-gentle">
      <path d="M16 24 A6 6 0 0 1 28 24 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.2"/>
      <path d="M16 24 A6 6 0 0 0 28 24 Z" fill="{t['white']}" stroke="{t['stroke']}" stroke-width="1.2"/>
      <line x1="22" y1="12" x2="22" y2="18" stroke="{t['stroke']}" stroke-width="1.3" stroke-linecap="round"/>
    </g>
  </g>

  <!-- Text -->
  <text x="88" y="38" fill="{t['ink']}" font-size="15.5" class="title">正在垂钓中 · Next Catch</text>
  <rect x="286" y="23" width="96" height="20" rx="10" fill="{t['orange_soft']}" stroke="{t['orange']}" stroke-width="1"/>
  <text x="334" y="36.5" text-anchor="middle" fill="{t['orange_deep']}" font-size="10.2" class="mono">COMING SOON</text>
  <text x="88" y="61" fill="{t['ink_mid']}" font-size="13" class="body">新的 XI AUTOMATION 自动化工具与视觉实验正在水面下酝酿，静待浮漂轻点。</text>

  <!-- Right subtle animated koi/fish over pastel wave -->
  <path d="M684 56 Q720 46 756 56 T828 56 T876 54" stroke="{t['blue']}" stroke-width="1.6" stroke-linecap="round" fill="none" opacity="0.7"/>
  <g transform="translate(744, 24)">
    <g class="fish-swim">
      <path d="M16 12 C24 5 34 6 40 12 C34 18 24 19 16 12 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.2"/>
      <path d="M16 12 L8 7 L10 12 L8 17 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.1" stroke-linejoin="round"/>
      <circle cx="33" cy="11" r="1.4" fill="{t['ink']}"/>
      <circle cx="46" cy="8" r="2" fill="{t['blue']}" opacity="0.8"/>
      <circle cx="52" cy="4" r="1.3" fill="{t['green']}" opacity="0.8"/>
    </g>
  </g>
</svg>"""


# =============================================================================
# 7. Footer Mini Flat-Cel Email Pill (310 x 44)
# =============================================================================

def render_footer_email(theme_name: str, t: dict) -> str:
    return f"""<svg width="310" height="44" viewBox="0 0 310 44" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .mono {{ font-family: {FONT_MONO}; font-weight: 600; }}
  </style>
  <rect x="6" y="7" width="300" height="32" rx="16" fill="{t['shadow']}"/>
  <rect x="3" y="4" width="300" height="32" rx="16" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.4"/>
  <!-- Cute flat-cel envelope badge -->
  <rect x="13" y="10" width="28" height="20" rx="6" fill="{t['orange_soft']}" stroke="{t['orange']}" stroke-width="1.2"/>
  <path d="M17 15 L27 22 L37 15" stroke="{t['orange_deep']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <text x="166" y="24.5" text-anchor="middle" fill="{t['ink']}" font-size="13" class="mono">longdaydream40@gmail.com</text>
  <circle cx="287" cy="20" r="3.2" fill="{t['green']}"/>
</svg>"""


# =============================================================================
# 8. Footer Closing Pond Wave Banner (920 x 114)
# =============================================================================

def render_footer_wave(theme_name: str, t: dict) -> str:
    return f"""<svg width="920" height="114" viewBox="0 0 920 114" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .sign {{ font-family: {FONT_SERIF}; letter-spacing: 3px; }}
    .mono {{ font-family: {FONT_MONO}; letter-spacing: 2px; }}
    .leaf-bob {{ animation: leafBob 5.2s ease-in-out infinite; }}
    @keyframes leafBob {{
      0%, 100% {{ transform: translate(0px, 0px) rotate(0deg); }}
      50% {{ transform: translate(5px, -2px) rotate(4deg); }}
    }}
  </style>

  <clipPath id="footer-clip">
    <rect x="10" y="8" width="900" height="96" rx="22"/>
  </clipPath>

  <!-- Flat-cel container -->
  <rect x="14" y="12" width="900" height="96" rx="22" fill="{t['shadow']}"/>
  <rect x="10" y="8" width="900" height="96" rx="22" fill="{t['card_bg']}" stroke="{t['stroke']}" stroke-width="1.5"/>

  <g clip-path="url(#footer-clip)">
    <!-- Soft layered pond waves echoing V2-C hero -->
    <path d="M10 64 Q140 44 270 62 T530 60 T790 58 T910 64 L910 106 L10 106 Z" fill="{t['wave1']}" opacity="0.88"/>
    <path d="M10 76 Q170 60 340 76 T680 74 T910 78 L910 106 L10 106 Z" fill="{t['wave2']}" opacity="0.78"/>
    <path d="M10 88 Q230 78 460 88 T910 86 L910 106 L10 106 Z" fill="{t['wave3']}" opacity="0.65"/>

    <!-- Subtle pebbles along bottom right -->
    <ellipse cx="786" cy="94" rx="18" ry="6" fill="{t['card_bg']}" opacity="0.45"/>
    <ellipse cx="826" cy="96" rx="12" ry="4.5" fill="{t['card_bg']}" opacity="0.38"/>
    <ellipse cx="118" cy="95" rx="16" ry="5" fill="{t['card_bg']}" opacity="0.4"/>

    <!-- Tiny floating mint lily pads & orange autumn leaf -->
    <ellipse cx="146" cy="72" rx="15" ry="4.8" fill="{t['green']}" stroke="{t['stroke']}" stroke-width="1.1" opacity="0.9"/>
    <ellipse cx="172" cy="77" rx="9" ry="3.2" fill="{t['green']}" stroke="{t['stroke']}" stroke-width="1" opacity="0.85"/>
    <g class="leaf-bob">
      <path d="M746 66 C756 58 768 62 762 71 C756 76 746 72 746 66 Z" fill="{t['orange']}" stroke="{t['stroke']}" stroke-width="1.15"/>
      <line x1="749" y1="68" x2="760" y2="66" stroke="{t['orange_deep']}" stroke-width="1"/>
    </g>

    <!-- Corner mint reeds -->
    <path d="M36 106 Q30 78 22 56" stroke="{t['green_deep']}" stroke-width="1.8" stroke-linecap="round" fill="none"/>
    <path d="M46 106 Q46 82 54 62" stroke="{t['green_deep']}" stroke-width="1.6" stroke-linecap="round" fill="none"/>
    <path d="M876 106 Q882 80 890 58" stroke="{t['green_deep']}" stroke-width="1.8" stroke-linecap="round" fill="none"/>
    <path d="M866 106 Q864 84 856 68" stroke="{t['green_deep']}" stroke-width="1.5" stroke-linecap="round" fill="none"/>
  </g>

  <!-- Centered Closing Sign-off -->
  <text x="460" y="45" text-anchor="middle" fill="{t['ink']}" font-size="14.5" class="sign">静水微澜 · 长日安澜</text>
  <text x="460" y="70" text-anchor="middle" fill="{t['ink_mid']}" font-size="11" class="mono">XI AUTOMATION  ×  WENXI</text>
  <circle cx="348" cy="40" r="2.6" fill="{t['orange']}"/>
  <circle cx="572" cy="40" r="2.6" fill="{t['blue']}"/>
</svg>"""


def main() -> None:
    for theme_name, tokens in THEMES.items():
        save_svg(f"hero-title-{theme_name}.svg", render_hero_title(theme_name, tokens))
        if INCLUDE_HAIKU:
            save_svg(f"haiku-card-{theme_name}.svg", render_haiku_card(theme_name, tokens))
        else:
            old_haiku = ASSETS / f"haiku-card-{theme_name}.svg"
            if old_haiku.exists():
                old_haiku.unlink()
        save_svg(f"section-focus-stack-{theme_name}.svg", render_focus_stack(theme_name, tokens))
        save_svg(
            f"section-projects-header-{theme_name}.svg",
            render_section_header("02", "精选作品展柜", "SELECTED WORKS", "orange", tokens),
        )
        for proj in PROJECTS:
            save_svg(f"{proj['slug']}-{theme_name}.svg", render_project_card(proj, tokens))
        save_svg(f"project-next-catch-{theme_name}.svg", render_next_catch(theme_name, tokens))
        save_svg(
            f"section-snapshot-header-{theme_name}.svg",
            render_section_header("03", "溪畔足迹", "POND LOG & ACTIVITY", "green", tokens),
        )
        save_svg(f"footer-email-{theme_name}.svg", render_footer_email(theme_name, tokens))

    print(f"Generated {len(list(ASSETS.glob('*.svg')))} static SVG files in {ASSETS}")


if __name__ == "__main__":
    main()
