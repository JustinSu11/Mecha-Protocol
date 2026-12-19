-- The grey boxes of the arena remake: 12 modules, 3 plazas, the belt pieces and 4 landmarks. Sizes are in studs.
-- A module is 800 square with its middle at (0, 0). Its outer 70 studs stay empty, as the design doc asks.
-- `lune run greybox` builds and checks them.

export type Piece = {
	kind: "box" | "ramp" | "over",
	x: number,
	z: number,
	w: number, -- along its own X
	d: number, -- along its own Z. A ramp rises toward its own +Z
	h: number,
	rot: number, -- radians around Y
	y0: number, -- its underside
}
export type Module = { name: string, class: string, pad: { x: number, z: number }, pieces: { Piece } }

local function box(x: number, z: number, w: number, d: number, h: number, turn: number?, y0: number?): Piece
	return { kind = "box", x = x, z = z, w = w, d = d, h = h, rot = math.rad(turn or 0), y0 = y0 or 0 }
end

local function ramp(x: number, z: number, w: number, d: number, h: number, turn: number?, y0: number?): Piece
	return { kind = "ramp", x = x, z = z, w = w, d = d, h = h, rot = math.rad(turn or 0), y0 = y0 or 0 }
end

-- Something overhead that a mech walks under: `y0` is its underside.
local function over(x: number, z: number, w: number, d: number, y0: number, h: number, turn: number?): Piece
	return { kind = "over", x = x, z = z, w = w, d = d, h = h, rot = math.rad(turn or 0), y0 = y0 }
end

-- A bank a mech can walk over: two ramps back to back. `w` is its length, `run` the depth of each side.
local function bank(x: number, z: number, w: number, h: number, turn: number, run: number): { Piece }
	local angle = math.rad(turn)
	local dx, dz = math.sin(angle) * run / 2, math.cos(angle) * run / 2
	return { ramp(x - dx, z - dz, w, run, h, turn), ramp(x + dx, z + dz, w, run, h, turn + 180) }
end

-- Takes pieces and banks, and returns them as one list.
local function list(...: Piece | { Piece }): { Piece }
	local pieces: { Piece } = {}
	for _, item in { ... } do
		if (item :: any).kind then
			table.insert(pieces, item :: Piece)
		else
			for _, piece in item :: { Piece } do
				table.insert(pieces, piece)
			end
		end
	end
	return pieces
end

local Kit = {}

