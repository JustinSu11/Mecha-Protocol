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
	moon = TEST .. "moon.png",
	cracks = TEST .. "moon-cracks.png",
	core = TEST .. "moon-core.png",
	chunks1 = TEST .. "moon-chunks1.png",
	chunks2 = TEST .. "moon-chunks2.png",
	chunks3 = TEST .. "moon-chunks3.png",
	chunks4 = TEST .. "moon-chunks4.png",
	speed = TEST .. "speed.png",
	burst = TEST .. "burst.png",
	slash = TEST .. "slash.png",
	shock = TEST .. "shock.png",
	beam = TEST .. "beam.png",
	star = TEST .. "stars4.png",
	meteor = TEST .. "meteor.png",
}

return {
	Action = action,
	High = sky("high"),
	Night = sky("night"),
	Dawn = sky("dawn"),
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
