# Cathedral HD-2D V9 — Art Direction Bible (`High-Craft Dark Fantasy Pixel Art × Cinematic HD-2D`)

> **STATUS: DRAFT CANDIDATE (V9-A) — AWAITING HUMAN ART APPROVAL.**

---

## 1. World Vision & Aesthetic Identity

**Positioning**: **High-Craft Dark Fantasy Pixel Art × Cinematic HD-2D**.

*The Heretical Sanctuary* is not a 3D church wearing pixelated stone swatches, nor a dim purple-filtered horror dungeon. It is a **solemn, ancient, monumental Gothic astronomical sanctuary** built through the disciplined hand of pixel artistry—where architectural gravity, sculptural stone massing, quiet combat readability, and warm-versus-cool liturgical lighting converge around an original solar-astrolabe faith.

**Emotional Pillars**:
1. **Monumental Gravity** — Heavy load-bearing dressed ashlar piers, stepped bases, carved capitals, and pointed arch voussoirs that feel carved from real cathedral stone.
2. **Venerable Restraint** — Age expressed through structural wear, joint shadow, dust, patina, and selective moss—never through cheap horror skulls, gore spam, or muddy noise.
3. **Unified Handcrafted Pixel Medium** — Stone, trim, antique bronze, heavy crimson fabric, leaded stained glass, and the immutable 128px Dark-Fantasy Knight share one cohesive pixel-cluster grammar.
4. **Combat-First Clarity** — Every value band, detail budget, and lighting pool protects the player's instant read of character silhouette, blade arcs, blood coating, and golden perfect-parry forging cues.

---

## 2. Internal Character Anchor (Immutable Style Benchmark)

Reference sprites (`Gate A2 Knight 128px` & `Gate A3 Knight Combat 128px`, strictly unmodified):

| Knight Artistic Principle | How It Translates Into V9 Environment Art | Strictly Forbidden Transfer |
|---|---|---|
| **Sculptural Pixel Clusters** (deliberate 2–4px interlocking armor planes) | Build every stone block, capital leaf, arch rib, metal ring, and cloth fold from coherent flat value clusters. | Never scatter random 1px rock speckles or camouflage patches. |
| **Restrained Hue Shifting** (cool dark iron-plum shadows → warm bronze/ivory glints) | Shift stone shadows toward cool slate/charcoal-umber and lit bevels toward warm aged ash-ivory. | Never copy the Knight's black-steel / crimson palette onto walls. |
| **Zero Indiscriminate Black Outlines** (edges defined by value contrast & selective dark recesses) | Define masonry joints, brass edges, and banner hems with deep colored shadows (`#262428` / `#1D1B22`) instead of uniform `#000000` cartoons. | Never wrap bricks, banners, or glass emblems in harsh `#000` ink borders. |
| **Selective 1–2px Material Accents** | Place crisp 1–2px bevel glints strictly at structural turns (capital corners, bronze ring edges, dais step nosing). | Never repeat identical corner highlight slashes across every block. |
| **Higher Salience for Combatants** | Keep Knight & Boss contrast (`ΔL ~ 140`) cleanly above background stone (`ΔL ~ 45–65`) and combat floor (`ΔL ~ 30–40`). | Never crank environment ambient brightness to chalky white (`L > 150`). |

---

## 3. Shape First, Texture Second — Mandatory Construction Order

Every V9 architectural element, prop, and surface MUST be designed strictly in this 6-step sequence:

```text
1. Primary Shape       -> Overall silhouette, architectural proportion, and massing
2. Secondary Structure -> Coursing, stepped plinths, capital tiers, arch voussoirs, fold ribs
3. Value Groups        -> Coherent dark / mid / light structural value hierarchy (reads in grayscale!)
4. Pixel Clusters      -> Deliberate stair-stepped color planes expressing 3D turn & weight
5. Material Accents    -> Selective 1-2px chiseled bevels, metallic glints, mortar breaks
6. Selective Detail    -> Concentrated focal carving & storytelling wear ONLY where eyes rest
```

**Litmus Test**: Strip all surface micro-detail away—if the pier, arch, altar, or banner loses its structural identity, the design failed at Steps 1–3.

---

## 4. Shared Project Color Script & Value Hierarchy

