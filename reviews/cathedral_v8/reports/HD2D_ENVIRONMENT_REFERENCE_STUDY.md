# HD-2D Environment Reference Study — *Octopath Traveler II* Official Visual Dissection

**Phase**: Cathedral HD-2D V8 — Phase 0 (Mandatory Reference Study Before Generation)  
**Visual Evidence Manifest**: [REFERENCE_ASSET_MANIFEST.json](file:///d:/GameDev/cathedral-demo/art/environment/cathedral_v8/references/REFERENCE_ASSET_MANIFEST.json)  
**4× Integer Dissection Board**: [OT2_vs_V7_1_4x_pixel_dissection_board.png](file:///d:/GameDev/cathedral-demo/art/environment/cathedral_v8/references/OT2_vs_V7_1_4x_pixel_dissection_board.png)  

> **Epistemic Discipline**: Every analysis section below strictly separates:
> - **`[Direct Visual Observation]`** — verifiable directly from the 8 archived official Square Enix *Octopath Traveler II* 1080p/4K press screenshots (`art/environment/cathedral_v8/references/ot2_ref_01..08.jpg`) and official Inside SQUARE ENIX developer documentary (*The Birth and Evolution of HD-2D*, `r7_sWDIJOUo`, Masashi Takahashi & Keisuke Miyauchi).
> - **`[Reasonable Artistic Inference]`** — grounded visual principles inferred from comparing 1× gameplay views with 4× integer nearest-neighbor crops. We **do NOT** fabricate or guess undisclosed Unreal Engine internal shader code or proprietary constants.
> - **`[Cathedral V8 Design Rule]`** — actionable rules governing Cathedral V8 Gate E1 through E6.

---

## 1. Curated Official Square Enix Reference Set (Zero AI Imitations)

| Ref ID | Scene / Subject | Resolution | Primary Study Role |
|---|---|---:|---|
| `ot2_ref_01` | Flamechurch Chapel Interior | 1920×1080 | Triptych stained glass, altar craft, carved oak wainscoting, oblique diamond stone floor, chiaroscuro framing |
| `ot2_ref_02` | Flamechurch Cathedral Sanctum Altar | 1920×1080 | Gothic stone dais & stepped stairs, beveled square flagstones, carved blind-arcade balustrade, ashlar columns, hanging bronze chain censers, leaded side windows |
| `ot2_ref_03` | Flamechurch Stone Chapel Exterior | 1920×1080 | Limestone ashlar courses, stone-hugging moss & creeping ivy clusters, warm-lit doorway, cobble paving |
| `ot2_ref_04` | Flamechurch Cathedral Entrance Facade | 1920×1080 | Monumental stone steps, rose window, statues on carved pedestals, cool dusk vs. warm liturgical flames |
| `ot2_ref_05` | Ancient Stone Undercroft | 1920×1080 | Staggered weathered stone blocks, pointed stone archivolts, damp moss/grime staining, large fitted flagstones |
| `ot2_ref_06` | Grand Stone Facade & Courtyard | 1920×1080 | Pixel-art fluted columns, carved capitals/pedestals, verdigris bronze emblems, cobblestone floor, pixel-cluster foliage |
| `ot2_ref_07` | Warm Ecclesiastical / Tavern Wood Interior | 1920×1080 | Aged dark oak paneling, wooden tables, bookshelves, ceiling planks, warm chandelier falloff |
| `ot2_ref_08` | 4K Grand Hall Interior | 3840×2160 | Large oblique floor perspective stability, carved timber staircases, warm-cool architectural depth |

---

## 2. Structural & Material Dissection Across 10 Axes

### 2.1 Architectural Silhouette & 3D Geometry vs. Texture Division
- **`[Direct Visual Observation]`**: In `ot2_ref_02` (Flamechurch Sanctum) and `ot2_ref_01` (Flamechurch Chapel), major architectural volume—polygonal stepped dais, recessed blind-arcade balustrades, fluted/engaged pilasters, pointed arches, hanging metal censers on thick chain links, pews, and organ cabinets—is built from crisp, substantial 3D geometry with bold stepped profiles, while textures supply the carved relief rhythm, stone masonry joints, wood paneling, and edge wear.
- **`[Reasonable Artistic Inference]`**: Pixel art cannot rescue box-primitive low-poly silhouettes; conversely, overly dense smooth 3D bevels fight the chunky charm of pixel art. The sweet spot is deliberate stepped/chamfered mid-scale architectural geometry paired with bold handcrafted pixel textures.
- **`[Cathedral V8 Design Rule]`**: Upgrade pier bases, altar mensa/blind-arcade moldings, stone trim profiles, and oak furniture joinery with readable mid-scale stepped 3D silhouettes (Gate E2/E3), never relying solely on Normal Maps to fake missing architectural moldings.

### 2.2 Stone Masonry, Pixel-Cluster Scale & Mid-Scale Craftsmanship
- **`[Direct Visual Observation]`**: In 4× nearest-neighbor crops of `ot2_ref_05` (Undercroft) and `ot2_ref_02` (Sanctum), individual stone blocks read with **unmistakable visible pixel clusters even at normal 1080p gameplay distance**. Each block uses 3–4 clean stepped value planes: recessed dark mortar groove → cool slate shadow side → broad neutral stone face → selective 1–2 texel bright top/corner bevel highlight. Large quiet stone/plaster surfaces (`ot2_ref_01`) deliberately balance dense carved trim (`negative space` emphasized by Takahashi/Miyauchi in `r7_sWDIJOUo`).
- **`[Reasonable Artistic Inference]`**: Architectural stone texel density in *Octopath Traveler II* stays close enough to character sprite texel scale (visually estimated in the `~48–64 px/m` band rather than high-frequency photorealistic `96+ px/m` micro-noise) so each authored pixel cluster spans >1 screen pixel at normal gameplay camera distance.
- **`[Cathedral V8 Design Rule]`**: Test `48`, `64`, and `96 px/m` side-by-side at identical CAM B distance (Section 7). Author Gate E1 stone masters with bold **Meso-scale** sedimentary bands, chipped corners, and 3–4 step pixel clusters that remain unmistakably pixel art at 1× CAM B distance without zooming 4×.

### 2.3 Oblique Floor Readability & Paving Order
- **`[Direct Visual Observation]`**: In `ot2_ref_02` (Sanctum square beveled flagstones) and `ot2_ref_01` (diagonal stone tiles + woven carpet), floor tiles maintain strong, crisp pixel-art legibility even under shallow oblique camera viewing angles. Tile borders have clear stepped highlight/shadow bevels, subtle per-slab value shifts, and worn surface patches—never dissolving into blurry continuous noise or flat sticker decals.
- **`[Reasonable Artistic Inference]`**: Oblique floor readability requires both (a) bolder authored mid-scale slab edges/erosion clusters than vertical walls and (b) balanced anisotropic mipmap sampling rather than either blurry trilinear filtering or shimmering unfiltered point sampling.
- **`[Cathedral V8 Design Rule]`**: Author Gate E1 floor masters specifically for oblique CAM B legibility (broad foot-worn flagstones, crisp recessed joints, readable mid-scale wear bands); rebuild the central Sun-Eye medallion in Gate E2 as real inlaid architectural stone slabs rather than a printed floor graphic.

### 2.4 Columns, Carved Stonework & Non-Metallic Stone Discipline
- **`[Direct Visual Observation]`**: In `ot2_ref_06` (fluted exterior columns, 4× crop) and `ot2_ref_02` (Sanctum pilasters), columns express clear pixel-clustered stone planes and carved capitals without ever looking like shiny metallic pipes. Highlights are warm-ivory matte stone clusters along sun-facing ridges, never slick plastic specular streaks.
- **`[Cathedral V8 Design Rule]`**: Column Albedo carries chiseled limestone texture, subtle sedimentary veins, and localized pitting/water stains (ZERO baked vertical black fluting grooves, ZERO metallic highlight stripes, ZERO repeated brick-wall grids).

### 2.5 Wood Furniture, Metal Props, Textiles & Vegetation
- **`[Direct Visual Observation]`**:
  - **Wood (`ot2_ref_01`, `ot2_ref_07`)**: Rich dark aged chestnut/walnut timber with bold vertical/horizontal plank joints, carved gothic panels, and selective warm edge highlights—zero orange-saturated procedural noise.
  - **Metal (`ot2_ref_02`, `ot2_ref_06`)**: Verdigris-patinated antique bronze plaques, dark wrought-iron railings, and matte-gold hanging censers show clear separation between dark oxidized recesses and tight selective specular dots.
  - **Vegetation (`ot2_ref_03`, `ot2_ref_06`)**: Moss and ivy on `ot2_ref_03` chapel walls hug architectural joints tightly in cohesive clustered pixel silhouettes—never floating spherical bushes or uniform green speckle noise.
- **`[Cathedral V8 Design Rule]`**: Author dedicated independent Codex CLI pixel-art masters for antique oak joinery, moss/lichen/ivy atlases, embroidered textiles, and patinated ecclesiastical metals (Gates E3–E4).

### 2.6 Stained Glass, Side Windows & Chiaroscuro Lighting
- **`[Direct Visual Observation]`**:
  - **Chiaroscuro (`ot2_ref_01`, `ot2_ref_02`, `ot2_ref_07`)**: Directly echoing the *17th-century classical painting* inspiration cited in `r7_sWDIJOUo`, outer corners and high perimeter bays drop into deep dark shadow, carving dramatic visual focus onto the illuminated center altar, stained glass, and gameplay floor.
  - **Secondary Windows (`ot2_ref_02`)**: Flanking leaded windows use restrained crisp cool-white/slate mullions—strictly subordinate to the central Sacred Flame focal point.
  - **Stained Glass (`ot2_ref_01`)**: Luminous leaded glass mosaic casts motivated light onto adjacent stone jambs and the sanctuary floor without flooding the entire room in uniform purple fog.
- **`[Cathedral V8 Design Rule]`**: Never rely on uniform ambient fill, heavy fog, or strong DOF to hide weak surfaces. Every V8 material must pass Pure Albedo (Mode A) and Neutral White Light (Mode B) BEFORE motivated chiaroscuro lighting (Mode C) and final restrained atmosphere (Mode D) are layered on top.
