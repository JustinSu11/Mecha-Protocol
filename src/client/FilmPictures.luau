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

return {
	High = sky("high"),
	Night = sky("night"),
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
