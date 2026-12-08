# Cathedral Demo — Architecture & Art Bible

> **Theme**: *The Heretical Sanctuary (异神圣堂)* — Sacred Gothic grandeur coexisting with blasphemous devotion.
> **Visual Pillar**: Authentic HD-2D / 3D-to-2D Pixel Art (*REPLACED* × *Octopath Traveler II* × *The Last Faith* × *Dead Cells* pipeline).

---

## 1. World Scale & Coordinate Spec (1 unit = 1 meter, Y-up in Godot — Monumental v2)

| Element | Coordinates (Godot) | Dimensions |
|---|---|---|
| Playable Nave Floor | `Y = 0.0`, `X ∈ [-10.8, +10.8]`, `Z ∈ [-4.2, +12.0]` | 48 m full visual nave span, 21.6 m continuous combat arena |
| Combat Plane | `Z = 0.0` | Hero & Boss move strictly on `Z = 0.0` |
| Hero Height | `1.92 m` (~1:9 ratio to nave vault; greatsword `2.15 m`) | Broad-shouldered, grounded silhouette (`160×128 px` frames @ `0.025 m/px`, 1.15× lab / 1.0× arena) |
| Boss Height | `2.65 m` (crown halo ~`2.95 m`, scepter `3.10 m`) | Tall, slender liturgical silhouette (`192×160 px` frames @ `0.025 m/px`, 1.08×) |
| Open Receding Side Aisles | `X ∈ [-24, -10.05]` & `[+10.05, +24]`, `Z < -9.5` | Vaulted cloister ambulatory with outer mullioned lancets & distant Gothic spires |
| Foreground Ruined Curbs | `Z = +5.0`, left/right framing corners | Restrained weathered stone ledges & tufts framing bottom corners |
| Altar 4-Step Dais | `Z ∈ [-4.4, -10.3]`, `Y = 0.18 / 0.36 / 0.54 / 0.72` | Monumental elevated sanctuary platform |
| Central Altar | `(0.0, 0.72, -6.30)`, scale `1.38` | Dressed limestone mensa, blind arcade, pleated frontal cloth, eye-cross |
| Armillary Sphere Reliquary | `(0.0, 4.00, -6.30)`, scale `1.48` | 3 rotating spiked antique-bronze rings + starry cosmic void orb |
| Diegetic Candelabras (6 HP) | `(±6.20, 0.36, -4.45)`, scale `1.32` | 3 candles left + 3 candles right, extinguishing strictly left-to-right |
| Central Stained Glass (Boss HP) | `(0.0, 2.80 .. 14.60, -10.35)` | `5.4 m W × 11.8 m H` pointed Gothic lancet arch |
| Side Stained Glass (L / R) | `(±6.80, 3.10 .. 11.80, -10.35)` | `3.2 m W × 8.7 m H` pointed Gothic lancet arches |
| 12 Bundled Gothic Piers | `X = ±3.85, ±10.0, ±16.6` (apse), `±12.2 / ±14.2 / ±16.0` (nave) | `12.6 m` multi-shaft clustered columns with gilded acanthus capitals |
| 4 Hanging Ecclesiastical Banners | `(±10.0, 10.1, -8.35)` & `(±12.2, 10.4, -1.95)`, scale `1.35` | Violet-gold eye-cross fabric with subtle vertex air-draft sway |
| Nave Vault Apex | `Y = 19.2 m` | Quadripartite pointed ribbed vault + single upper-right breach shaft |
| Gameplay Camera | `(cam_x, 5.1, 22.8)`, `FOV = 40°` | Symmetrical wide cathedral perspective with subtle combat tracking |

---

## 2. Color & Lighting Palette (*The Heretical Sanctuary*)

- **Architecture Stone**: Cool violet-slate limestone `#2E2A3B` (shadow) → `#4B455C` (midtone) → `#706880` (lit highlights), warm-grey lichen/dust accents `#6B6863`, dark mortar `#191622`.
- **Gilded Bronze / Capitals / Candelabras**: Antique muted gold `#8C6E3B` → `#C9A45C` → specular `#F2DC9B`.
- **Liturgical Fabric**: Deep ecclesiastical violet `#3E2454` with faded gold embroidery `#B8934A` and wine-crimson undertones `#5A1E2E`.
- **Stained Glass Jewel Palette**: Deep cobalt `#1D3E8A`, royal amethyst `#6936A8`, warm sacred amber-gold `#E6A83A`, wine crimson `#9A2A48`, lead cames `#0E0D14`.
- **Lighting Hierarchy**:
  1. **Ambient / Indirect**: Deep cool cathedral shadow (`ambient_color #4D4575`, energy `0.46`) + SSAO + SSIL + SDFGI + `ReflectionProbe` + restrained volumetric fog (`density = 0.0056`, violet-tinted haze, zero muddy washout).
  2. **Triptych Stained Glass Projectors**: Three `SpotLight3D` units placed behind the three lancets (`Z = -16.8 / -16.4`) shining forward-downward through the apse using real `light_projector` stained-glass cookies (center uses dynamic `256×256` `ImageTexture` compositing cached across 16 fracture buckets). They paint recognizable colored stained-glass pools across the flagstones AND dynamically tint Hero/Boss passing through the beams.
  3. **Restrained Roof Daylight Shaft**: Single pale-gold `SpotLight3D` entering from an upper-right vault breach (`+7.4, 20.6, -3.4`), casting one restrained god-ray without clutter.
  4. **Warm Candelabra Fill**: Subtle flickering warm amber `OmniLight3D`s (`#FFAA55`) tied to live candle count — extinguishing candles literally cools and darkens the altar flanks!
  5. **Natural Daylight Reveal (Boss Damage / Death)**: As the central stained glass cracks and shatters, neutral pale-cool daylight replaces the violet-gold central projection on the nave floor.

