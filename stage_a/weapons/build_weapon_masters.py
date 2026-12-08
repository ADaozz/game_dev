import subprocess
from pathlib import Path

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUT = Path(r"D:\combat_art_benchmark_01\stage_a\weapons")
OUT.mkdir(parents=True, exist_ok=True)

COMMON_DEFS = """
  <defs>
    <!-- Background gradient -->
    <radialGradient id="bgGrad" cx="48%" cy="45%" r="72%">
      <stop offset="0%" stop-color="#1b2029"/>
      <stop offset="60%" stop-color="#12161d"/>
      <stop offset="100%" stop-color="#0b0d12"/>
    </radialGradient>

    <!-- Subtle forged iron grain filter (balanced midtones, not over-darkened) -->
    <filter id="ironGrain" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" seed="7" result="noise"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.72  0 0 0 0 0.76  0 0 0 0 0.82  0 0 0 0.16 0" in="noise" result="tint"/>
      <feComposite in="tint" in2="SourceGraphic" operator="atop" result="comp"/>
      <feBlend in="SourceGraphic" in2="comp" mode="soft-light"/>
    </filter>

    <filter id="softShadow" x="-15%" y="-15%" width="140%" height="140%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000000" flood-opacity="0.62"/>
    </filter>

    <filter id="glowForge" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>

    <!-- Weathered gunmetal steel bevel gradients -->
    <linearGradient id="bladeLeft" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#d5dfed"/>
      <stop offset="14%" stop-color="#8b98ac"/>
      <stop offset="55%" stop-color="#454f60"/>
      <stop offset="100%" stop-color="#222833"/>
    </linearGradient>
    <linearGradient id="bladeRight" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1b2029"/>
      <stop offset="40%" stop-color="#353d4b"/>
      <stop offset="86%" stop-color="#7c899e"/>
      <stop offset="100%" stop-color="#cfd9e8"/>
    </linearGradient>
    <linearGradient id="fullerGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#12161d"/>
      <stop offset="45%" stop-color="#262d38"/>
      <stop offset="80%" stop-color="#3b4454"/>
      <stop offset="100%" stop-color="#151921"/>
    </linearGradient>
    <linearGradient id="bladeHorizTop" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#d8e2f0"/>
      <stop offset="18%" stop-color="#8e9bb0"/>
      <stop offset="55%" stop-color="#485263"/>
      <stop offset="100%" stop-color="#202530"/>
    </linearGradient>
    <linearGradient id="bladeHorizBot" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1a1f28"/>
      <stop offset="42%" stop-color="#363e4d"/>
      <stop offset="84%" stop-color="#8390a5"/>
      <stop offset="100%" stop-color="#d3ddeb"/>
    </linearGradient>
    <linearGradient id="bladeCurvedFace" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1c212b"/>
      <stop offset="22%" stop-color="#394252"/>
      <stop offset="55%" stop-color="#525d70"/>
      <stop offset="84%" stop-color="#9aa7bc"/>
      <stop offset="100%" stop-color="#dde6f2"/>
    </linearGradient>
    <linearGradient id="spineDark" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#5e697b"/>
      <stop offset="40%" stop-color="#29303c"/>
      <stop offset="100%" stop-color="#14181f"/>
    </linearGradient>
    <linearGradient id="gunmetalVert" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#6e7a8e"/>
      <stop offset="28%" stop-color="#3e4655"/>
      <stop offset="70%" stop-color="#252b36"/>
      <stop offset="100%" stop-color="#141820"/>
    </linearGradient>
    <linearGradient id="gunmetalHoriz" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#191e27"/>
      <stop offset="25%" stop-color="#485264"/>
      <stop offset="52%" stop-color="#687488"/>
      <stop offset="78%" stop-color="#303846"/>
      <stop offset="100%" stop-color="#161a22"/>
    </linearGradient>
    <linearGradient id="burgGrip" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#692a38"/>
      <stop offset="35%" stop-color="#471c26"/>
      <stop offset="78%" stop-color="#2a1017"/>
      <stop offset="100%" stop-color="#1a090e"/>
    </linearGradient>
    <linearGradient id="tarnishBronze" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8b7f70"/>
      <stop offset="50%" stop-color="#564e45"/>
      <stop offset="100%" stop-color="#2e2924"/>
    </linearGradient>
    <linearGradient id="bloodGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#5c0d16" stop-opacity="0.72"/>
      <stop offset="60%" stop-color="#8f1724" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#470810" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="forgeGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ff8c3a" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="#ff5a22" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#ff8c3a" stop-opacity="0.1"/>
    </linearGradient>

    <!-- Subtle background studio grid -->
    <pattern id="gridPat" width="48" height="48" patternUnits="userSpaceOnUse">
      <path d="M 48 0 L 0 0 0 48" fill="none" stroke="#232a36" stroke-width="0.7" opacity="0.55"/>
    </pattern>
  </defs>
"""

def render_svg(svg_path: Path, png_path: Path, width=1920, height=1080):
    url = svg_path.as_uri()
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        f"--screenshot={str(png_path)}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"Chrome render failed for {svg_path}: {res.stderr}")
    print(f"RENDERED {png_path.name} ({png_path.stat().st_size // 1024} KB)")


