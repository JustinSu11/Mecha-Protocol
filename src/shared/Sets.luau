--!strict
-- The named sets that the parts of grades 7 to 12 belong to. Justin decided on 2026-12-22 that parts of one set have the same
-- effect and different sets have different ones, and picked named sets, several in each grade. Which part belongs where, the
-- names, the colors and the movement are Claude's choices. docs/references/effects/sets.md shows them as a table.
-- `Auras.luau` puts the effect on the parts.
local Designs = require("./Designs")
local Parts = require("./Parts")

local Sets = {}

-- One layer of particles, in studs and seconds, as big as it is on a leg. `rise` is studs a second upward and `fall` how much
-- it is pulled down. `tall` above 0 makes thin upright shapes, up to 3. `spin` is degrees a second.
export type Move = {
	puff: "Fire" | "Smoke" | "Spark",
	rate: number,
	lasts: number,
	from: number,
	to: number,
	rise: number,
	fall: number,
	shine: number,
	clear: number,
	tall: number?,
	spin: number?,
}
export type Set = {
	name: string,
	grade: number,
	-- What kinds of parts it has, one of each. Second and third designs name their set in `Designs.luau` instead.
	kinds: { string },
	color: { number },
	spark: { number },
	body: Move,
	streak: Move,
	bits: Move,
	-- How many seconds go by between two flares, for a set that doesn't burn all the time.
	beat: number?,
}

