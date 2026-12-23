--!strict
-- What the calm showpieces share ("Showpieces" in docs/DESIGN.md). Each one has a module that says how it moves and what color
-- its effect has. `ShowpieceScenes` lists them, and `src/client/ShowpiecePlayer.luau` plays them. Everything is in studs from the
-- middle of the part, in seconds and in radians. The front of a part is -Z.
local EffectColor = require("./EffectColor")

local ShowpieceKit = {}

export type Colors = { [string]: { number } }
-- Where a bone is, and which one carries it.
export type Bone = { at: { number }, on: string? }
-- Something soft that comes out of a spot. `picture` is Puff or Dot, `clear` is how see-through it is at its thickest, and `to` is
-- the side of the part it flies to, the front unless it says otherwise. It is always on, or only while `isOut`. Only one with `light` is on for a light showpiece.
export type Air = {
	name: string,
	picture: string,
	color: string,
	clear: number,
	at: { number },
	on: string?,
	rate: number,
	lasts: { number },
	size: { number },
	speed: { number },
	spread: number,
	drag: number?,
	pull: { number }?,
	to: string?,
	-- It starts this far around the spot, on all sides, and falls in.
	falls: number?,
	shines: boolean?,
	-- It also covers what is behind it a little. Light that only adds up is gone in front of a bright sky.
	covers: boolean?,
	isOut: ((number) -> boolean)?,
	light: boolean?,
}
-- A band of light from one spot to another. It leaves the first one along `out` and gets to the second one along `into`, and both
-- say in studs how far their pull reaches. It is always on, or only while `isOut`. Roblox's own soft dot lies on it `dots` times and runs along it `runs` times a second,
-- and with one dot that stays it is a soft streak. `wide` and `clear` are for its start and its end, and `shines` says how much it
-- adds its light to what is behind it. Bands that follow each other look like one if their numbers match.
export type Band = {
	name: string,
	color: string,
	from: { number },
	to: { number },
	out: { number },
	into: { number },
	wide: { number },
	clear: { number },
	dots: number,
	runs: number,
	-- One clean line without the dots, such as lightning or a thin outline.
	solid: boolean?,
	bright: number,
	shines: number,
	on: string?,
	isOut: ((number) -> boolean)?,
	light: boolean?,
}
-- `beats` makes it follow the glow. With `to` it only shines toward that side of the part, in a cone
-- of `wide` degrees (150 without it). A lamp that shines on the mech right next
-- to it mirrors as a white spot there, however weak it is.
export type Lamp = {
	at: { number },
	color: string,
	reach: number,
	bright: number,
	beats: boolean?,
	to: string?,
	wide: number?,
}
-- A ring of soft light around a spot, with `streaks` of light that go around it `turns` times a second. Below zero, they turn the
-- way that most dust flies. Only one with `light` is on for a light showpiece.
export type Ring = {
	at: { number },
	-- How far it leans around x and z.
	lean: { number },
	color: string,
	radius: number,
	wide: number,
	streaks: number,
	turns: number,
	bright: number,
	clear: number,
	-- Lies in its own plane like a disc, instead of facing the camera.
	flat: boolean?,
	light: boolean?,
}
-- A soft line of light that fades from its start to its end. Its `streaks` run to its end, `speed` studs a second.
export type Line = {
	from: { number },
	to: { number },
	color: string,
	wide: number,
	bright: number,
	clear: { number },
	streaks: number,
	speed: number,
	-- How wide it is where it ends, if not the same.
	spreads: number?,
	-- Dot is a thin streak, and Puff is soft and wide.
	picture: string?,
	light: boolean?,
}
-- A flat model that lies on the ground under the part, from PartModels. It fades out up to `reach` studs below, and turns `spin`
-- radians a second. Its Glow has the color `core`.
export type Ground = { model: string, reach: number, spin: number, falls: string? }
-- Another model from PartModels that hangs on a bone, turned by `lean` around x, y and z. It wears the paint of the part.
export type Prop = { model: string, at: { number }, lean: { number }, on: string }
-- A ball of clear glass around a spot.
export type Glass = { at: { number }, radius: number, color: string, clear: number }
export type Scene = {
	ID: string,
	-- Everything starts over after this long.
	SECONDS: number,
	-- The colors on a part whose owner picked this palette number for its effects, or the usual ones.
	colors: (unknown) -> Colors,
	bones: { [string]: Bone },
	-- An attribute of the mech. While it is 0 in a fight, the scene is down, and whole again after.
	breaksWithout: string?,
	-- The channel that fades away while it goes down.
	fades: string?,
	-- How far a bone moves along x, y and z, and turns around them, seen from the bone that carries it. The last number says how
	-- far the scene is down, from 0 to 1.
	move: (string, number, number) -> (number, number, number, number, number, number),
	-- How brightly it glows, around 1.
	glow: (number, number) -> number,
	-- A color that the glowing meshes are multiplied by, so that the other color of their points goes dark, such as
	-- the two halves of a light bar.
	tint: ((number) -> { number })?,
	air: { Air },
	bands: { Band }?,
	lamps: { Lamp },
	rings: { Ring }?,
	lines: { Line }?,
	ground: Ground?,
	-- Every mech carries the whole model already, so no full one with bones goes over it. Such a scene costs much less.
	plain: boolean?,
	-- The meshes of a plain model that a bone moves, by name, such as `Body_Glow.LawA`.
	meshes: { [string]: string }?,
	-- The part of a leg that carries the effect, such as `Shin`. Without one, it hangs on the thigh.
	hangs: string?,
	props: { Prop }?,
	glass: Glass?,
	-- The model rolls, and the effect doesn't roll with it.
	rolls: boolean?,
	-- The color of a thruster's own flame, when it isn't orange. The big flame while the pilot boosts takes it too.
	burns: string?,
}

-- Gives the colors for a palette number. The same number always gives the same table.
function ShowpieceKit.colors(usual: Colors): (unknown) -> Colors
	local painted: { [number]: Colors } = {}
	return function(paint: unknown): Colors
		local picked = EffectColor.of(paint)
		if not picked or type(paint) ~= "number" then
			return usual
		end
		local made = painted[paint]
		if not made then
			made = {}
			for name, color in usual do
				made[name] = EffectColor.tint(color, picked)
			end
			painted[paint] = made
		end
		return made
	end
end

return ShowpieceKit