def draw_sword_a_horizontal(tx, ty, scale=1.0, show_etch=True):
    """Draw Sword A (Ecclesiastical Cruciform Arming Sword) horizontally, grip on left, tip on right.
    Total visual span in local units: x=0 (pommel end) to x=1160 (tip).
    Grip usable span: x=70..220 (150u, strict 1H ~13% of total length).
    Guard: x=220..255. Blade: x=255..1160 (905u).
    """
    cord_ribs = []
    for i in range(10):
        rx = 78 + i * 14
        cord_ribs.append(
            f'<path d="M {rx},-13 C {rx+5},-5 {rx+5},5 {rx},13 L {rx+7},13 C {rx+12},5 {rx+12},-5 {rx+7},-13 Z" '
            f'fill="#210c12" opacity="0.7"/>'
            f'<path d="M {rx+1},-11 C {rx+5},-4 {rx+5},4 {rx+1},11" fill="none" stroke="#7d3647" stroke-width="1.3" opacity="0.55"/>'
        )
    # Iron binding rings on grip
    rings = ""
    for rx in (74, 146, 214):
        rings += f'<rect x="{rx}" y="-15" width="6" height="30" rx="2" fill="url(#gunmetalVert)" stroke="#12151c" stroke-width="1"/>'

    etch = ""
    if show_etch:
        etch = """
        <!-- Restrained Gothic lancet etching on ricasso -->
        <g stroke="#9fb0c7" stroke-width="1.1" fill="none" opacity="0.48">
          <path d="M 272,0 L 348,0"/>
          <path d="M 282,-11 Q 305,-14 335,0 Q 305,14 282,11 Z"/>
          <path d="M 294,-6 L 316,0 L 294,6"/>
          <line x1="276" y1="-15" x2="276" y2="15"/>
        </g>
        """

    return f"""
    <g transform="translate({tx},{ty}) scale({scale})" filter="url(#softShadow)">
      <!-- Faceted Octagonal Wheel Pommel -->
      <g filter="url(#ironGrain)">
        <polygon points="0,-16 14,-34 46,-34 62,-18 62,18 46,34 14,34 0,16"
                 fill="url(#gunmetalVert)" stroke="#11151c" stroke-width="2"/>
        <polygon points="10,-12 20,-24 42,-24 52,-12 52,12 42,24 20,24 10,12"
                 fill="#232934" stroke="#6d7a8f" stroke-width="1.2"/>
        <!-- Restrained recessed penitent cross -->
        <path d="M 31,-14 L 31,14 M 21,-3 L 41,-3" stroke="#10131a" stroke-width="4" stroke-linecap="square"/>
        <path d="M 31,-13 L 31,13 M 22,-3 L 40,-3" stroke="#8592a8" stroke-width="1.2"/>
        <!-- Pommel peen block -->
        <polygon points="-10,-7 0,-11 0,11 -10,7" fill="url(#gunmetalVert)" stroke="#12161d" stroke-width="1.3"/>
      </g>

      <!-- Strict 1H Corded Muted Burgundy Leather Grip -->
      <path d="M 62,-14 L 222,-16 L 222,16 L 62,14 Z" fill="url(#burgGrip)" stroke="#14090d" stroke-width="1.6"/>
      {''.join(cord_ribs)}
      {rings}

      <!-- Symmetrical Straight Double-Edged Blade -->
      <g filter="url(#ironGrain)">
        <!-- Upper bevel (lit) -->
        <path d="M 252,-30 L 975,-19 L 1160,0 L 975,0 L 252,0 Z" fill="url(#bladeHorizTop)"/>
        <!-- Lower bevel (cool shadow to sharp silver honed edge) -->
        <path d="M 252,0 L 975,0 L 1160,0 L 975,19 L 252,30 Z" fill="url(#bladeHorizBot)"/>
        <!-- Central spine ridge from fuller end to acute tip -->
        <line x1="815" y1="0" x2="1156" y2="0" stroke="#cfd9e8" stroke-width="1.5" opacity="0.72"/>
        <!-- Deep Crisp Central Fuller (2/3 blade length) -->
        <path d="M 264,-8.5 L 800,-5.5 Q 825,0 800,5.5 L 264,8.5 Q 256,0 264,-8.5 Z"
              fill="url(#fullerGrad)" stroke="#13171f" stroke-width="1.2"/>
        <line x1="270" y1="6.8" x2="795" y2="4.3" stroke="#8f9eb4" stroke-width="1.0" opacity="0.6"/>
        <!-- Selective razor silver honed cutting edges -->
        <path d="M 254,-29.2 L 975,-18.3 L 1159,0" fill="none" stroke="#e4ecf7" stroke-width="1.6" opacity="0.92"/>
        <path d="M 254,29.2 L 975,18.3 L 1159,0" fill="none" stroke="#dce6f4" stroke-width="1.4" opacity="0.82"/>
        <!-- Subtle weathering micro-nicks along edge (restrained) -->
        <path d="M 520,-26 L 523,-23 L 526,-26 M 745,22 L 748,19 L 751,22" fill="none" stroke="#11141a" stroke-width="1.3"/>
        {etch}
      </g>

      <!-- Symmetrical Forged Iron Cruciform Crossguard (slightly down-turned toward blade) -->
      <g filter="url(#ironGrain)">
        <path d="M 218,-24
                 L 224,-108 L 234,-126 L 246,-116 L 240,-104 L 244,-26
                 L 272,-16 L 284,0 L 272,16 L 244,26
                 L 240,104 L 246,116 L 234,126 L 224,108 L 218,24 Z"
              fill="url(#gunmetalHoriz)" stroke="#101319" stroke-width="2"/>
        <!-- Guard central gothic bevel ridge -->
        <path d="M 232,-120 L 232,120" stroke="#9eabbf" stroke-width="1.8" opacity="0.72"/>
        <path d="M 222,-18 L 278,0 L 222,18" fill="none" stroke="#b6c3d6" stroke-width="1.4" opacity="0.7"/>
        <!-- Ecclesiastical restrained tarnished iron center plate -->
        <polygon points="222,-14 252,-10 264,0 252,10 222,14 218,0" fill="url(#tarnishBronze)" stroke="#14161c" stroke-width="1.3"/>
        <line x1="226" y1="0" x2="258" y2="0" stroke="#c7beb0" stroke-width="1.1" opacity="0.7"/>
      </g>
    </g>
    """


