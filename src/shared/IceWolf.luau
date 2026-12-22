--!strict
-- How the ice wolf on the second Forbidden blink moves, and the colors of its effect. Justin approved the look on 2026-12-22 and
-- asked for "minimal movement", so it only breathes, looks around and sways its tail (docs/references/ice-wolf).
-- `src/client/IceWolf.luau` plays this, and models/parts/ForbiddenBlink2.py builds the model. Everything is in studs from the
-- middle of the part, in seconds and in radians. The front of the part is -Z.
local EffectColor = require("./EffectColor")

local IceWolf = {}

IceWolf.ID = "ForbiddenBlink2"

-- Every color of the effect. The ice has its own in the model, where players can paint it.
IceWolf.COLORS = {
	-- The core that glows through the cracks, and the eyes.
	core = { 255, 10, 90 },
	-- Cold air that sinks from the ring, and the wolf's breath.
	air = { 234, 246, 255 },
	snow = { 200, 232, 255 },
	-- The light behind the wolf, from the other side of the ring.
	gate = { 143, 208, 255 },
}

local painted: { [number]: { [string]: { number } } } = {}

-- The colors of the effect on a part whose owner picked this palette number for its effects, or the usual ones.
function IceWolf.colors(paint: unknown): { [string]: { number } }
	local picked = EffectColor.of(paint)
	if not picked or type(paint) ~= "number" then
		return IceWolf.COLORS
	end
	local made = painted[paint]
	if not made then
		made = {}
		for name, color in IceWolf.COLORS :: { [string]: { number } } do
			made[name] = EffectColor.tint(color, picked)
		end
		painted[paint] = made
	end
	return made
end

-- Everything starts over after this long, with three breaths in it.
IceWolf.SECONDS = 8
IceWolf.BREATHS = 3

export type Bone = { at: { number }, on: string? }
-- Where each bone is, and which one carries it. The same places are in models/parts/ForbiddenBlink2.json.
IceWolf.bones = {
	Body = { at = { 0, 0.29, 0 } },
	Tail = { at = { 0, 0.45, 2.88 }, on = "Body" },
	Neck = { at = { 0, 2.04, -2.47 }, on = "Body" },
	Head = { at = { 0, 3.36, -4.15 }, on = "Neck" },
	Jaw = { at = { 0, 2.89, -4.16 }, on = "Head" },
	-- The blizzard in the ring, and the small ice that floats around the part.
	Gate = { at = { 0, -0.03, 0 } },
	Drift = { at = { 0, -0.03, 0 } },
} :: { [string]: Bone }
-- Between its teeth, where its breath comes out.
IceWolf.MOUTH = { 0, 2.6, -6.3 }

local function wave(now: number, turns: number, ahead: number): number
	return math.sin(now / IceWolf.SECONDS * turns * 2 * math.pi + ahead)
end

-- How full of air it is, from -1 to 1.
function IceWolf.breath(now: number): number
	return wave(now, IceWolf.BREATHS, 0)
end

-- Whether it breathes out now, so that the cold shows.
function IceWolf.isOut(now: number): boolean
	return IceWolf.breath(now) < -0.35
end

-- How brightly the core glows, around 1.
function IceWolf.glow(now: number): number
	return 0.86 + 0.14 * IceWolf.breath(now)
end

-- How far a bone lifts, and how far it turns around x, y and z, seen from the bone that carries it.
function IceWolf.move(name: string, now: number): (number, number, number, number)
	local breath, look = IceWolf.breath(now), 0.3 * wave(now, 1, -0.5)
	if name == "Body" then
		return 0.05 * breath, -0.012 * breath, 0, 0
	elseif name == "Tail" then
		return 0, -0.1 * wave(now, 2, 0), 0.28 * wave(now, 2, 1), 0
	elseif name == "Neck" then
		return 0, -0.025 * breath, 0.4 * look, 0
	elseif name == "Head" then
		return 0, -0.04 * wave(now, 2, 0), 0.75 * look, -0.1 * wave(now, 2, 1)
	elseif name == "Jaw" then
		return 0, -0.16 - 0.04 * breath, 0, 0
	elseif name == "Gate" then
		return 0, 0, 0, now / IceWolf.SECONDS * 2 * math.pi
	elseif name == "Drift" then
		return 0.12 * wave(now, 1, 0), 0, now / IceWolf.SECONDS * 2 * math.pi, 0
	end
	return 0, 0, 0, 0
end

return IceWolf