-- Class says what a module does to the view: Tall is a landmark seen from across the yard, Maze is cover that hides
-- a mech at close range, Low leaves the view open.
Kit.modules = {
	{
		-- High ground with two ways up, and a peak nobody can stand on.
		name = "ScrapHeap",
		class = "Tall",
		pad = { x = -230, z = -230 },
		pieces = list(
			box(115, 115, 430, 430, 120),
			box(195, 195, 270, 270, 120, 0, 120),
			box(275, 275, 110, 110, 120, 0, 240),
			ramp(-180, -20, 160, 160, 120, 90),
			ramp(200, -180, 180, 160, 120, 0),
			ramp(-20, 180, 150, 160, 120, 0, 120),
			box(-20, 295, 160, 70, 120, 0, 120),
			box(-290, 120, 60, 150, 45)
		),
	},
	{
		-- Overhead cover: a mech walks under the beams, around the load the crane dropped.
		name = "Crane",
		class = "Tall",
		pad = { x = 0, z = 230 },
		pieces = list(
			box(-170, -160, 70, 70, 380),
			box(170, -160, 70, 70, 380),
			box(-170, 80, 70, 70, 380),
			box(170, 80, 70, 70, 380),
			over(0, -160, 410, 70, 330, 50),
			over(0, 80, 410, 70, 330, 50),
			over(0, -40, 90, 310, 300, 40),
			box(0, -40, 170, 170, 130),
			box(-275, -20, 90, 260, 130),
			box(265, -245, 90, 150, 180),
			box(240, 200, 50, 200, 45)
		),
	},
	{
		-- A wrecked robot on its back: broken cover with gaps to shoot through.
		name = "FallenGiant",
		class = "Tall",
		pad = { x = -230, z = 235 },
		pieces = list(
			box(30, 0, 190, 420, 190, 25),
			box(140, 240, 120, 120, 250, 25),
			box(-170, 10, 60, 200, 130, -35),
			box(215, -150, 60, 200, 130, 70),
			box(-150, -255, 65, 120, 120, 40),
			box(-20, -255, 65, 110, 120, 15)
		),
	},
	{
		-- A ruined building: a room with three doors and a chimney that shows from anywhere.
		name = "Smelter",
		class = "Tall",
		pad = { x = 40, z = 40 },
		pieces = list(
			box(-170, 20, 40, 420, 260),
			box(-167, 210, 45, 40, 260),
			box(127, 210, 205, 40, 260),
			box(210, -97, 40, 185, 260),
			box(210, 197, 40, 65, 260),
			box(-82, -170, 215, 40, 260),
			box(212, -170, 35, 40, 260),
			over(-60, 210, 170, 40, 160, 100),
			over(210, 80, 40, 170, 160, 100),
			over(110, -170, 170, 40, 160, 100),
			box(-115, -115, 70, 70, 470),
			box(-285, -100, 50, 200, 45),
			box(-100, -285, 180, 50, 45)
		),
	},
	{
		-- Crushed blocks in staggered rows: tight corners for close weapons, no straight view through.
		name = "BlockMaze",
		class = "Maze",
		pad = { x = -230, z = 230 },
		pieces = list(
			box(-245, -275, 170, 110, 150),
			box(85, -275, 170, 110, 130),
			box(-85, 0, 170, 110, 280),
			box(245, 0, 170, 110, 140),
			box(85, 275, 170, 110, 160),
			box(-275, -137, 110, 165, 140),
			box(275, 137, 110, 165, 150)
		),
	},
	{
		name = "ContainerRows",
		class = "Maze",
		pad = { x = 230, z = -230 },
		pieces = list(
			box(-150, -240, 360, 90, 130),
			box(150, 0, 360, 90, 180),
			box(240, 0, 180, 90, 90, 0, 180),
			box(-100, 240, 460, 90, 130),
			box(-285, -120, 90, 150, 130),
			box(285, 120, 90, 150, 130),
			box(280, 250, 60, 60, 45)
		),
	},
	{
		-- Derailed train cars in a zigzag, one tipped up as a ramp against a car standing on end, cargo spilled beside.
		name = "TrainWreck",
		class = "Maze",
		pad = { x = -230, z = 40 },
		pieces = list(
			box(-190, -215, 90, 250, 130, 60),
			box(10, -80, 90, 250, 130, 30),
			box(150, 140, 90, 250, 130, 75),
			ramp(-60, 265, 110, 200, 120, -90),
			box(-190, 265, 90, 90, 250),
			box(210, -150, 70, 70, 45, 20),
			box(275, -50, 60, 60, 45),
			box(160, -260, 80, 60, 45, 45)
		),
	},
	{
		-- A bucket-wheel digger beside its spoil: a thin, very tall wheel and a boom to walk under.
		name = "BucketWheel",
		class = "Tall",
		pad = { x = -200, z = 200 },
		pieces = list(
			box(80, -40, 50, 380, 380),
			box(80, -40, 220, 90, 180),
			box(235, -40, 110, 140, 150),
			over(-130, -40, 280, 60, 190, 50),
			box(180, 240, 200, 50, 45),
			bank(-150, -230, 260, 100, 0, 100)
		),
	},
	{
		-- Long, low cover with a few tanks to hide behind.
		name = "PipeField",
		class = "Low",
		pad = { x = -40, z = 225 },
		pieces = list(
			box(0, -240, 560, 50, 45),
			box(-240, 40, 50, 330, 45, 12),
			box(215, 170, 150, 150, 160),
			box(-80, -60, 130, 130, 150, 45),
			box(150, -90, 230, 100, 125)
		),
	},
	{
		-- Low ground inside a rim a mech can walk over, with one gap: risky to enter, easy to shoot into from the rim.
		name = "Crater",
		class = "Low",
		pad = { x = 0, z = 0 },
		pieces = list(
			bank(0, 230, 190, 90, 0, 90),
			bank(163, 163, 190, 90, 45, 90),
			bank(230, 0, 190, 90, 90, 90),
			bank(163, -163, 190, 90, 135, 90),
			bank(0, -230, 190, 90, 180, 90),
			bank(-163, -163, 190, 90, 225, 90),
			bank(-163, 163, 190, 90, 315, 90),
			box(-285, -285, 60, 60, 300)
		),
	},
	{
		-- Little cover: good for ramming and long-range weapons.
		name = "OpenFlats",
		class = "Low",
		pad = { x = 0, z = 0 },
		pieces = list(
			box(-220, 170, 200, 70, 50, 30),
			box(200, -210, 100, 100, 140, 15),
			box(225, 190, 160, 60, 45, -40),
			box(-210, -190, 70, 180, 45, 70)
		),
	},
	{
		-- Rolling banks a mech walks over: they hide whoever is behind the next one.
		name = "Dunes",
		class = "Low",
		pad = { x = 215, z = -225 },
		pieces = list(
			bank(-90, -150, 340, 90, 20, 95),
			bank(60, 60, 400, 110, -15, 115),
			bank(-60, 225, 360, 80, 5, 85),
			box(-265, 50, 80, 100, 140, 20)
		),
	},
} :: { Module }

-- Plazas are the 400-stud squares between the slots. They never change, so lifts always find level ground there.
Kit.plazas = {
	{ name = "Wall", pieces = list(box(0, 135, 260, 80, 150)) },
	{ name = "Post", pieces = list(box(0, 120, 130, 130, 190, 45), box(-120, -150, 120, 50, 45)) },
	{ name = "Hulk", pieces = list(box(20, 130, 240, 90, 170, 12), box(140, -140, 50, 110, 45)) },
}

-- The fixed belt: salvage piles to hide behind, banks to walk over and low scrap.
Kit.belt = {
	list(box(0, 0, 170, 130, 150, 20)),
	list(box(0, 0, 130, 200, 180, -30)),
	list(bank(0, 0, 300, 70, 0, 80)),
	list(box(-40, 0, 60, 180, 45, 15), box(70, 30, 90, 90, 130)),
}

-- Four landmarks near the wall, each with its own outline, so the view tells a pilot where they are in any roll.
Kit.landmarks = {
	{ name = "Stack", pieces = list(box(0, 0, 140, 140, 650), box(0, 0, 220, 220, 120)) },
	{
		name = "Arch",
		pieces = list(box(-170, 0, 100, 100, 450), box(170, 0, 100, 100, 450), over(0, 0, 440, 100, 450, 70)),
	},
	{ name = "Slab", pieces = list(box(0, 0, 110, 420, 520, 35)) },
	{ name = "Mast", pieces = list(box(0, 0, 80, 80, 700), over(0, 0, 420, 60, 520, 50), box(0, 0, 200, 200, 130)) },
}

return Kit