def draw_sword_b_horizontal(tx, ty, scale=1.0, show_etch=True):
    """Draw Sword B (Slender Subtly-Curved Asymmetric Knuckle-Bow War Sword) horizontally.
    Total visual span: x=0 (teardrop pommel) to x=1320 (acute curved tip) — ~14% longer slender silhouette!
    Strict 1H usable grip: x=86..234 (148u, matching single-hand space!).
    Asymmetrical Knuckle-Bow encloses +Y (bottom finger side = cutting edge side)!
    Upper edge = reinforced dark faceted spine; Lower convex edge = primary razor cutting edge!
    """
    cord_ribs = []
    for i in range(10):
        rx = 94 + i * 13.5
        cord_ribs.append(
            f'<path d="M {rx},-12 C {rx+5},-4 {rx+5},4 {rx+1},13 L {rx+7},13 C {rx+11},4 {rx+11},-4 {rx+6},-12 Z" '
            f'fill="#210c12" opacity="0.72"/>'
            f'<path d="M {rx+1},-10 C {rx+5},-3 {rx+5},4 {rx+2},11" fill="none" stroke="#7d3647" stroke-width="1.2" opacity="0.55"/>'
        )

    etch = ""
    if show_etch:
        etch = """
        <!-- Restrained offset lancet rib etch near forte -->
        <g stroke="#9db0c9" stroke-width="1.05" fill="none" opacity="0.45">
          <path d="M 278,-9 L 368,-10"/>
          <path d="M 288,-3 L 350,-4 L 362,1 L 348,5 L 288,4 Z"/>
          <line x1="305" y1="-3" x2="305" y2="5"/>
          <line x1="326" y1="-3" x2="326" y2="5"/>
        </g>
        """

    return f"""
    <g transform="translate({tx},{ty}) scale({scale})" filter="url(#softShadow)">
      <!-- Elongated Faceted Gothic Teardrop Counterweight Pommel -->
      <g filter="url(#ironGrain)">
        <path d="M 0,4 Q 12,-14 48,-17 L 88,-14 L 88,14 L 44,21 Q 10,18 0,4 Z"
              fill="url(#gunmetalVert)" stroke="#11151c" stroke-width="2"/>
        <path d="M 6,4 Q 28,-5 84,-4" fill="none" stroke="#9aa8bd" stroke-width="1.5" opacity="0.75"/>
        <polygon points="36,-8 58,-9 64,0 56,9 36,8 28,0" fill="url(#tarnishBronze)" stroke="#14171f" stroke-width="1.2"/>
      </g>

      <!-- Strict 1H Slightly Contoured Muted Burgundy Leather Grip -->
      <path d="M 86,-13 Q 160,-15 234,-15 L 236,15 Q 160,16 86,14 Z"
            fill="url(#burgGrip)" stroke="#14090d" stroke-width="1.6"/>
      {''.join(cord_ribs)}
      <rect x="85" y="-15" width="7" height="30" rx="2" fill="url(#gunmetalVert)" stroke="#11141c" stroke-width="1"/>
      <rect x="225" y="-16" width="8" height="32" rx="2" fill="url(#gunmetalVert)" stroke="#11141c" stroke-width="1"/>

      <!-- Slender Subtly-Curved Single-Edged Blade (Reinforced top spine, convex lower primary cutting edge) -->
      <g filter="url(#ironGrain)">
        <!-- Main curved blade body (subtly sweeping up ~26px near tip; clipped false edge top distal 18%) -->
        <path d="M 256,-19
                 Q 680,-22 1085,-38
                 L 1170,-34 L 1320,-48
                 Q 1130,-8 920,6
                 Q 600,22 256,22 Z"
              fill="url(#bladeCurvedFace)" stroke="#141820" stroke-width="1.4"/>
        <!-- Reinforced darker faceted upper spine strip -->
        <path d="M 256,-19 Q 680,-22 1085,-38 L 1080,-28 Q 680,-12 256,-9 Z"
              fill="url(#spineDark)"/>
        <!-- Clipped distal false-edge bevel highlight (top near tip) -->
        <path d="M 1085,-38 L 1170,-34 L 1320,-48 L 1168,-26 L 1080,-28 Z"
              fill="#8f9eb4" opacity="0.65"/>
        <!-- Narrow offset fuller hugging upper spine -->
        <path d="M 282,-7 Q 650,-9 965,-21 Q 982,-18 964,-13 Q 650,-1 282,1 Z"
              fill="url(#fullerGrad)" stroke="#12161d" stroke-width="1"/>
        <path d="M 285,0.5 Q 650,-1.5 960,-13.5" fill="none" stroke="#8b99af" stroke-width="1" opacity="0.6"/>
        <!-- Primary Convex Honed Cutting Edge (Razor Silver Specular along lower curve) -->
        <path d="M 256,21.2 Q 600,21.2 920,5.2 Q 1130,-8.8 1319,-47.8"
              fill="none" stroke="#e9f0fa" stroke-width="2.1" opacity="0.95"/>
        <path d="M 1086,-37.5 L 1170,-33.5 L 1319,-47.8"
              fill="none" stroke="#cdd8e8" stroke-width="1.3" opacity="0.8"/>
        <!-- Subtle weathering nicks -->
        <path d="M 670,15 L 673,12 L 676,15 M 990,-1 L 993,-4 L 996,-1" fill="none" stroke="#11141a" stroke-width="1.2"/>
        {etch}
      </g>

      <!-- Distinctive Asymmetrical Gothic Knuckle-Bow Guard (protects dominant fingers on +Y edge side) -->
      <g filter="url(#ironGrain)">
        <!-- Swept Gothic Knuckle-Bow Bar curving from ricasso under grip back to pommel neck -->
        <path d="M 244,18
                 C 258,72 222,94 156,92
                 C 98,90 74,64 78,16
                 L 92,16
                 C 90,54 108,74 156,76
                 C 208,78 236,60 226,18 Z"
              fill="url(#gunmetalVert)" stroke="#101319" stroke-width="2"/>
        <!-- Knuckle-bow lancet rib ridge & piercing -->
        <path d="M 235,28 C 244,68 214,84 156,84 C 106,83 84,60 85,22"
              fill="none" stroke="#a7b5ca" stroke-width="1.5" opacity="0.75"/>
        <!-- Asymmetric decorative gothic lancet side-flange / knuckle shield -->
        <path d="M 220,16 L 260,20 C 266,46 250,62 228,64 C 234,46 226,30 220,16 Z"
              fill="url(#gunmetalHoriz)" stroke="#101319" stroke-width="1.6"/>
        <ellipse cx="241" cy="40" rx="5" ry="11" fill="#101318" stroke="#7c8a9f" stroke-width="1"/>
        <!-- Short crisp rear quillon spur on spine side (-Y) -->
        <path d="M 228,-16 L 244,-18 L 266,-44 L 252,-54 L 236,-34 L 224,-18 Z"
              fill="url(#gunmetalVert)" stroke="#101319" stroke-width="1.8"/>
        <path d="M 236,-20 L 258,-46" stroke="#b3c1d4" stroke-width="1.3" opacity="0.75"/>
        <!-- Central guard collar & forged gothic beak over ricasso -->
        <path d="M 224,-22 L 256,-24 L 284,-14 L 264,0 L 282,16 L 254,25 L 224,22 Z"
              fill="url(#gunmetalHoriz)" stroke="#101319" stroke-width="2"/>
        <polygon points="234,-11 262,-7 262,8 234,11" fill="url(#tarnishBronze)" stroke="#14171f" stroke-width="1.2"/>
      </g>
    </g>
    """


