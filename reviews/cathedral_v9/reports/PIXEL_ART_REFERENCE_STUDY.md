# Professional Game Art Reference Study (Gate V9-R)

> Strictly studying **design principles, architectural construction, value hierarchy, pixel craftsmanship, and combat readability** from actual gameplay presentation—zero copying of layouts, characters, proprietary symbols, or assets.

---

## 1. User Target Reference Benchmark (`assets/environment/cathedral_v9/references/user_target_hd2d_cathedral_ref.jpg`)

Visual and quantitative inspection (`mean luminance = 68.4`, `p10 = 24.0`, `p90 = 125.0`) reveals why this composition reads immediately as a commercial-grade HD-2D Gothic cathedral:

1. **Shape-First Sculptural Ashlar Architecture**: Piers, stepped plinth bases, multi-tiered capitals, corbels, and pointed arch voussoirs are constructed from clean, orderly, rectilinear dressed stone blocks with **zero camouflage stone mottling**. Structural transitions (base → shaft → necking ring → carved capital → springer → stepped arch moulding) read unmistakably even at thumbnail scale (`160×90`).
2. **Deep Value Framing & Dramatic Chiaroscuro**: Outer side aisles, upper vault pockets, and recessed wall niches drop cleanly into deep charcoal-umber shadow (`L ≈ 20–40`), framing a luminous mid-bright sanctuary nave, golden clerestory sunbeams, and glowing altar focal point (`L ≈ 115–220`).
3. **Quiet Grazing-Sheen Flagstone Floor**: Broad, dark weathered-slate flagstones remain visually calm while subtle specular grazing catches warm candlelight and sunbeams—grounding characters cleanly without noisy floor patterns.
4. **Warm vs Cool Localized Light Storytelling**: Warm flickering amber-gold iron chandeliers, wall lanterns, altar candles, and a central brazier contrast against cool dusk stone shadows and luminous jewel-toned leaded stained glass.
5. **Project-Specific Adaptation (Heretical Sanctuary)**: Retain our open combat arena (zero pews blocking the `Z=8.4m` combat axis), mature 128px Dark-Fantasy Knight scale, and original Heretical Sanctuary iconography (Sun-Eye / Astrolabe Armillary / Sacred Crimson & Antique Bronze) while adopting this exact sculptural architectural discipline and dark-value chiaroscuro.

---

## 2. Game-by-Game Design Principle Extraction

### 2.1 *Octopath Traveler II* (Official Gameplay Captures in `assets/environment/cathedral_v8/references/`)
- **Study Goal**: HD-2D spatial layering, projected pixel scale, 3D architectural materials, dynamic lighting, depth separation, and sprite-world harmony.
- **Verified Gameplay Principles**:
  - **Architectural Trim Separation**: Flamechurch Cathedral (`ot2_ref_01`, `ot2_ref_02`, `ot2_ref_06`) NEVER smears one noisy stone texture over shafts, moldings, and walls; columns have crisp horizontal base/capital trim bands, recessed arch ribs use distinct darker/lighter structural values, and floors use broad calm paving separated cleanly from carved borders.
  - **Subordinate Background Contrast**: Background stone values stay compressed into a controlled mid-dark range so foreground sprites and combat sparks dominate effortlessly.
  - **Motivated Optical Polish**: Volumetric clerestory shafts, localized warm point lights, and far-plane depth softness elevate clean pixel masonry rather than hiding messy textures.

### 2.2 *Blasphemous* & *Blasphemous 2*
- **Study Goal**: Gothic religious architecture, sculptural stonework, ecclesiastical symbolism, deliberate pixel massing, and dark-fantasy narrative gravity.
- **Verified Gameplay Principles**:
  - **Sculptural Form Before Texture**: Every arch, buttress, altar plinth, and niche establishes bold primary and secondary 3D volume through discrete 3–5 step pixel value groups BEFORE any cracks, chips, or surface grain are added.
  - **Restrained Hue Shifting**: Weathered stone shifts deliberately from cool blue-slate/indigo shadows into neutral ash-grey midtones and subtle warm parchment-bone lit edges—never flat RGB darkening and never gaudy purple-filter wash.
  - **Focal Iconography Concentration**: Intricate religious carving is concentrated strictly at architectural focal points (altars, retablos, capitals, tympana), while load-bearing walls and piers provide generous visual rest areas.

### 2.3 *The Last Faith*
- **Study Goal**: Character-environment visual language unity, action-combat readability, and material articulation in dark environments.
- **Verified Gameplay Principles**:
  - **Dark-Environment Material Separation**: In moody dark-fantasy interiors, stone, wrought iron, antique bronze, and heavy drapery stay immediately distinct through silhouette, specular highlight width, and value-plane breadth—never through cranking ambient brightness up to flat chalky grey.
  - **Combat Plane Value Discipline**: Active ground surfaces remain lower-contrast and lower-frequency than the agile dark-armored protagonist, ensuring crisp silhouette separation for footwork, weapon arcs, blood splatters, and parry flashes.

### 2.4 *Castlevania: Symphony of the Night*
- **Study Goal**: Architectural ornamentation under tight pixel budgets, silhouette mastery, material abstraction, and refined pixel-cluster craft.
- **Verified Gameplay Principles**:
  - **Economical Architectural Abstraction**: Fluted shafts, carved capitals, wrought-iron chandeliers, and leaded stained glass communicate luxury with *fewer, smarter* 1–3px clusters instead of cramming microscopic sub-pixel details that collapse into noise.
  - **Weighted Drapery & Metallic Planes**: Crimson/burgundy banners read through 3–4 bold vertical fold masses (zero speckled fabric noise), and antique gold/bronze reads through sharp dark-to-bright metallic bands rather than dotted yellow stone.

---

## 3. Synthesis Matrix for Cathedral HD-2D V9

| V9 Subsystem | Primary Reference Principle | Concrete V9 Rule |
|---|---|---|
| **Masonry Walls** | *User Target Ref* + *Blasphemous* | Orderly varied ashlar blocks, quiet flat faces, deep narrow recessed joints, weathered ash-taupe/slate hue shift, zero camo patches. |
| **Columns, Capitals, Bases & Arches** | *User Target Ref* + *OT2* + *SotN* | Strict structural separation via dedicated **Column Shaft** texture + **Carved Capital / Base / Arch Moulding Trim Sheet** + sculpted Blender geometry/UVs. |
| **Combat Floor** | *User Target Ref* + *The Last Faith* | Calm, darker weathered-slate flagstones (`L ≈ 45–80`) with broad quiet interiors and restrained grazing sheen; ornament strictly confined to border/step trim. |
| **Hero Altar & Armillary** | *Blasphemous* + *User Target Ref* | Sculpted tiered silhouette, bold readable carved relief focal front (zero micro-pattern soup), broad oxidized antique-bronze planes + narrow specular edge accents. |
| **Banners & Stained Glass** | *SotN* + *User Target Ref* | Heavy vertical fold clusters with subtle woven embroidery (ZERO thick `#000000` outlines); pixel-authored stained glass with large luminous jewel panes & clean dark mullions matching environment pixel scale. |
| **4-Mode Lighting & Readability** | *Video `iU_dLQSoZRw`* + *User Target Ref* | Deep twilight architectural framing + real 3D warm lantern/chandelier/altar point lights + upper-left golden clerestory sunbeams, while Mode A & B prove form and pixel craft stand entirely without post-processing. |
