"""Domain contracts for Cathedral HD-2D Benchmark V5.

Strictly physical-metric definitions (meters) so 48 / 64 / 96 / 128 px/m density
experiments remain 100% scale-invariant across every resolution.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from enum import Enum
from typing import Literal, Optional


class ReferenceCategory(str, Enum):
    OT2_ACTUAL_GAME_SCREENSHOT = "ot2_actual_game_screenshot"
    REAL_PHYSICAL_PHOTO_CC0 = "real_physical_material_photo_cc0"
    PROJECT_CONCEPT_ART = "project_concept_art"
    AI_GENERATED_ART_REFERENCE = "ai_generated_art_reference"
    AI_GENERATED_ART_MASTER = "ai_generated_art_master"


@dataclass(frozen=True)
class PhysicalTileSpec:
    """Physical real-world tile span in meters & target texel density."""
    name: str
    width_m: float
    height_m: float
    density_px_per_m: int
    wrap_x: bool = True
    wrap_y: bool = True

    @property
    def width_px(self) -> int:
        return int(round(self.width_m * self.density_px_per_m))

    @property
    def height_px(self) -> int:
        return int(round(self.height_m * self.density_px_per_m))

    @property
    def texel_spacing_m(self) -> float:
        """Exact physical distance (meters) between adjacent texels."""
        return 1.0 / float(self.density_px_per_m)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["width_px"] = self.width_px
        d["height_px"] = self.height_px
        d["texel_spacing_m"] = self.texel_spacing_m
        return d


@dataclass(frozen=True)
class PhysicalStonePBRConfig:
    """Metric-invariant 3-layer PBR channel synthesis parameters.

    ALL lengths & depths are defined in PHYSICAL METERS — NEVER raw pixels!
    Setting any layer strength to 0.0 cleanly disables that layer for ablation studies.
    Flat dressed stone is explicitly allowed to have calm flat normals!
    """
    mode: Literal["wall", "floor", "column_residual", "altar_carved"]
    wrap_x: bool = True
    wrap_y: bool = True

    # Layer 1: Segmented block structure (optional gentle tilt — 0.0 keeps dressed stone flat!)
    micro_tilt_deg: float = 0.0          # Max random block tilt in degrees (0.0 = calm flat dressed face!)
    block_height_step_m: float = 0.002   # Subtle mortar-bed seating depth variation (meters)
    block_rough_jitter: float = 0.035    # Gentle per-block wear variation

    # Layer 2: Edge bevel, recessed mortar & localized spalling/chipping (in PHYSICAL METERS)
    bevel_width_m: float = 0.038         # Bevel transition inward from mortar seam (meters)
    mortar_depth_m: float = 0.012        # Physical recess depth of mortar joints (meters)
    chip_strength: float = 0.25          # Localized spalling/chip modulation (0.0 disables chipping)
    chip_scale_m: float = 0.14           # Physical spatial wavelength of edge chips (meters)

    # Layer 3: High-frequency limestone mineral grain & pore erosion (in PHYSICAL METERS)
    mineral_grain_amp_m: float = 0.0012  # Physical amplitude of micro-grain height (0.0 disables)
    pore_depth_m: float = 0.0022         # Pitted limestone micro-cavities depth (0.0 disables)
    strata_amp_m: float = 0.0008         # Subtle horizontal sedimentary bedding ripple (meters)

    # Physical Roughness semantics (decoupled from albedo luminance!)
    rough_face_min: float = 0.66
    rough_face_max: float = 0.80
    rough_mortar: float = 0.94
    rough_moss: float = 0.96
    floor_center_wear_rough: Optional[float] = None  # Experimental candidate override for worn floor centers

    # Normal conversion physical scale multiplier (1.0 = exact dH_m / dx_m physical slope)
    normal_slope_gain: float = 1.0

    def to_dict(self) -> dict:
        return asdict(self)