def build_sword_a_sheet():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
  {COMMON_DEFS}
  <rect width="1920" height="1080" fill="url(#bgGrad)"/>
  <rect width="1920" height="1080" fill="url(#gridPat)"/>

  <!-- Header -->
  <rect x="0" y="0" width="1920" height="92" fill="#121720" opacity="0.95"/>
  <line x1="0" y1="92" x2="1920" y2="92" stroke="#303b4d" stroke-width="2"/>
  <text x="48" y="42" fill="#edf2fa" font-family="Segoe UI, Microsoft YaHei, sans-serif" font-size="28" font-weight="700">SWORD A — 忏悔十字骑士直剑 (Ecclesiastical Cruciform Arming Sword)</text>
  <text x="48" y="72" fill="#9aa8bc" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15">STAGE A ART MASTER  |  GRIP: ONE-HANDED  |  FAMILY CANDIDATE: sword_1h_balanced (Target Tier A)  |  PHYSICS: NULL UNTIL STAGE B 3D MODEL</text>
  <rect x="1630" y="24" width="242" height="44" rx="6" fill="#232c3b" stroke="#53637d" stroke-width="1.2"/>
  <text x="1751" y="51" text-anchor="middle" fill="#e6b85c" font-family="Consolas, sans-serif" font-size="14" font-weight="700">SYMMETRIC DOUBLE-EDGED</text>

  <!-- Section 1: Primary Flat Elevation -->
  <text x="56" y="138" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15" font-weight="700">01. PRIMARY FLAT ELEVATION (主视图 · 对称直刃与单手十字护手)</text>
  <line x1="56" y1="150" x2="1400" y2="150" stroke="#2c3545" stroke-width="1"/>
  <!-- Alignment guide lines -->
  <line x1="120" y1="320" x2="1460" y2="320" stroke="#3b485e" stroke-width="1" stroke-dasharray="6,6" opacity="0.6"/>
  {draw_sword_a_horizontal(135, 320, scale=1.08)}

  <!-- Dimension & feature callouts (strictly qualitative / candidate, zero fabricated meters!) -->
  <g font-family="Consolas, Microsoft YaHei, sans-serif" font-size="13" fill="#b7c4d6" stroke="#62738c" stroke-width="1">
    <!-- Pommel -->
    <line x1="168" y1="365" x2="168" y2="442"/><circle cx="168" cy="365" r="3" fill="#e6b85c"/>
    <text x="168" y="462" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">八角配重球</text>
    <text x="168" y="480" text-anchor="middle" stroke="none" fill="#8f9eb4">Octagonal Wheel Pommel</text>

    <!-- 1H Usable Grip bracket -->
    <line x1="205" y1="358" x2="372" y2="358" stroke="#e6b85c" stroke-width="1.5"/>
    <line x1="205" y1="348" x2="205" y2="368" stroke="#e6b85c"/>
    <line x1="372" y1="348" x2="372" y2="368" stroke="#e6b85c"/>
    <text x="288" y="384" text-anchor="middle" stroke="none" fill="#e6b85c" font-weight="700">严格单手可用握柄区</text>
    <text x="288" y="402" text-anchor="middle" stroke="none" fill="#8f9eb4">usable_grip_length_m: null</text>

    <!-- Cruciform Crossguard -->
    <line x1="392" y1="184" x2="450" y2="184"/><circle cx="392" cy="184" r="3" fill="#e6b85c"/>
    <text x="458" y="188" stroke="none" fill="#e6edf6" font-weight="700">微下弯对称十字护手（护腕与近根格挡保护）</text>

    <!-- Central Fuller & Ricasso -->
    <line x1="650" y1="320" x2="650" y2="425"/><circle cx="650" cy="320" r="3" fill="#7aa9e6"/>
    <text x="650" y="445" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">中央深血槽（2/3 刃长 · 血液主要沟槽附着带）</text>

    <!-- Symmetrical Double Edge -->
    <line x1="990" y1="292" x2="990" y2="215"/><circle cx="990" cy="292" r="3" fill="#d5e2f5"/>
    <text x="990" y="205" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">对称双开刃 · 选择性冷银锐边</text>

    <!-- Acute diamond tip -->
    <line x1="1386" y1="320" x2="1386" y2="425"/><circle cx="1386" cy="320" r="3" fill="#d5e2f5"/>
    <text x="1350" y="445" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">菱形截面锐尖（兼顾劈斩与直刺）</text>
  </g>

  <!-- Section 2: Edge Thickness / Distal Taper Profile -->
  <text x="56" y="555" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15" font-weight="700">02. EDGE-THICKNESS &amp; DISTAL TAPER PROFILE (厚度侧视 · 递减刃厚与护手厚度)</text>
  <line x1="56" y1="567" x2="1350" y2="567" stroke="#2c3545" stroke-width="1"/>
  <g transform="translate(135, 625)" filter="url(#softShadow)">
    <!-- Pommel thickness -->
    <polygon points="0,-11 18,-18 46,-18 62,-10 62,10 46,18 18,18 0,11" fill="url(#gunmetalVert)" stroke="#11141c" stroke-width="1.6"/>
    <!-- Grip thickness -->
    <rect x="62" y="-11" width="160" height="22" rx="4" fill="url(#burgGrip)" stroke="#14090d" stroke-width="1.4"/>
    <!-- Guard thickness -->
    <rect x="220" y="-15" width="26" height="30" rx="3" fill="url(#gunmetalVert)" stroke="#101319" stroke-width="1.8"/>
    <!-- Distal taper blade thickness (thick near ricasso -> razor thin at tip) -->
    <polygon points="246,-7.5 640,-4.8 1020,-2.6 1160,0 1020,2.6 640,4.8 246,7.5" fill="url(#bladeHorizTop)" stroke="#161b24" stroke-width="1.1"/>
    <line x1="248" y1="0" x2="1158" y2="0" stroke="#dce6f4" stroke-width="1.2" opacity="0.8"/>
  </g>

  <!-- Cross-section diagrams -->
  <g transform="translate(56, 710)">
    <rect x="0" y="0" width="600" height="315" rx="10" fill="#151a23" stroke="#2b3546" stroke-width="1.4"/>
    <text x="22" y="34" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="14" font-weight="700">03. BLADE CROSS-SECTIONS &amp; MATERIAL LANGUAGE</text>

    <!-- Fuller Cross Section (Forte/Mid) -->
    <g transform="translate(140, 145)">
      <path d="M -82,0 L -22,-22 Q 0,-11 22,-22 L 82,0 L 22,22 Q 0,11 -22,22 Z"
            fill="url(#gunmetalVert)" stroke="#cfd9e8" stroke-width="1.8"/>
      <text x="0" y="54" text-anchor="middle" fill="#dde6f4" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700">中段深血槽双刃截面</text>
      <text x="0" y="74" text-anchor="middle" fill="#8b9ab0" font-family="Consolas, sans-serif" font-size="12">Symmetric Hollow-Fuller (减重提刚性)</text>
    </g>

    <!-- Diamond Cross Section (Distal) -->
    <g transform="translate(435, 145)">
      <polygon points="-72,0 0,-18 72,0 0,18" fill="url(#gunmetalVert)" stroke="#cfd9e8" stroke-width="1.8"/>
      <line x1="-72" y1="0" x2="72" y2="0" stroke="#161b23" stroke-width="1.2"/>
      <text x="0" y="54" text-anchor="middle" fill="#dde6f4" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700">近尖端菱形强化截面</text>
      <text x="0" y="74" text-anchor="middle" fill="#8b9ab0" font-family="Consolas, sans-serif" font-size="12">Reinforced Diamond Point</text>
    </g>

    <!-- Material Swatches -->
    <g transform="translate(22, 250)">
      <rect x="0" y="0" width="28" height="28" rx="4" fill="#323946" stroke="#68768c"/><text x="38" y="19" fill="#c7d3e3" font-family="Consolas, sans-serif" font-size="12">Weathered Gunmetal #323946</text>
      <rect x="235" y="0" width="28" height="28" rx="4" fill="#ced8e6" stroke="#68768c"/><text x="273" y="19" fill="#c7d3e3" font-family="Consolas, sans-serif" font-size="12">Cold Silver Rim #CED8E6</text>
      <rect x="448" y="0" width="28" height="28" rx="4" fill="#471c26" stroke="#68768c"/><text x="486" y="19" fill="#c7d3e3" font-family="Consolas, sans-serif" font-size="12">Burgundy</text>
    </g>
  </g>

  <!-- Section 4: Magnified Hilt & Crossguard Inset -->
  <g transform="translate(690, 710)">
    <rect x="0" y="0" width="1175" height="315" rx="10" fill="#151a23" stroke="#2b3546" stroke-width="1.4"/>
    <text x="24" y="34" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="14" font-weight="700">04. MAGNIFIED HILT, CRUCIFORM GUARD &amp; RICASSO STUDY (2.0× 护手与握柄特写)</text>
    <clipPath id="clipA"><rect x="18" y="48" width="760" height="252" rx="6"/></clipPath>
    <rect x="18" y="48" width="760" height="252" rx="6" fill="#0e1218" stroke="#242d3c"/>
    <g clip-path="url(#clipA)">
      {draw_sword_a_horizontal(82, 174, scale=1.08)}
    </g>
    <!-- Design notes panel -->
    <g transform="translate(804, 64)" font-family="Microsoft YaHei, sans-serif" font-size="13.5" fill="#cfd9e8">
      <text x="0" y="16" fill="#e6b85c" font-weight="700">设计核心特征（与 Sword B 明确区隔）：</text>
      <text x="0" y="46">• 经典对称双开刃直剑：平衡感贴近护手强刃区。</text>
      <text x="0" y="76">• 十字护手双臂对称：50° 胸前立刃时提供稳固</text>
      <text x="14" y="98">护腕几何，且不额外干涉板甲手背。</text>
      <text x="0" y="128">• 克制宗教装饰：仅于刃根与配重球保留阴刻</text>
      <text x="14" y="150">哥特拱纹与古旧冷铁片，严禁浮夸黄金饰件。</text>
      <text x="0" y="180">• 血液与锻造空间：双刃缘 + 中央深血槽 + 十字</text>
      <text x="14" y="202">护手根缝构成高辨识度对称附着路径。</text>
      <text x="0" y="232" fill="#89a8d4" font-family="Consolas, sans-serif" font-size="12">Status: Candidate Master (Mass/CoM/MoI = null)</text>
    </g>
  </g>