-- stylua: ignore start
Sets.list = {
	{
		-- Molten orange flames and falling sparks.
		name = "Elephant Guard",
		grade = 7,
		kinds = { "QuadLeg", "Leg", "Arm", "MachineGun", "Cannon", "RamPlate", "Thruster" },
		color = { 255, 120, 45 },
		spark = { 255, 205, 130 },
		body = { puff = "Fire", rate = 18, lasts = 0.9, from = 4.5, to = 1, rise = 16, fall = 0, shine = 0.9, clear = 0.35 },
		streak = { puff = "Fire", rate = 7, lasts = 0.6, from = 2, to = 0.3, rise = 30, fall = 0, shine = 1, clear = 0.3 },
		bits = { puff = "Spark", rate = 7, lasts = 1.4, from = 0.7, to = 0, rise = 13, fall = 20, shine = 1, clear = 0 },
	},
	{
		-- Dark red fire that drips like hot wax.
		name = "Blood Throne",
		grade = 7,
		kinds = { "Cpu", "Frame", "Railgun", "Missile", "Mortar", "Beam", "Wheel" },
		color = { 224, 32, 46 },
		spark = { 255, 176, 160 },
		body = { puff = "Fire", rate = 13, lasts = 0.7, from = 5, to = 1, rise = 10, fall = 0, shine = 0.9, clear = 0.35 },
		streak = { puff = "Fire", rate = 4, lasts = 0.8, from = 1.4, to = 0.6, rise = 0, fall = 46, shine = 1, clear = 0.2, tall = 1 },
		bits = { puff = "Spark", rate = 6, lasts = 1.2, from = 1, to = 0.4, rise = 2, fall = 40, shine = 1, clear = 0 },
	},
	{
		-- Pink-red flames that sway like torn cloth in the wind.
		name = "Red Banner",
		grade = 7,
		kinds = { "HoverPad", "SpiderLeg", "Launcher", "Scattergun", "ArchSpiderLeg", "BallJoint", "Shield" },
		color = { 255, 79, 160 },
		spark = { 255, 208, 228 },
		body = { puff = "Fire", rate = 11, lasts = 1.1, from = 4.6, to = 2.4, rise = 14, fall = 0, shine = 0.9, clear = 0.35, tall = 0.4, spin = 25 },
		streak = { puff = "Fire", rate = 4, lasts = 0.8, from = 2, to = 0.8, rise = 26, fall = 0, shine = 1, clear = 0.3, tall = 0.8, spin = 40 },
		bits = { puff = "Spark", rate = 5, lasts = 1.8, from = 0.8, to = 0.1, rise = 8, fall = 0, shine = 1, clear = 0, spin = 180 },
	},
	{
		-- Slow indigo flames and smoke with amber sparks blinking in it.
		name = "Night Raid",
		grade = 7,
		kinds = { "Blink", "Emp", "SkateLeg", "ReverseLeg", "Seeker", "HoverStabilizer", "Blade" },
		color = { 90, 92, 255 },
		spark = { 255, 192, 64 },
		body = { puff = "Fire", rate = 8, lasts = 1.3, from = 4.5, to = 1, rise = 7, fall = 0, shine = 0.5, clear = 0.4 },
		streak = { puff = "Smoke", rate = 4, lasts = 0.7, from = 2, to = 4, rise = 26, fall = 0, shine = 0.7, clear = 0.5 },
		bits = { puff = "Spark", rate = 6, lasts = 0.5, from = 1.5, to = 0, rise = 0, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- Green embers and black feathers of smoke.
		name = "Beastmaster",
		grade = 7,
		kinds = { "Drone", "Flak", "Fist", "Hinge", "Tail", "RepairBeam", "Track" },
		color = { 125, 220, 60 },
		spark = { 226, 255, 176 },
		body = { puff = "Fire", rate = 10, lasts = 1, from = 4, to = 0.8, rise = 11, fall = 0, shine = 0.8, clear = 0.4 },
		streak = { puff = "Smoke", rate = 4, lasts = 1.2, from = 2.4, to = 1, rise = 16, fall = 0, shine = 0, clear = 0.3, tall = 1.8, spin = 90 },
		bits = { puff = "Spark", rate = 7, lasts = 1.6, from = 0.7, to = 0, rise = 9, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- Teal crystal dust and slowly circling pebbles.
		name = "Living Mountain",
		grade = 8,
		kinds = { "QuadLeg", "Railgun", "RepairBeam", "Shield", "ArchSpiderLeg", "Blade", "ReverseLeg" },
		color = { 60, 220, 190 },
		spark = { 190, 255, 240 },
		body = { puff = "Fire", rate = 11, lasts = 1.4, from = 5, to = 1.5, rise = 7, fall = 0, shine = 0.8, clear = 0.45 },
		streak = { puff = "Fire", rate = 3, lasts = 1, from = 1.6, to = 0.3, rise = 18, fall = 0, shine = 1, clear = 0.35 },
		bits = { puff = "Spark", rate = 6, lasts = 2.4, from = 0.8, to = 0.2, rise = 3, fall = 0, shine = 1, clear = 0, spin = 120 },
	},
	{
		-- Blue fire that flickers in bursts, with lightning jumping through it.
		name = "Thunderhead",
		grade = 8,
		kinds = { "Drone", "Emp", "MachineGun", "Missile", "Flak", "HoverPad", "Mortar" },
		color = { 74, 141, 255 },
		spark = { 230, 242, 255 },
		body = { puff = "Fire", rate = 12, lasts = 0.4, from = 5, to = 1, rise = 9, fall = 0, shine = 0.6, clear = 0.35 },
		streak = { puff = "Fire", rate = 7, lasts = 0.18, from = 5, to = 1, rise = 10, fall = 0, shine = 1, clear = 0.1, tall = 2.4 },
		bits = { puff = "Spark", rate = 7, lasts = 0.4, from = 1.3, to = 0, rise = 0, fall = 0, shine = 1, clear = 0 },
		beat = 0.9,
	},
	{
		-- Lava drops, black smoke and heat.
		name = "Volcano",
		grade = 8,
		kinds = { "Thruster", "Launcher", "Cannon", "Wheel", "Scattergun", "SpiderLeg", "HoverStabilizer" },
		color = { 255, 90, 30 },
		spark = { 255, 192, 96 },
		body = { puff = "Fire", rate = 15, lasts = 0.6, from = 5.5, to = 1, rise = 20, fall = 0, shine = 0.9, clear = 0.3 },
		streak = { puff = "Fire", rate = 5, lasts = 0.9, from = 1.8, to = 0.8, rise = 24, fall = 58, shine = 1, clear = 0.2 },
		bits = { puff = "Spark", rate = 7, lasts = 1.3, from = 1, to = 0.2, rise = 20, fall = 44, shine = 1, clear = 0 },
	},
	{
		-- Slow golden light and bronze sparks.
		name = "Titan",
		grade = 8,
		kinds = { "Arm", "Leg", "Cpu", "Fist", "Hinge", "Frame", "Beam" },
		color = { 240, 185, 60 },
		spark = { 255, 240, 180 },
		body = { puff = "Fire", rate = 7, lasts = 1.9, from = 5, to = 3, rise = 4, fall = 0, shine = 0.8, clear = 0.5 },
		streak = { puff = "Fire", rate = 3, lasts = 1.4, from = 2, to = 0.4, rise = 12, fall = 0, shine = 1, clear = 0.4, tall = 1 },
		bits = { puff = "Spark", rate = 5, lasts = 2, from = 1.1, to = 0.2, rise = 5, fall = 14, shine = 1, clear = 0 },
	},
	{
		-- Cold blue flames that barely rise, over white fog that sinks, with snow.
		name = "Glacier",
		grade = 8,
		kinds = { "Tail", "Track", "RamPlate", "SkateLeg", "Blink", "BallJoint", "Seeker" },
		color = { 110, 165, 235 },
		spark = { 255, 255, 255 },
		body = { puff = "Fire", rate = 7, lasts = 1.8, from = 4.5, to = 2, rise = 2, fall = 0, shine = 0.4, clear = 0.45 },
		streak = { puff = "Smoke", rate = 4, lasts = 1.2, from = 2, to = 5, rise = 1, fall = 16, shine = 0.5, clear = 0.5 },
		bits = { puff = "Spark", rate = 5, lasts = 2, from = 0.7, to = 0.4, rise = 0, fall = 9, shine = 1, clear = 0, spin = 60 },
	},
	{
		-- Lava arcs spitting out of the seams.
		name = "Faultline",
		grade = 9,
		kinds = { "QuadLeg", "Frame", "Beam", "Blade", "SkateLeg", "Hinge", "BallJoint" },
		color = { 255, 50, 14 },
		spark = { 255, 180, 70 },
		body = { puff = "Fire", rate = 24, lasts = 0.6, from = 5.5, to = 1, rise = 22, fall = 0, shine = 0.9, clear = 0.3 },
		streak = { puff = "Fire", rate = 6, lasts = 0.4, from = 2.2, to = 0.3, rise = 42, fall = 0, shine = 1, clear = 0.25 },
		bits = { puff = "Spark", rate = 10, lasts = 1.1, from = 1, to = 0.2, rise = 26, fall = 60, shine = 1, clear = 0 },
	},
	{
		-- Ocher fire in bursts, with dust and stones jumping off the ground.
		name = "Earthquake",
		grade = 9,
		kinds = { "Leg", "ReverseLeg", "Fist", "Tail", "RamPlate", "Track", "ArchSpiderLeg" },
		color = { 200, 150, 60 },
		spark = { 240, 220, 170 },
		body = { puff = "Fire", rate = 10, lasts = 0.8, from = 4.5, to = 1, rise = 12, fall = 0, shine = 0.5, clear = 0.35 },
		streak = { puff = "Smoke", rate = 5, lasts = 0.7, from = 1.6, to = 3, rise = 30, fall = 30, shine = 0.2, clear = 0.4 },
		bits = { puff = "Smoke", rate = 9, lasts = 1, from = 1.3, to = 1.2, rise = 30, fall = 62, shine = 0, clear = 0, spin = 300 },
		beat = 1.4,
	},
	{
		-- Rain and wind whipping around in a circle.
		name = "Hurricane",
		grade = 9,
		kinds = { "Railgun", "HoverPad", "HoverStabilizer", "Shield", "Scattergun", "Mortar", "Blink" },
		color = { 95, 230, 255 },
		spark = { 225, 250, 255 },
		body = { puff = "Fire", rate = 18, lasts = 0.45, from = 5.5, to = 1.1, rise = 25, fall = 0, shine = 0.9, clear = 0.35, spin = 360 },
		streak = { puff = "Fire", rate = 8, lasts = 0.25, from = 2.5, to = 0.3, rise = 56, fall = 0, shine = 1, clear = 0.2, tall = 2 },
		bits = { puff = "Spark", rate = 11, lasts = 1, from = 1, to = 0.3, rise = 30, fall = 52, shine = 1, clear = 0 },
	},
	{
		-- Pink and yellow fire twisting like a tornado.
		name = "Firestorm",
		grade = 9,
		kinds = { "MachineGun", "Launcher", "RepairBeam", "Emp", "Flak", "Thruster", "Wheel" },
		color = { 255, 70, 120 },
		spark = { 255, 230, 80 },
		body = { puff = "Fire", rate = 18, lasts = 0.7, from = 5, to = 2, rise = 26, fall = 0, shine = 0.9, clear = 0.3, spin = 420 },
		streak = { puff = "Fire", rate = 7, lasts = 0.5, from = 2.4, to = 0.4, rise = 44, fall = 0, shine = 1, clear = 0.25, spin = 420 },
		bits = { puff = "Spark", rate = 9, lasts = 1, from = 0.9, to = 0, rise = 24, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- Sick yellow-green flames that twist, with gas and buzzing specks.
		name = "Doomsday",
		grade = 9,
		kinds = { "SpiderLeg", "Seeker", "Cpu", "Missile", "Drone", "Cannon", "Arm" },
		color = { 180, 220, 40 },
		spark = { 240, 255, 150 },
		body = { puff = "Fire", rate = 9, lasts = 1.2, from = 4.8, to = 1.5, rise = 9, fall = 0, shine = 0.5, clear = 0.4, spin = 30 },
		streak = { puff = "Smoke", rate = 4, lasts = 1, from = 2, to = 5, rise = 18, fall = 0, shine = 0.6, clear = 0.5 },
		bits = { puff = "Spark", rate = 12, lasts = 0.5, from = 0.8, to = 0.5, rise = 2, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- Pale ice-blue flames, slow and tall, and ice needles hanging still.
		name = "Ice Age",
		grade = 10,
		kinds = { "QuadLeg", "Emp", "RepairBeam", "HoverStabilizer", "Cpu", "Blink", "Track" },
		color = { 140, 215, 255 },
		spark = { 240, 250, 255 },
		body = { puff = "Fire", rate = 16, lasts = 1.4, from = 7, to = 2, rise = 8, fall = 0, shine = 0.3, clear = 0.35 },
		streak = { puff = "Fire", rate = 14, lasts = 1, from = 4, to = 0.6, rise = 24, fall = 0, shine = 1, clear = 0.4 },
		bits = { puff = "Spark", rate = 14, lasts = 2.2, from = 0.8, to = 0.3, rise = 0, fall = 0, shine = 1, clear = 0, tall = 2 },
	},
	{
		-- White-hot streaks and burning rocks.
		name = "Meteor",
		grade = 10,
		kinds = { "Tail", "RamPlate", "Thruster", "Wheel", "Fist", "Cannon", "BallJoint" },
		color = { 255, 210, 170 },
		spark = { 255, 140, 60 },
		body = { puff = "Fire", rate = 28, lasts = 0.7, from = 7, to = 1, rise = 30, fall = 0, shine = 1, clear = 0.25 },
		streak = { puff = "Fire", rate = 14, lasts = 0.5, from = 3, to = 0.3, rise = 56, fall = 0, shine = 1, clear = 0.15, tall = 2 },
		bits = { puff = "Smoke", rate = 12, lasts = 1.5, from = 1.6, to = 1.2, rise = 22, fall = 40, shine = 0.6, clear = 0, spin = 260 },
	},
	{
		-- Honey amber light with bone dust.
		name = "Fossil",
		grade = 10,
		kinds = { "Frame", "SkateLeg", "Leg", "ReverseLeg", "Hinge", "Shield", "Scattergun" },
		color = { 210, 130, 20 },
		spark = { 255, 230, 170 },
		body = { puff = "Fire", rate = 14, lasts = 1.8, from = 6, to = 3, rise = 4, fall = 0, shine = 0.8, clear = 0.45 },
		streak = { puff = "Fire", rate = 8, lasts = 1.4, from = 2.4, to = 0.5, rise = 12, fall = 0, shine = 1, clear = 0.4 },
		bits = { puff = "Smoke", rate = 14, lasts = 2.2, from = 0.9, to = 0.6, rise = 2, fall = 8, shine = 0.4, clear = 0.1, spin = 40 },
	},
	{
		-- Low flames of dying embers, with grey ash falling around them.
		name = "Ashfall",
		grade = 10,
		kinds = { "Launcher", "MachineGun", "HoverPad", "Mortar", "Flak", "Railgun", "Drone" },
		color = { 255, 145, 95 },
		spark = { 170, 162, 155 },
		body = { puff = "Fire", rate = 14, lasts = 1.5, from = 5.5, to = 1.5, rise = 5, fall = 0, shine = 0.4, clear = 0.4 },
		streak = { puff = "Fire", rate = 9, lasts = 0.8, from = 2.8, to = 0.4, rise = 18, fall = 0, shine = 1, clear = 0.3 },
		bits = { puff = "Smoke", rate = 14, lasts = 2.6, from = 1, to = 0.7, rise = 0, fall = 8, shine = 0.2, clear = 0.05, spin = 70 },
	},
	{
		-- Tall ghost-green flames with a dark trail.
		name = "Reaper",
		grade = 10,
		kinds = { "Arm", "Blade", "Seeker", "SpiderLeg", "Missile", "Beam", "ArchSpiderLeg" },
		color = { 70, 230, 120 },
		spark = { 210, 255, 215 },
		body = { puff = "Fire", rate = 15, lasts = 1.5, from = 5.5, to = 1, rise = 13, fall = 0, shine = 0.6, clear = 0.4, tall = 1 },
		streak = { puff = "Fire", rate = 9, lasts = 1.1, from = 3, to = 0.5, rise = 28, fall = 0, shine = 1, clear = 0.35, tall = 1.6 },
		bits = { puff = "Spark", rate = 10, lasts = 2, from = 0.8, to = 0, rise = 5, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- Blue flame with gold sparks.
		name = "Heaven's Gate",
		grade = 11,
		kinds = { "QuadLeg", "Railgun", "Shield", "Beam", "Hinge", "Mortar", "HoverPad" },
		color = { 80, 190, 255 },
		spark = { 255, 215, 120 },
		body = { puff = "Fire", rate = 26, lasts = 1, from = 7, to = 1.5, rise = 24, fall = 0, shine = 0.9, clear = 0.3 },
		streak = { puff = "Fire", rate = 10, lasts = 0.8, from = 3, to = 0.4, rise = 44, fall = 0, shine = 1, clear = 0.25 },
		bits = { puff = "Spark", rate = 14, lasts = 1.8, from = 1, to = 0, rise = 14, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- White feathers of light that drift down.
		name = "Seraph",
		grade = 11,
		kinds = { "SpiderLeg", "Missile", "Drone", "ReverseLeg", "Thruster", "Frame", "Tail" },
		color = { 255, 240, 210 },
		spark = { 255, 255, 255 },
		body = { puff = "Fire", rate = 16, lasts = 1.7, from = 5, to = 2, rise = 6, fall = 0, shine = 0.9, clear = 0.5 },
		streak = { puff = "Fire", rate = 9, lasts = 1, from = 2.4, to = 0.5, rise = 30, fall = 0, shine = 1, clear = 0.35, tall = 1.4 },
		bits = { puff = "Fire", rate = 12, lasts = 2.6, from = 2, to = 1.4, rise = 0, fall = 5, shine = 1, clear = 0.1, tall = 1.6, spin = 50 },
	},
	{
		-- Golden rays that swell and shrink.
		name = "Sunrise",
		grade = 11,
		kinds = { "Launcher", "Wheel", "BallJoint", "Blink", "Flak", "Cpu", "ArchSpiderLeg" },
		color = { 255, 200, 0 },
		spark = { 255, 245, 180 },
		body = { puff = "Fire", rate = 18, lasts = 1.4, from = 8, to = 5, rise = 5, fall = 0, shine = 1, clear = 0.5 },
		streak = { puff = "Fire", rate = 12, lasts = 0.7, from = 5, to = 1, rise = 30, fall = 0, shine = 1, clear = 0.3, tall = 2.6 },
		bits = { puff = "Spark", rate = 13, lasts = 1.8, from = 1.2, to = 0, rise = 7, fall = 0, shine = 1, clear = 0 },
		beat = 2.4,
	},
	{
		-- White-gold lightning striking down.
		name = "Final Judgment",
		grade = 11,
		kinds = { "Blade", "RamPlate", "Cannon", "Fist", "Scattergun", "HoverStabilizer", "SkateLeg" },
		color = { 255, 240, 80 },
		spark = { 255, 255, 255 },
		body = { puff = "Fire", rate = 24, lasts = 0.9, from = 5.5, to = 1.5, rise = 14, fall = 0, shine = 1, clear = 0.4 },
		streak = { puff = "Fire", rate = 14, lasts = 0.16, from = 9, to = 2, rise = 0, fall = 60, shine = 1, clear = 0.05, tall = 2.8 },
		bits = { puff = "Spark", rate = 15, lasts = 0.9, from = 1.4, to = 0, rise = 0, fall = 60, shine = 1, clear = 0 },
		beat = 0.8,
	},
	{
		-- Soft mint light and threads of incense.
		name = "Pilgrim",
		grade = 11,
		kinds = { "Leg", "Track", "MachineGun", "Arm", "RepairBeam", "Emp", "Seeker" },
		color = { 90, 240, 200 },
		spark = { 255, 230, 190 },
		body = { puff = "Fire", rate = 13, lasts = 2.2, from = 5, to = 1.4, rise = 20, fall = 0, shine = 0.9, clear = 0.4, tall = 0.8 },
		streak = { puff = "Fire", rate = 8, lasts = 1.8, from = 1.6, to = 0.5, rise = 30, fall = 0, shine = 1, clear = 0.3, tall = 3 },
		bits = { puff = "Spark", rate = 11, lasts = 2.6, from = 1.3, to = 0.6, rise = 4, fall = 0, shine = 1, clear = 0 },
	},
	{
		-- Violet light pulled inward around pure black.
		name = "Event Horizon",
		grade = 12,
		kinds = { "Railgun", "Frame", "HoverPad", "ArchSpiderLeg", "Launcher", "ReverseLeg", "BallJoint" },
		color = { 175, 120, 255 },
		spark = { 230, 210, 255 },
		body = { puff = "Fire", rate = 20, lasts = 1, from = 7, to = 0.3, rise = 8, fall = 14, shine = 0.8, clear = 0.35, spin = 200 },
		streak = { puff = "Fire", rate = 10, lasts = 0.7, from = 2.5, to = 0.1, rise = -30, fall = 0, shine = 1, clear = 0.3, tall = 1.6 },
		bits = { puff = "Spark", rate = 14, lasts = 1.8, from = 1.4, to = 0, rise = 0, fall = 18, shine = 1, clear = 0 },
	},
	{
		-- Pale green ghost fire and black smoke.
		name = "Nightmare",
		grade = 12,
		kinds = { "QuadLeg", "Drone", "RepairBeam", "MachineGun", "SpiderLeg", "Tail", "HoverStabilizer" },
		color = { 160, 240, 110 },
		spark = { 240, 255, 225 },
		body = { puff = "Fire", rate = 26, lasts = 0.9, from = 6, to = 1, rise = 20, fall = 0, shine = 0.5, clear = 0.35 },
		streak = { puff = "Fire", rate = 9, lasts = 0.6, from = 2.4, to = 0.2, rise = 50, fall = 0, shine = 1, clear = 0.3 },
		bits = { puff = "Smoke", rate = 12, lasts = 2.2, from = 1, to = 0.7, rise = 6, fall = 2, shine = 0.5, clear = 0.1 },
	},
	{
		-- Charred red fire with a blue-white core.
		name = "World's End",
		grade = 12,
		kinds = { "Cannon", "RamPlate", "Track", "Mortar", "Thruster", "Flak", "Beam" },
		color = { 170, 30, 20 },
		spark = { 140, 190, 255 },
		body = { puff = "Fire", rate = 28, lasts = 0.7, from = 8, to = 2, rise = 26, fall = 0, shine = 0.9, clear = 0.25 },
		streak = { puff = "Fire", rate = 12, lasts = 0.4, from = 4, to = 0.5, rise = 48, fall = 0, shine = 1, clear = 0.1 },
		bits = { puff = "Smoke", rate = 14, lasts = 1.6, from = 1.4, to = 0.8, rise = 26, fall = 44, shine = 0, clear = 0, spin = 200 },
	},
	{
		-- Crimson light that ticks out and flares again.
		name = "Zero Hour",
		grade = 12,
		kinds = { "Wheel", "Hinge", "Seeker", "Scattergun", "Missile", "Fist", "Emp" },
		color = { 255, 10, 90 },
		spark = { 255, 180, 180 },
		body = { puff = "Fire", rate = 28, lasts = 0.8, from = 7, to = 4, rise = 6, fall = 0, shine = 1, clear = 0.35 },
		streak = { puff = "Fire", rate = 12, lasts = 0.5, from = 3, to = 0.4, rise = 34, fall = 0, shine = 1, clear = 0.2 },
		bits = { puff = "Spark", rate = 16, lasts = 1.2, from = 1.6, to = 0, rise = 0, fall = 0, shine = 1, clear = 0 },
		beat = 1,
	},
	{
		-- Magenta and cyan copies that glitch in and out.
		name = "Forbidden Knowledge",
		grade = 12,
		kinds = { "Blade", "Blink", "Cpu", "Arm", "SkateLeg", "Shield", "Leg" },
		color = { 255, 70, 230 },
		spark = { 120, 255, 230 },
		body = { puff = "Fire", rate = 40, lasts = 0.4, from = 7, to = 7, rise = 0, fall = 0, shine = 0.9, clear = 0.4 },
		streak = { puff = "Fire", rate = 20, lasts = 0.3, from = 5, to = 5, rise = 0, fall = 0, shine = 1, clear = 0.2, tall = -1.6 },
		bits = { puff = "Spark", rate = 30, lasts = 0.5, from = 2, to = 2, rise = 0, fall = 0, shine = 1, clear = 0 },
		beat = 0.7,
	},
} :: { Set }
-- stylua: ignore end

-- The set of each part, by its ID.
Sets.of = {} :: { [string]: Set }
for _, set in Sets.list do
	for id, part in Parts.list do
		local isFirst = Parts.first[id] == id
		if isFirst and part.grade == set.grade and table.find(set.kinds, Parts.jobs[id]) then
			Sets.of[id] = set
		end
	end
end
for first, more in Designs.list do
	for index, design in more do
		for _, set in Sets.list do
			if set.name == design.set then
				Sets.of[Parts.designs[first][index + 1]] = set
			end
		end
	end
end

return Sets