| Material Family | Deep Shadow (Recess) | Core Shadow | Primary Midtone | Lit Plane | Selective Accent | Target Albedo Luminance Band |
|---|---|---|---|---|---|---|
| **Weathered Ashlar Wall** | `#25262B` (Cool Slate) | `#3A3B40` | `#555353` (Ash-Taupe) | `#716C68` | `#91887E` (Warm Ivory Edge) | `L ≈ 42–92` *(Quiet Level 4)* |
| **Sculpted Pier Shaft & Arch Trim** | `#222126` | `#3C3A3D` | `#5F5B56` (Dressed Limestone) | `#7D766D` | `#A2988A` (Carved Bevel) | `L ≈ 48–108` *(Level 3 Frame)* |
| **Combat Arena Flagstones** | `#1F2127` | `#31343C` | `#464950` (Calm Dark Slate) | `#5B5D62` | `#747370` (Worn Arris) | `L ≈ 36–74` *(Quiet Combat Bed)* |
| **Hero Altar (Honed Mensa & Relief)** | `#242329` | `#434043` | `#6D6965` (Sacred Stone) | `#928B82` | `#B8AFA1` (Honed Highlight) | `L ≈ 62–136` *(Level 2 Focal)* |
| **Oxidized Antique Bronze (Armillary)** | `#1F1A14` | `#3D3122` | `#6B5434` (Aged Bronze) | `#9E7F4B` | `#D4B46E` (Narrow Edge Glint) | `L ≈ 38–160` *(Level 2 Focal)* |
| **Ceremonial Crimson / Burgundy Cloth** | `#221016` | `#3F1820` | `#66222B` (Oxblood) | `#86313A` | `#B58F4E` (Muted Woven Gold) | `L ≈ 32–88` *(Level 2–3 Accent)* |
| **Pixel Leaded Stained Glass** | `#181A24` (Lead Came) | `#273A66` (Sapphire) | `#4B3770` (Liturgical Violet) | `#C8923E` (Amber) | `#F0CF7B` (Sun Core) | `Backlit Luminous Focal` |
| **Reserved Combat VFX Headroom** | — | — | `#B81D2A` (Arterial Blood) | `#F6A623` (Forge Heat) | `#FFF0A8` (Parry Starburst) | `L ≈ 160–255` *(Level 1 Exclusive)* |

---

## 5. Four-Level Visual & Combat Readability Hierarchy

- **Level 1 — Combat Actors & Feedback (Highest Contrast & Motion Priority)**: Hero Knight, Boss, weapon arcs, arterial/astral blood coating, incandescent forged edges, golden perfect-parry starbursts. Guaranteed unobstructed `-11.4m .. +11.4m` combat axis on `Z=8.4m`.
- **Level 2 — Sacred Architectural Focal Axis**: Sculpted Hero Altar, Antique-Bronze Armillary Sphere, Pixel-Authored Sun-Eye Stained Glass Triptych, central crimson ceremonial runner.
- **Level 3 — Architectural Framing & Diegetic Rhythm**: Sculpted compound piers with distinct shafts/capitals/plinths, stepped Gothic arch voussoirs, hanging wrought-iron candle chandeliers, wall lanterns, draped crimson banners.
- **Level 4 — Quiet Resting Surfaces & Depth Backdrop**: Calm dark weathered-slate combat flagstones, subdued ashlar walls, deep shadowed side aisles & upper vault pockets.

---

## 6. Three Concept Directions Explored in Gate V9-A

- **Direction A — Sacred Monumentality** (`v9_a_dir_a_sacred_monumentality_raw.png`): Warm-ash monumental Gothic masonry, disciplined ashlar blocks, golden upper-left clerestory beams, warm chandelier pools, crimson vestments—closest spiritual bridge to the user's target reference while keeping our combat arena wide open.
- **Direction B — Decayed Liturgical Beauty** (`v9_a_dir_b_decayed_liturgical_beauty_raw.png`): Cooler ash-slate & bone-ivory weathered abbey, selective damp-seam moss, verdigris bronze, silver-indigo twilight countered by an intimate warm altar brazier.
- **Direction C — Occult Architectural Elegance** (`v9_a_dir_c_occult_architectural_elegance_raw.png`): Bold two-tone basalt ribs vs pale limestone shafts, astronomical bronze floor inlays, esoteric solar-eclipse altar relief, cool moonlight vs firelit iron braziers.