---

## 3. Pixel Art & 3D-to-2D Pipeline

- **Environment Texel Density**: Strict `32 px / m` with `TEXTURE_FILTER_NEAREST` on every material. Every surface carries pixel-crisp **Albedo + Normal + Roughness** maps. No full-screen pixelation blur filter.
- **Character 3D-to-2D Pipeline (Dead Cells methodology)**:
  - High-craft rigged 3D characters authored in Blender (`hero_executioner.blend`, `boss_hierarch.blend`) with IK foot-planting, spine weight transfer, sweeping weapon arcs, and multi-bone cloth/veil secondary physics.
  - Orthographic side-view multi-pass render at crisp pixel-art resolution (Hero frame `160×128 px` at `48 px/m`), anti-aliasing OFF:
    - `albedo.png` (quantized painterly pixel shading + subtle 1px tinted dark silhouette edge)
    - `normal.png` (tangent-space surface normals for real-time Godot Forward+ lighting!)
    - `material.png` (R = roughness, G = metallic, B = blade-blood mask / emissive mask, A = blade length gradient `0..1`!)
  - Displayed in Godot via `Sprite3D` + custom `pixel_character.gdshader` supporting real-time Forward+ lights, shadow casting, hit-flash, and dynamic **Combat Forging** blood/roughness/rune coating directly on the weapon blade pixels.

---

## 4. Combat Forging & Diegetic UI Domain Rules

### Diegetic UI Mapping
- **Player HP (6 Candles)**: Left candelabra (Candles 0, 1, 2) + Right candelabra (Candles 3, 4, 5). Extinguish left-to-right as HP drops `6 → 0`; relight if healed.
- **Boss HP (Central Stained Glass)**: Boss max HP `1000`.
  - Phase I (*Veiled Hierarch*): `100% – 70%` — glass develops hairline cracks at `85%`, tremors on every hit.
  - Phase II (*Torn Veil & Orbiting Gate*): `70% – 35%` — shards shatter at `68%` & `48%`, 3D golden astrolabe rings & floating cosmic eye-orbs activate!
  - Phase III (*Avatar of the Gate*): `35% – 0%` — large panes shatter at `32%` & `15%`, full cosmic void gate opens behind Boss; at `0%` entire central glass shatters into daylight!

### Combat Forging Loop (`domain/weapon_forge_model.gd`)
- **Roughness Tiers**: `HIGH` (1.35× blood gain, gritty pitted steel), `MEDIUM` (1.0× default), `LOW` (0.72× gain, higher base sharpness).
- **Blood Coating** (max combined capacity `100`):
  - **Player Blood (Active — Blood Rite `[Q]` / `[E]`)**: Hero drags gauntlet across blade, costs `1` candle (cannot kill self; requires HP > 1), coats `+45 * roughness_mult` Player Blood.
  - **Player Blood (Passive)**: On taking damage, adds `damage_candles * 18 * roughness_mult` Player Blood.
  - **Boss Blood (Special Attacks Only)**: Landing a **Heavy Strike (`[K]` / `[U]`)** or **Aerial Plunge** coats `+32 * roughness_mult` Astral Boss Blood. Normal light attacks consume `10` coated blood proportionally to fuel temporary buffs.
- **Perfect Parry → Combat Forging (`[L]` / `[F]` / `Right Click`, 160ms window)**:
  - Parrying a Boss strike with `total_blood >= 30` triggers **Combat Forge**: dramatic hitstop, anvil bell resonance, sparks, consumes coated blood, increments Forge Tier (`0 → 3`), and shifts weapon alignment:
    - **Crimson Path** (Player ratio ≥ 62%): *Judgment Bloodiron* — `+18%` damage/tier, crimson etched blade glow, unlocks wide **Crimson Cleave** shockwave on combo finisher.
    - **Astral Path** (Boss ratio ≥ 62%): *Star-Rending Edge* — `+12%` speed + `+25%` poise/tier, astral-gold runic blade, unlocks **Astral Rift Slash** wave on Heavy Strike.
    - **Covenant Hybrid** (balanced `38%–62%`): *Profane Covenant* — `+14%` damage + `+15%` poise/tier, twin-tone gold-crimson blade, restores `1` extinguished candle every 2 Heavy Strikes!