</svg>"""
    svg_p = OUT / "sword_a_penitent_arming_master.svg"
    png_p = OUT / "sword_a_penitent_arming_master.png"
    svg_p.write_text(svg, encoding="utf-8")
    render_svg(svg_p, png_p)


def build_sword_b_sheet():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
  {COMMON_DEFS}
  <rect width="1920" height="1080" fill="url(#bgGrad)"/>
  <rect width="1920" height="1080" fill="url(#gridPat)"/>

  <!-- Header -->
  <rect x="0" y="0" width="1920" height="92" fill="#121720" opacity="0.95"/>
  <line x1="0" y1="92" x2="1920" y2="92" stroke="#303b4d" stroke-width="2"/>
  <text x="48" y="42" fill="#edf2fa" font-family="Segoe UI, Microsoft YaHei, sans-serif" font-size="28" font-weight="700">SWORD B — 修长微弧不对称护弓教会战剑 (Ecclesiastical Knuckle-Bow War Sword)</text>
  <text x="48" y="72" fill="#9aa8bc" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15">STAGE A ART MASTER  |  GRIP: ONE-HANDED  |  LENGTH DELTA: CANDIDATE +12%–18% (NOT LOCKED)  |  PHYSICS: NULL UNTIL STAGE B</text>
  <rect x="1595" y="24" width="277" height="44" rx="6" fill="#232c3b" stroke="#53637d" stroke-width="1.2"/>
  <text x="1733" y="51" text-anchor="middle" fill="#e6b85c" font-family="Consolas, sans-serif" font-size="14" font-weight="700">ASYMMETRIC SUBTLY CURVED</text>

  <!-- Section 1: Primary Flat Elevation -->
  <text x="56" y="138" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15" font-weight="700">01. PRIMARY FLAT ELEVATION (主视图 · 修长微弧单主刃与不对称哥特护弓)</text>
  <line x1="56" y1="150" x2="1620" y2="150" stroke="#2c3545" stroke-width="1"/>
  <line x1="100" y1="330" x2="1650" y2="330" stroke="#3b485e" stroke-width="1" stroke-dasharray="6,6" opacity="0.6"/>
  {draw_sword_b_horizontal(115, 330, scale=1.08)}

  <g font-family="Consolas, Microsoft YaHei, sans-serif" font-size="13" fill="#b7c4d6" stroke="#62738c" stroke-width="1">
    <!-- Teardrop Pommel -->
    <line x1="158" y1="354" x2="158" y2="452"/><circle cx="158" cy="354" r="3" fill="#e6b85c"/>
    <text x="158" y="472" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">修长水滴配重球</text>
    <text x="158" y="490" text-anchor="middle" stroke="none" fill="#8f9eb4">Counterweight Pommel</text>

    <!-- Knuckle Bow Guard -->
    <line x1="295" y1="428" x2="365" y2="470"/><circle cx="295" cy="428" r="3" fill="#e6b85c"/>
    <text x="372" y="474" stroke="none" fill="#e6b85c" font-weight="700">独立不对称哥特护弓（护指环 + 侧护片 · 单手握持间隙严格验证）</text>

    <!-- Rear Quillon Spur -->
    <line x1="395" y1="274" x2="435" y2="188"/><circle cx="395" cy="274" r="3" fill="#e6b85c"/>
    <text x="442" y="192" stroke="none" fill="#e6edf6" font-weight="700">背侧短后护刺（与十字护手区隔）</text>

    <!-- Reinforced Spine + Offset Fuller -->
    <line x1="940" y1="296" x2="940" y2="215"/><circle cx="940" cy="296" r="3" fill="#7aa9e6"/>
    <text x="940" y="205" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">强化厚刀背 + 贴背窄血槽（清晰区分刃背与主切削刃）</text>

    <!-- Convex Primary Cutting Edge -->
    <line x1="940" y1="346" x2="940" y2="430"/><circle cx="940" cy="346" r="3" fill="#d5e2f5"/>
    <text x="940" y="448" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">外弧单侧主切削刃（斜斩须严格切线对齐）</text>

    <!-- Clipped False Edge Tip -->
    <line x1="1490" y1="286" x2="1490" y2="215"/><circle cx="1490" cy="286" r="3" fill="#d5e2f5"/>
    <text x="1450" y="205" text-anchor="middle" stroke="none" fill="#e6edf6" font-weight="700">近尖端修长反刃削尖（微弧延伸 · 候选 +12%–18%）</text>
  </g>

  <!-- Section 2: Spine Thickness & Distal Taper Profile -->
  <text x="56" y="555" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15" font-weight="700">02. SPINE-THICKNESS &amp; DISTAL TAPER PROFILE (刀背厚度侧视 · 不对称侧护片轮廓)</text>
  <line x1="56" y1="567" x2="1520" y2="567" stroke="#2c3545" stroke-width="1"/>
  <g transform="translate(115, 625)" filter="url(#softShadow)">
    <path d="M 0,0 Q 15,-12 86,-11 L 86,11 Q 15,12 0,0 Z" fill="url(#gunmetalVert)" stroke="#11141c" stroke-width="1.5"/>
    <rect x="86" y="-10" width="146" height="20" rx="4" fill="url(#burgGrip)" stroke="#14090d" stroke-width="1.4"/>
    <!-- Guard with asymmetric side flange jutting slightly on one side -->
    <path d="M 232,-13 L 260,-13 L 260,24 L 242,24 L 232,13 Z" fill="url(#gunmetalVert)" stroke="#101319" stroke-width="1.6"/>
    <!-- Slender longer distal taper -->
    <polygon points="260,-8.5 760,-5.4 1160,-2.6 1320,0 1160,2.6 760,5.4 260,8.5" fill="url(#bladeHorizTop)" stroke="#161b24" stroke-width="1.1"/>
    <line x1="262" y1="-3" x2="1316" y2="0" stroke="#dce6f4" stroke-width="1.2" opacity="0.8"/>
  </g>

  <!-- Section 3: Cross-Sections -->
  <g transform="translate(56, 710)">
    <rect x="0" y="0" width="600" height="315" rx="10" fill="#151a23" stroke="#2b3546" stroke-width="1.4"/>
    <text x="22" y="34" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="14" font-weight="700">03. ASYMMETRIC BLADE CROSS-SECTIONS</text>

    <!-- Single-edged Reinforced Spine Wedge -->
    <g transform="translate(145, 145)">
      <path d="M -68,-14 L -68,14 L -26,14 Q -10,8 6,14 L 84,0 L 6,-14 Q -10,-8 -26,-14 Z"
            fill="url(#gunmetalVert)" stroke="#cfd9e8" stroke-width="1.8"/>
      <text x="0" y="54" text-anchor="middle" fill="#dde6f4" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700">厚背单刃楔形截面</text>
      <text x="0" y="74" text-anchor="middle" fill="#8b9ab0" font-family="Consolas, sans-serif" font-size="12">Thick Spine + Offset Fuller</text>
    </g>

    <!-- Clipped False Edge Tip Section -->
    <g transform="translate(435, 145)">
      <polygon points="-62,0 8,-14 74,0 8,14" fill="url(#gunmetalVert)" stroke="#cfd9e8" stroke-width="1.8"/>
      <line x1="-62" y1="0" x2="74" y2="0" stroke="#161b23" stroke-width="1.1"/>
      <text x="0" y="54" text-anchor="middle" fill="#dde6f4" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700">远端反刃削尖截面</text>
      <text x="0" y="74" text-anchor="middle" fill="#8b9ab0" font-family="Consolas, sans-serif" font-size="12">Asymmetric False-Edge Taper</text>
    </g>

    <g transform="translate(22, 248)" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="12" fill="#9fb0c7">
      <text x="0" y="14">• 相比 Sword A：刃宽更收窄以控制总重，避免落入重剑/双手剑门槛。</text>
      <text x="0" y="36">• Stage B 实测红线：若+12%–18%破坏单手操控，优先收缩刃长保合理性。</text>
    </g>
  </g>

  <!-- Section 4: Magnified Knuckle-Bow Inset -->
  <g transform="translate(690, 710)">
    <rect x="0" y="0" width="1175" height="315" rx="10" fill="#151a23" stroke="#2b3546" stroke-width="1.4"/>
    <text x="24" y="34" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="14" font-weight="700">04. MAGNIFIED ASYMMETRIC KNUCKLE-BOW &amp; GRIP STUDY (2.0× 护弓与单手握柄特写)</text>
    <clipPath id="clipB"><rect x="18" y="48" width="760" height="252" rx="6"/></clipPath>
    <rect x="18" y="48" width="760" height="252" rx="6" fill="#0e1218" stroke="#242d3c"/>
    <g clip-path="url(#clipB)">
      {draw_sword_b_horizontal(56, 122, scale=1.42)}
    </g>
    <g transform="translate(804, 64)" font-family="Microsoft YaHei, sans-serif" font-size="13.5" fill="#cfd9e8">
      <text x="0" y="16" fill="#e6b85c" font-weight="700">设计核心特征（单手高辨识异形）：</text>
      <text x="0" y="46">• 不对称独立护弓：弧形锻铁护弓包裹主手四指，</text>
      <text x="14" y="68">与 Sword A 十字护手在 64–96px 下即清晰可辨。</text>
      <text x="0" y="98">• 单侧微弧切削刃：重心预期略前移，配以修长</text>
      <text x="14" y="120">水滴配重球与护弓铁料拉回单手平衡带。</text>
      <text x="0" y="150">• Stage B 重点压力测试：护弓对板甲手套间隙、</text>
      <text x="14" y="172">单刃切线对齐与全连续轨迹地面净空（如实判定</text>
      <text x="14" y="194">A 级或 B 级，绝不掩盖问题）。</text>
      <text x="0" y="232" fill="#89a8d4" font-family="Consolas, sans-serif" font-size="12">Status: Candidate Master (Mass/CoM/MoI = null)</text>
    </g>
  </g>
</svg>"""
    svg_p = OUT / "sword_b_ecclesiastical_warsword_master.svg"
    png_p = OUT / "sword_b_ecclesiastical_warsword_master.png"
    svg_p.write_text(svg, encoding="utf-8")
    render_svg(svg_p, png_p)


