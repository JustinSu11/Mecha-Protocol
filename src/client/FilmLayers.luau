--!strict
-- The layers of pictures of a crate film, taken out of the approved film with the same camera: in front of the 3D on
-- the screen, or behind it on a wall. Also what lies over everything: dark corners, a flash and bars at the sides.
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FilmLayers = {}

type Sheets = { plate: FilmKit.Plate, labels: { ImageLabel } }

export type Layers = {
	load: (number: number) -> (),
	draw: (shot: KingpinShots.Shot, seconds: number, camera: Camera) -> (),
	-- How dark the corners are, and the color and strength of the flash.
	cover: (corners: number, color: Color3, flash: number) -> (),
	-- How wide each bar at the side is, for a screen in the units that offsets use.
	side: (screen: Vector2) -> number,
}

local CENTER = UDim2.fromScale(0.5, 0.5)
-- How far behind the camera's target the wall stands, in studs.
local WALL_FAR = 400

-- Shows the picture of this moment on its sheet. `live` says the shot uses these sheets.
local function flip(sheets: Sheets, seconds: number, live: boolean, size: UDim2)
	local plate = sheets.plate
	local cell = -1
	if live and seconds >= plate.t[1] - plate.step then
		local low, high = 1, #plate.t
		while low < high do
			local middle = (low + high + 1) // 2
			if plate.t[middle] <= seconds then
				low = middle
			else
				high = middle - 1
			end
		end
		if not (low == #plate.t and seconds > plate.t[low] + plate.step + 0.02) then
			cell = low - 1
		end
	end
	local per = plate.cols * plate.rows
	for i, label in sheets.labels do
		local mine = cell >= 0 and cell // per + 1 == i
		-- A sheet that waits is one dot in the corner, so it stays loaded.
		label.Size = if mine then size else UDim2.fromOffset(1, 1)
		label.AnchorPoint = if mine then Vector2.new(0.5, 0.5) else Vector2.zero
		label.Position = if mine then CENTER else UDim2.fromScale(0, 0)
		if mine then
			local own = cell % per
			label.ImageRectOffset = Vector2.new(own % plate.cols * plate.px + 2, own // plate.cols * plate.py + 2)
		end
	end
end

function FilmLayers.new(stage: FilmKit.Stage): Layers
	local kit = stage.kit
	local gui = kit.gui
	local front: { [string]: Sheets } = {}
	local back: { [string]: Sheets } = {}

	-- The picture behind the gun: a wall that fills the view, far behind it.
	local wall = FilmKit.part()
	wall.Transparency = 1
	wall.CastShadow = false
	wall.Size = Vector3.new(1, 1, 0.2)
	table.insert(stage.undo, function()
		wall:Destroy()
	end)
	local wallFace = FilmKit.face(wall, Enum.NormalId.Back, 1020, 463)
	wallFace.MaxDistance = 1e6
	-- Black behind the picture, so that no sky shines through.
	local ground = Instance.new("Frame")
	ground.Size = UDim2.fromScale(1, 1)
	ground.BackgroundColor3 = Color3.new()
	ground.BorderSizePixel = 0
	ground.ZIndex = 0
	ground.Parent = wallFace

	-- Over everything.
	local corners = FilmKit.image(kit.picture("vignette"), gui)
	corners.ZIndex = 5
	local flash = Instance.new("Frame")
	flash.Size = UDim2.fromScale(1, 1)
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.ZIndex = 6
	flash.Parent = gui
	-- Bars beside the picture on a very wide screen.
	local bars: { Frame } = {}
	for side = 0, 1 do
		local bar = Instance.new("Frame")
		bar.AnchorPoint = Vector2.new(side, 0)
		bar.Position = UDim2.fromScale(side, 0)
		bar.Size = UDim2.fromScale(0, 1)
		bar.BackgroundColor3 = Color3.new()
		bar.BorderSizePixel = 0
		bar.ZIndex = 8
		bar.Parent = gui
		table.insert(bars, bar)
	end
	-- The gui stays with the caller, so what the film put in it goes one by one.
	table.insert(stage.undo, function()
		corners:Destroy()
		flash:Destroy()
		for _, bar in bars do
			bar:Destroy()
		end
		for _, sheets in front do
			for _, label in sheets.labels do
				label:Destroy()
			end
		end
	end)

	local function open(name: string, parent: Instance, zIndex: number): Sheets
		local plate = kit.plates[name]
		local labels: { ImageLabel } = {}
		for i = 1, math.ceil(#plate.t / (plate.cols * plate.rows)) do
			local label = Instance.new("ImageLabel")
			label.BackgroundTransparency = 1
			label.Image = kit.picture(`{name}-{i}`)
			label.ImageRectSize = Vector2.new(plate.w, plate.h)
			label.ZIndex = zIndex
			label.Size = UDim2.fromOffset(1, 1)
			label.Parent = parent
			labels[i] = label
		end
		return { plate = plate, labels = labels }
	end

	-- Only the pictures of this shot and the next two are in memory.
	local loaded = 0
	local function load(number: number)
		if loaded == number then
			return
		end
		loaded = number
		local wanted: { [string]: boolean } = {}
		for i = number, math.min(number + 2, #KingpinShots.SHOTS) do
			local shot = KingpinShots.SHOTS[i]
			for _, name in shot.front or {} do
				wanted[name] = true
				front[name] = front[name] or open(name, gui, 2)
			end
			for _, name in shot.back or {} do
				wanted[name] = true
				back[name] = back[name] or open(name, wallFace, 1)
			end
		end
		for _, held in { front, back } do
			for name, sheets in held do
				if not wanted[name] then
					for _, label in sheets.labels do
						label:Destroy()
					end
					held[name] = nil
				end
			end
		end
	end

	local function sideOf(screen: Vector2): number
		return math.max(0, (screen.X - screen.Y * FilmKit.SHAPE) / 2)
	end

	return {
		load = load,
		side = sideOf,
		draw = function(shot, seconds, camera)
			wall.Parent = if shot.back then stage.folder else nil
			local screen = TvScale.at(camera.ViewportSize)
			local high = screen.Y
			local width = math.ceil(sideOf(screen))
			for _, bar in bars do
				bar.Size = UDim2.new(0, width, 1, 0)
			end
			local size = UDim2.fromOffset(high * FilmKit.SHAPE, high)
			for name, sheets in front do
				flip(sheets, seconds, shot.front ~= nil and table.find(shot.front, name) ~= nil, size)
			end
			for name, sheets in back do
				flip(sheets, seconds, shot.back ~= nil and table.find(shot.back, name) ~= nil, UDim2.fromScale(1, 1))
			end
			if shot.back then
				local tall = 2 * WALL_FAR * math.tan(math.rad(camera.FieldOfView) / 2)
				wall.Size = Vector3.new(tall * FilmKit.SHAPE, tall, 0.2)
				wall.CFrame = camera.CFrame * CFrame.new(0, 0, -WALL_FAR)
				wallFace.Brightness = FilmKit.cardBrightness()
			end
		end,
		cover = function(dim, color, strength)
			corners.ImageTransparency = 1 - dim
			flash.BackgroundColor3 = color
			flash.BackgroundTransparency = 1 - strength
		end,
	}
end

return FilmLayers
