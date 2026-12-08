# Gate A2 Mandatory Five-Game Reference Art Study

**Project**: Combat Art Benchmark 01 — Gate A2 (Corrective Art-Production Stage)  
**Visual Reference Board**: [REFERENCE_PIXEL_CRAFT_BOARD.png](file:///D:/combat_art_benchmark_01/art/combat_benchmark_01/gate_a2/references/REFERENCE_PIXEL_CRAFT_BOARD.png)  
**Methodology**: Direct visual inspection of real `1920x1080@60fps` gameplay footage captures from all five reference titles. In strict compliance with Gate A2 Section 2.6, every finding below explicitly separates **`[Direct Visual Observation]`** (what is directly visible in the captured frames) from **`[Project Design Interpretation]`** (how we apply those lessons to our original Gothic knight and dual-sword foundation).

---

## 1. Source Verification Manifest

| # | Reference Title | Primary Benchmark Role | Captured Source Evidence |
|---|---|---|---|
| 1 | **Octopath Traveler II** | HD-2D 3D lighting, sprite-to-architecture clarity, pixel-cluster discipline | Real 1080p60 outdoor HD-2D gameplay frame (`3ijqKCp7h-E`) |
| 2 | **Blasphemous II** | Dark ecclesiastical helmet silhouette, articulated steel planes, weapon bevel clarity | Real 1080p60 Ruego al Alba combat frame (`cs_04_blasphemous2_ruego_al_alba_1080p60__01_f068.png`) |
| 3 | **The Last Faith** | Gothic cathedral scale, dark stone vs. dark character separation, cloak folding | Real 1080p60 cathedral nave gameplay frame (`Z0hP15mw9to`) |
| 4 | **Castlevania: Symphony of the Night** | Heroic silhouette proportion, sweeping non-jagged cloak masses, selective metallic trim | Real 1080p60 Alucard corridor frame (`Vke_g3-jgWU`) |
| 5 | **Castlevania: Order of Ecclesia** | Tight-palette multi-material separation (matte cloth vs. leather vs. glossy accents vs. dark metal) | Real 1080p60 Shanoa dungeon stance frame (`lFB_2Mrs9rM`) |

---

## 2. Per-Title Analysis

### 2.1 Octopath Traveler II

- **`[Direct Visual Observation]`**
  - Pixel sprites retain crisp, unfiltered grid boundaries even inside shallow depth-of-field 3D environments and dynamic ground shadows.
  - Dark-armored figures (center armored commander and foreground armored soldiers) remain readable in bright sunlit scenes through tight 1–2px selective specular ridges along shoulder and helm edges, paired with warm-hue shadow anchoring.
  - Crimson surcoats and dark armor never bleed into one muddy mid-tone because hue temperature and value steps are cleanly clustered.
- **`[Project Design Interpretation]`**
  - Our knight sprites must preserve sharp nearest-neighbor pixel authorship when composited into Cathedral V7 3D lighting (no blurry bilinear resampling or hazy anti-aliased silhouettes).
  - Blackened steel armor must maintain coherent dark value planes accented by restrained, directional cold-silver specular edges so Cathedral torchlight and cool ambient fill read naturally.

### 2.2 Blasphemous II

- **`[Direct Visual Observation]`**
  - The Penitent One's conical *Capirote* helmet creates an unmistakable top silhouette through strong vertical height, pointed apex, and a sharp vertical bright-steel specular plane dividing light from shadow.
  - Chest and shoulder armor read as clean, unified metallic planes (deep slate shadow → cool mid-steel → razor-sharp highlight cluster) rather than speckled single-pixel noise.
  - The sword (*Ruego al Alba*) maintains clear edge/spine readability at gameplay distance via a clean high-value bevel contrasted against its darker crimson-wrapped hilt.
- **`[Project Design Interpretation]`**
  - Our twin-winged Gothic helmet must preserve its defining negative-space gap between the wings and a crisp recessed dark visor opening at every native resolution candidate (`96px`, `112px`, `128px`, `160px`).
  - Sword A and Sword B must never collapse into flat grey bars: their functional fullers and cutting bevels need crisp light/shadow plane separation even at gameplay scale.

### 2.3 The Last Faith

- **`[Direct Visual Observation]`**
  - In the captured `1920x1080` Gothic cathedral nave frame, Eryk stands approximately `~165px` tall on screen (`~15.3%` of viewport height).
  - The Gothic nave uses low-contrast, cool desaturated blue-slate columns and vaulted arches; the player character separates cleanly through warm leather/amber accents on boots/gauntlets, structured dark coat folds catching top-down light, and a bright pale-silver blade highlight.
- **`[Project Design Interpretation]`**
  - The observed `~15.3%` screen-height ratio directly parallels our Cathedral V7 CAM B reference (`~134.5px` at `1600x900` = `~14.9%` viewport height).
  - Evaluating `112px` and `128px` native standing heights (both close to `1:1`–`1.2:1` pixel scale at Cathedral CAM B) gives us the optimal density window where helmet wings, chest plates, gauntlet fingers, and blade fullers remain legible without turning excessively microscopic or overly chunky.
  - Warm grey-brown leather straps, muted antique bronze clasps, and deep burgundy cloth provide essential chromatic separation against cool dark cathedral stonework.

### 2.4 Castlevania: Symphony of the Night

- **`[Direct Visual Observation]`**
  - Alucard's dark charcoal/black coat and armor remain completely legible against deep crimson-and-black architectural shadows via selective high-contrast gold trim and bright value breaks along the shoulders, chest, and legs.
  - His cloak flows in 2–3 broad, smooth value masses rather than jagged sawtooth strips, giving it both visual elegance and instant silhouette clarity.
- **`[Project Design Interpretation]`**
  - Gate A1's overly noisy sawtooth cloak strips and baked wind sweep must be consolidated into **2–3 heavy, grounded muted-burgundy cloth masses** that read cleanly in silhouette and remain animation-friendly.
  - Restrained antique bronze fasteners and cold-silver armor edges will carry dark-on-dark readability inside deep architectural shadows without resorting to glowing fantasy trims.

### 2.5 Castlevania: Order of Ecclesia

- **`[Direct Visual Observation]`**
  - Shanoa's sprite distinguishes four materials simultaneously inside a modest dark palette: soft matte dark garment, glossy deep indigo waist sash, warm tan leather accents, and dark articulated boots/greaves.
  - Rather than forcing all surfaces onto one uniform brightness curve, each surface expresses material identity through its own highlight tightness and hue shift.
- **`[Project Design Interpretation]`**
  - Gate A1's critical defect — clamping the entire knight into 12 opaque colors — destroyed material identity and produced muddy blue-grey metal.
  - Gate A2 replaces global low-color quantization with **6 independent material ramps** (40–95+ natural pixel colors total):
    1. **Weathered Blackened Steel** (neutral-cool dark iron core, broad planes, non-muddy)
    2. **Selective Cold Silver Edges** (crisp 1px rim speculars on helmet, pauldrons, chest ridge, blade bevel)
    3. **Dark Chainmail** (clustered cool charcoal-iron link texture in armpit/hip/gorget gaps)
    4. **Warm Grey-Brown Leather** (soft matte straps, belt, gauntlets, sword grips)
    5. **Restrained Antique Dark Bronze** (muted warm-gold metallic clasps, rivets, crossguard collar)
    6. **Muted Burgundy Cloak Cloth** (deep wine-crimson heavy drape, soft matte shadows, zero neon red)

---

## 3. Synthesis Table: From Reference Insights to Gate A2 Technical Targets

| Craftsmanship Axis | Gate A1 Defect Diagnosed | Reference Evidence Anchor | Gate A2 Corrective Requirement |
|---|---|---|---|
| **Pixel Resolution** | 64/80/96px lost helmet gap, chest plates, hand/grip detail | *The Last Faith* (`~15.3%` viewport), *Blasphemous II* | Evaluate `96px`, `112px` (priority), `128px` (priority), `160px` (optional) at equal `~134.5px @ 900p` screen height |
| **Palette & Materials** | Global 17-color quantize → 12 opaque colors, muddy blue-grey | *Castlevania: OoE*, *Octopath Traveler II* | Rich per-material ramps across 6 distinct material families; zero global 12-color clamp |
| **Helmet Readability** | Twin wings merged / visor collapsed into muddy pixels | *Blasphemous II* Capirote helm clarity | Explicit negative-space gap between wings + sharp visor bevel + crisp dark recessed visor slit |
| **Armor Massing** | Repetitive noisy horizontal V-stripes | *Blasphemous II* broad steel planes | Coherent blackened-steel breastplate & fauld planes with clean dark-iron articulation seams |
| **Cloak Massing** | Jagged sawtooth strips & baked heavy wind | *Castlevania: SotN* sweeping drape | 2–3 heavy coherent burgundy cloth masses with restrained natural weight |
| **Weapon Craft & Separation** | Baked into character preview; thin/unoriginal blades | *Blasphemous II* & *The Last Faith* crisp blade contrast | Strictly weapon-free Body Sprite + independent Sword A (central fuller) & Sword B (offset fuller + knuckle-bow) + explicit Foreground Hand-Occlusion Layer |
