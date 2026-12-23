--!strict
-- What guns and hits sound like, without any Roblox objects. Justin picked the four sounds by ear on 2026-12-22. Every
-- number here is Claude's choice. `src/client/FightSounds.luau` plays them, and `sounds/fight/make.py` mixes
-- the three that aren't in the Creator Store.
local Parts = require("./Parts")

local FightSound = {}

export type Name = "Railgun" | "Cannon" | "MachineGun" | "Hit"
-- One recording. `skip` is the silence at its start, in seconds of the recording. After `hold` seconds it dies away, and
-- `fade` is how long it takes to lose about two thirds of its loudness. Without them it plays to its end.
export type Layer = {
	-- The uploaded file. 0 stays silent.
	asset: number,
	volume: number,
	delay: number?,
	skip: number?,
	speed: number?,
	hold: number?,
	fade: number?,
}
export type Sound = {
	-- Shots go through these in turn, so that a fast gun doesn't repeat one recording. All layers of a take play together.
	takes: { { Layer } },
	-- From how far it is heard, in studs. For a gun that is as far as its Junk-Grade version shoots, so a pilot hears
	-- whatever can hit them.
	farthest: number,
	-- How many of them play at once. One more cuts off the oldest.
	most: number,
}

FightSound.list = {
	Railgun = { takes = { { { asset = 0, volume = 0.37 } } }, farthest = 3500, most = 4 },
	-- Free recordings in the Creator Store, all by ProSoundEffects.
	Cannon = {
		takes = {
			{
				-- Galil Assault Rifle 2, an octave down: the crack
				{ asset = 9114551147, volume = 0.36, skip = 0.001, speed = 0.5, hold = 0.06, fade = 0.06 },
				-- Dirt Explosion 2: the blast
				{ asset = 9114086964, volume = 0.31, skip = 0.009, speed = 0.7, hold = 0.18, fade = 0.2 },
				-- Explosion Soft Crack 1: a huge drum
				{ asset = 9114362943, volume = 0.64, skip = 0.006, speed = 0.75, hold = 0.35, fade = 0.3 },
				-- Thruster Blast 2: the thump
				{ asset = 9120006282, volume = 0.61, skip = 0.048, speed = 0.85, hold = 0.3, fade = 0.3 },
				-- Thunder Lightning 1: the echo
				{ asset = 9120020146, volume = 0.3, delay = 0.1, skip = 0.655, speed = 0.9, hold = 0.6, fade = 0.5 },
				-- Steel Door 6: the breech shuts
				{ asset = 9119630452, volume = 0.1, delay = 0.55, skip = 0.1, speed = 0.8, hold = 0.15, fade = 0.15 },
			},
		},
		farthest = 2000,
		most = 4,
	},
	MachineGun = {
		takes = {
			{ { asset = 0, volume = 0.19 } },
			{ { asset = 0, volume = 0.19 } },
			{ { asset = 0, volume = 0.19 } },
			{ { asset = 0, volume = 0.19 } },
		},
		farthest = 1200,
		most = 12,
	},
	Hit = { takes = { { { asset = 0, volume = 0.41 } } }, farthest = 1000, most = 8 },
} :: { [Name]: Sound }

-- The least time between two hits on one mech, in seconds, so that four machine guns don't become one long rattle.
FightSound.HIT_GAP = 0.08
-- A hit as hard as a Junk-Grade cannon's plays at full volume. The quietest and the loudest hit, next to that one.
local FULL_HIT, QUIETEST, LOUDEST = 120, 0.25, 1.25

-- The sound of a gun's shot, or nil for a type of gun that has none yet.
function FightSound.of(id: string): Name?
	local job = Parts.jobs[id]
	return if job == "Railgun" or job == "Cannon" or job == "MachineGun" then job else nil
end

-- How loud a hit of `damage` is.
function FightSound.hit(damage: number): number
	return math.clamp(math.sqrt(damage / FULL_HIT), QUIETEST, LOUDEST)
end

-- Whether a hit of `damage` is heard on a mech whose last one was `since` seconds ago. A harder one always is.
function FightSound.isHeard(damage: number, since: number, last: number): boolean
	return since >= FightSound.HIT_GAP or damage > last
end

return FightSound
