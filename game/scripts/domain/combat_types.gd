class_name CombatTypes
extends RefCounted
## Pure domain enums and value contracts for The Heretical Sanctuary combat & forging loop.

enum RoughnessTier {
	LOW = 0,     ## Honed steel: harder to coat blood (0.72x), +8% base damage
	MEDIUM = 1,  ## Balanced weathered greatsword (1.00x)
	HIGH = 2,    ## Pitted executioner iron: eagerly binds blood (1.35x)
}

enum ForgePath {
	NONE = 0,
	CRIMSON = 1,   ## Judgment Bloodiron (Player Blood dominant >= 62%)
	ASTRAL = 2,    ## Star-Rending Edge (Boss Blood dominant >= 62%)
	COVENANT = 3,  ## Profane Covenant (Balanced dual blood 38%..62%)
}

enum BossPhase {
	VEILED = 1,    ## I / 遮蔽 (100% .. 70% HP)
	REVEALED = 2,  ## II / 显形 (70% .. 35% HP) — 3D rings + eye-orbs emerge
	GATE = 3,      ## III / 门之代行 (35% .. 0% HP) — Full cosmic gate & multi-rings
}

enum AttackKind {
	LIGHT_1,
	LIGHT_2,
	LIGHT_3,
	HEAVY,
	AERIAL,
}


class ForgeResult extends RefCounted:
	var forged: bool = false
	var new_tier: int = 0
	var path: int = ForgePath.NONE
	var consumed_player_blood: float = 0.0
	var consumed_boss_blood: float = 0.0
	var reason: String = ""