def build_dual_analysis_sheet():
    """Side-by-side 1:1 aligned Sword A vs. Sword B structural, grip, parry contact, blood & forging map."""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
  {COMMON_DEFS}
  <rect width="1920" height="1080" fill="url(#bgGrad)"/>
  <rect width="1920" height="1080" fill="url(#gridPat)"/>

  <!-- Header -->
  <rect x="0" y="0" width="1920" height="92" fill="#121720" opacity="0.95"/>
  <line x1="0" y1="92" x2="1920" y2="92" stroke="#303b4d" stroke-width="2"/>
  <text x="48" y="42" fill="#edf2fa" font-family="Segoe UI, Microsoft YaHei, sans-serif" font-size="27" font-weight="700">DUAL WEAPONS STRUCTURE, GRIP, PARRY CONTACT, BLOOD &amp; FORGING ANALYSIS</text>
  <text x="48" y="72" fill="#9aa8bc" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="14.5">1:1 GRIP-ORIGIN ALIGNED COMPARISON (对齐于单手握持中心 WeaponSocket)  |  ALL PHYSICAL METRICS CANDIDATE / NULL UNTIL STAGE B</text>

  <!-- Vertical Alignment Guide: WeaponSocket Grip Palm Center (x=310) & Guard Root (x=392) -->
  <line x1="310" y1="125" x2="310" y2="795" stroke="#e6b85c" stroke-width="1.6" stroke-dasharray="6,5"/>
  <text x="310" y="118" text-anchor="middle" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="13" font-weight="700">WeaponSocket (单手掌心握持原点对齐)</text>
  <line x1="392" y1="140" x2="392" y2="795" stroke="#58a6ff" stroke-width="1.2" stroke-dasharray="4,5" opacity="0.7"/>
  <text x="392" y="138" text-anchor="middle" fill="#58a6ff" font-family="Consolas, sans-serif" font-size="12">Guard Root</text>

  <!-- Tip Comparison Guides -->
  <line x1="1386" y1="220" x2="1386" y2="760" stroke="#7d8fa8" stroke-width="1.2" stroke-dasharray="5,5" opacity="0.7"/>
  <line x1="1542" y1="220" x2="1542" y2="760" stroke="#e6b85c" stroke-width="1.4" stroke-dasharray="5,5" opacity="0.8"/>
  <path d="M 1386,740 L 1542,740" stroke="#e6b85c" stroke-width="2"/>
  <text x="1464" y="730" text-anchor="middle" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="12.5" font-weight="700">候选刃长差 (+12%–18%)</text>
  <text x="1464" y="758" text-anchor="middle" fill="#9aa8bc" font-family="Consolas, sans-serif" font-size="11.5">(Candidate Only — Stage B 实测校验)</text>

  <!-- ROW 1: SWORD A (Grip center at local x=145 -> screen x=310 => tx=153 with scale=1.08; Wait: 153 + 145*1.08 = 309.6) -->
  <text x="56" y="168" fill="#e6edf6" font-family="Microsoft YaHei, sans-serif" font-size="18" font-weight="700">SWORD A · 忏悔十字骑士直剑</text>
  <text x="455" y="168" fill="#8b9ab0" font-family="Consolas, sans-serif" font-size="13">Symmetric Double-Edged | Bilateral Cutting (+X/-X) | Target Tier A</text>
  {draw_sword_a_horizontal(153, 305, scale=1.08)}

  <!-- Functional Zone Overlays on Sword A -->
  <!-- Legal Parry Contact Region (Dynamic span 8%–72%, NOT fixed midpoint!) -->
  <rect x="445" y="255" width="590" height="100" rx="8" fill="#4aa3ff" fill-opacity="0.11" stroke="#58a6ff" stroke-width="1.6" stroke-dasharray="6,4"/>
  <text x="740" y="246" text-anchor="middle" fill="#70b8ff" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700">合法格挡接触区（动态碰撞点沿此区间实时传入，绝不写死中点）</text>
  <!-- 3 example dynamic contact sparks along blade -->
  <circle cx="535" cy="276" r="5" fill="#ffffff" stroke="#58a6ff" stroke-width="2"/>
  <circle cx="740" cy="280" r="5" fill="#ffffff" stroke="#58a6ff" stroke-width="2"/>
  <circle cx="945" cy="284" r="5" fill="#ffffff" stroke="#58a6ff" stroke-width="2"/>

  <!-- Blood Attachment & Forging Thermal Band on Sword A -->
  <path d="M 435,286 L 1180,295 L 1380,305 L 1180,315 L 435,324 Z" fill="url(#bloodGrad)"/>
  <path d="M 520,298 L 990,300 L 990,310 L 520,312 Z" fill="url(#forgeGrad)" filter="url(#glowForge)" opacity="0.65"/>
  <text x="740" y="376" text-anchor="middle" fill="#f08c65" font-family="Microsoft YaHei, sans-serif" font-size="12.5">血液附着区（双刃缘 + 中央深血槽 + 护手根缝） &amp; 锻造热传导允许区（从实际碰撞点双向蔓延）</text>

  <!-- ROW 2: SWORD B (Grip center at local x=160 -> screen x=310 => tx=137 with scale=1.08; 137 + 160*1.08 = 309.8) -->
  <text x="56" y="458" fill="#e6edf6" font-family="Microsoft YaHei, sans-serif" font-size="18" font-weight="700">SWORD B · 修长微弧不对称护弓教会战剑</text>
  <text x="56" y="480" fill="#8b9ab0" font-family="Consolas, sans-serif" font-size="12.5">Asymmetric Knuckle-Bow | Unilateral Convex Cutting Edge (+X) | Tier A/B Stress-Test Sample</text>
  {draw_sword_b_horizontal(137, 585, scale=1.08)}

  <!-- Legal Parry Contact Region on Sword B -->
  <path d="M 445,535 Q 780,530 1120,510 L 1125,610 Q 780,632 445,632 Z"
        fill="#4aa3ff" fill-opacity="0.11" stroke="#58a6ff" stroke-width="1.6" stroke-dasharray="6,4"/>
  <text x="780" y="514" text-anchor="middle" fill="#70b8ff" font-family="Microsoft YaHei, sans-serif" font-size="13" font-weight="700">合法格挡接触区（强化刃基 + 不对称护弓护指区 · 动态碰撞点驱动）</text>
  <circle cx="530" cy="608" r="5" fill="#ffffff" stroke="#58a6ff" stroke-width="2"/>
  <circle cx="790" cy="604" r="5" fill="#ffffff" stroke="#58a6ff" stroke-width="2"/>
  <circle cx="1040" cy="586" r="5" fill="#ffffff" stroke="#58a6ff" stroke-width="2"/>

  <!-- Blood & Forging on Sword B convex cutting edge -->
  <path d="M 420,592 Q 790,595 1135,578 Q 1345,563 1538,534 L 1510,552 Q 1140,594 790,608 L 420,608 Z" fill="url(#bloodGrad)"/>
  <path d="M 560,596 Q 820,596 1060,582 L 1060,592 Q 820,606 560,606 Z" fill="url(#forgeGrad)" filter="url(#glowForge)" opacity="0.65"/>
  <text x="820" y="658" text-anchor="middle" fill="#f08c65" font-family="Microsoft YaHei, sans-serif" font-size="12.5">非对称血液附着（外弧主刃 + 贴背窄血槽 + 削尖反刃） &amp; 锻造变异空间（外弧微锯齿/热鳞）</text>

  <!-- Bottom Comparison Table Box -->
  <g transform="translate(48, 810)">
    <rect x="0" y="0" width="1824" height="236" rx="10" fill="#141922" stroke="#2c3648" stroke-width="1.4"/>
    <text x="24" y="34" fill="#e6b85c" font-family="Consolas, Microsoft YaHei, sans-serif" font-size="15" font-weight="700">STRUCTURAL COMPATIBILITY MATRIX (双武器握持与动作族兼容对比要点)</text>
    <line x1="20" y1="48" x2="1804" y2="48" stroke="#283244"/>

    <!-- Column 1 -->
    <g transform="translate(24, 76)" font-family="Microsoft YaHei, sans-serif" font-size="13.5" fill="#cfd9e8">
      <text x="0" y="0" fill="#70b8ff" font-weight="700">1. 单手握持与护手约束</text>
      <text x="0" y="28">• 两把剑严格对齐同等单手可用握柄长度。</text>
      <text x="0" y="54">• Sword A 十字护手无指背封闭约束；</text>
      <text x="0" y="78">• Sword B 独立护弓须在 Stage B 逐帧校验</text>
      <text x="12" y="102">手套指节与前臂甲的零穿模间隙。</text>
      <text x="0" y="130" fill="#e6b85c">• 绝不缩放武器或拉长握柄来凑合兼容。</text>
    </g>

    <!-- Column 2 -->
    <g transform="translate(485, 76)" font-family="Microsoft YaHei, sans-serif" font-size="13.5" fill="#cfd9e8">
      <text x="0" y="0" fill="#70b8ff" font-weight="700">2. 主切削刃与轨迹要求</text>
      <text x="0" y="28">• Sword A 对称双刃：正反挥砍刃向均合法。</text>
      <text x="0" y="54">• Sword B 单侧外弧主刃：斜斩全轨迹必须</text>
      <text x="12" y="78">保持外弧刃口领先并严格切线对齐。</text>
      <text x="0" y="106">• 两剑导出各自独立 3D 剑尖轨迹与 Hitbox，</text>
      <text x="12" y="130">且须全连续轨迹检查地面净空。</text>
    </g>

    <!-- Column 3 -->
    <g transform="translate(960, 76)" font-family="Microsoft YaHei, sans-serif" font-size="13.5" fill="#cfd9e8">
      <text x="0" y="0" fill="#70b8ff" font-weight="700">3. 完美格挡与锻造事件解耦</text>
      <text x="0" y="28">• 有效格挡窗口与完美格挡窗口完全独立。</text>
      <text x="0" y="54">• 接触点由战斗碰撞实时传入合法区间，</text>
      <text x="12" y="78">严禁写死在剑刃中部。</text>
      <text x="0" y="106">• 仅当血液/材料/武器状态与锻造条件全达标</text>
      <text x="12" y="130">时触发独立锻造事件并自接触点双向传导。</text>
    </g>

    <!-- Column 4 -->
    <g transform="translate(1425, 76)" font-family="Microsoft YaHei, sans-serif" font-size="13.5" fill="#cfd9e8">
      <text x="0" y="0" fill="#70b8ff" font-weight="700">4. 三级兼容分级目标</text>
      <text x="0" y="28">• 目标：两把剑争取达到 A 级完全复用。</text>
      <text x="0" y="54">• 红线：若 Sword B 护弓、刃长或惯量在</text>
      <text x="12" y="78">Stage B 需局部姿态/时序/人物帧适配，</text>
      <text x="12" y="102">必须如实定级为 B 级并报告物理根因。</text>
      <text x="0" y="130" fill="#89a8d4" font-family="Consolas, sans-serif" font-size="12">Mass / CoM / MoI: null (Stage B)</text>
    </g>
  </g>
</svg>"""
    svg_p = OUT / "dual_weapons_structure_and_grip_analysis.svg"
    png_p = OUT / "dual_weapons_structure_and_grip_analysis.png"
    svg_p.write_text(svg, encoding="utf-8")
    render_svg(svg_p, png_p)


if __name__ == "__main__":
    build_sword_a_sheet()
    build_sword_b_sheet()
    build_dual_analysis_sheet()
    print("ALL 3 WEAPON MASTER & ANALYSIS SHEETS BUILT!")
