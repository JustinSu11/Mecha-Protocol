--!strict
-- The painted pictures of the crate film.
-- These are test files that only exist in Studio on the PC that films. Before the film ships, uploaded asset ids replace them.
local TEST = "rbxasset://crate-film/"

export type Sky = { Bk: string, Dn: string, Ft: string, Lf: string, Rt: string, Up: string }

local function sky(name: string): Sky
	return {
		Bk = `{TEST}{name}-Bk.png`,
		Dn = `{TEST}{name}-Dn.png`,
		Ft = `{TEST}{name}-Ft.png`,
		Lf = `{TEST}{name}-Lf.png`,
		Rt = `{TEST}{name}-Rt.png`,
		Up = `{TEST}{name}-Up.png`,
	}
end

-- For the film in which the mech uses its new part.
local action: { [string]: string } = {
	speed = TEST .. "speed.png",
	burst = TEST .. "burst.png",
	slash = TEST .. "slash.png",
	shock = TEST .. "shock.png",
	beam = TEST .. "beam.png",
	star = TEST .. "stars4.png",
}

-- The pieces of the moon, by the names in `MoonBreak`, such as `p01-rock`.
local function mesh(name: string): string
	return `{TEST}{name}.mesh`
end

return {
	Action = action,
	mesh = mesh,
	moonCrust = TEST .. "moon-crust.png",
	moonRock = TEST .. "moon-rock-hot.png",
	-- Moments of simulated fire and dust: four sheets of 4 by 4, one of 4 by 4, and two of 8 by 8.
	fireball = {
		TEST .. "fireball-1.png",
		TEST .. "fireball-2.png",
		TEST .. "fireball-3.png",
		TEST .. "fireball-4.png",
	},
	puff = TEST .. "puff.png",
	dusts = TEST .. "dusts.png",
	High = sky("high"),
	Night = sky("night"),
	Dawn = sky("dawn"),
	-- Three clouds, each at four moments, in 2 by 2.
	clouds = { TEST .. "cloud-1.png", TEST .. "cloud-2.png", TEST .. "cloud-3.png" },
	burn = TEST .. "burn.png",
	shield = TEST .. "shield.png",
	gap = TEST .. "gap.png",
	broken = TEST .. "broken.png",
	dust = TEST .. "dust.png",
	cone = TEST .. "cone.png",
	glow = TEST .. "glow.png",
	flare = TEST .. "flare.png",
	streak = TEST .. "streak.png",
	ring = TEST .. "ring.png",
	rays = TEST .. "rays.png",
	blast1 = TEST .. "blast1.png",
	blast2 = TEST .. "blast2.png",
	heat = TEST .. "heat.png",
}
