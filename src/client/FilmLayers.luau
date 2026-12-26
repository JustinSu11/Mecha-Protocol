--!strict
-- The layers of pictures of a crate film, taken out of the approved film with the same camera: in front of the 3D on
-- the screen, or behind it on a wall. Also what lies over everything: dark corners, a flash and bars at the sides.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FilmTracks = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("FilmTracks"))
local FilmKit = require(script.Parent:WaitForChild("FilmKit"))
local FilmNumber = require(script.Parent:WaitForChild("FilmNumber"))
local KingpinShots = require(script.Parent:WaitForChild("KingpinShots"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local FilmLayers = {}

type Sheets = {
	plate: FilmKit.Plate,
	-- By the number of the sheet, only those that are in the game now.
	labels: { [number]: ImageLabel },
	-- The picture that showed last, and when that was.
	last: number,
	at: number,
	-- Brings this sheet into the game.
	bring: (number: number) -> (),
}

export type Layers = {
	load: (number: number) -> (),
	-- Whether all pictures that this shot shows soon are on the screen. Only counts while it shows.
	isLoaded: (shot: KingpinShots.Shot) -> boolean,
	-- `tracks` say how things move over the screen: `eye` for those in front, and `far` for those on the wall and in the sky.
	draw: (shot: KingpinShots.Shot, seconds: number, camera: Camera, tracks: FilmTracks.Shot) -> (),
	-- How dark the corners are, and the color and strength of the flash.
	cover: (corners: number, color: Color3, flash: number) -> (),
	-- How wide each bar at the side is, for a screen in the units that offsets use.
	side: (screen: Vector2) -> number,
}

local CENTER = UDim2.fromScale(0.5, 0.5)
-- How far behind the camera's target the wall stands, in studs.
local WALL_FAR = 400
-- A wall that has just come into the world stays black for a tenth of a second. So it comes this many seconds before its
-- shot, while the picture on the screen covers everything.
local WALL_EARLY = 0.2

-- A hundred sheets that come into the game or leave it in one frame stop the film for a moment. So only so many do in each.
local PER_FRAME = 2
-- All of them together would fill 1.7 GB of memory. So each comes this many seconds before the film shows it, and goes a bit after.
local AHEAD, AFTER = 1.5, 0.2

-- The pictures show this much more than the screen, so there is something at the edges when they move along.
local ROOM = 1.12

-- How a picture has to lie now: its middle, in heights of the screen from the screen's middle, its size and its turn.
export type Lie = { x: number, y: number, size: number, turn: number }

-- There are 12 to 60 pictures a second, and the camera moves in between. So each one moves along with what it shows, or smoke
-- and fire would tremble against the crate. `made` and `now` are moments of the track: when the picture was made, and this one. Its
-- columns add up how far things have moved over the screen, how much they have grown and how far the camera has rolled.
function FilmLayers.follow(track: FilmTracks.Track, made: number, now: number): Lie
	local function since(column: number): number
		return FilmTracks.at(track, now, column) - FilmTracks.at(track, made, column)
	end
	-- Never so small or so far off that the screen shows an edge of the picture. A picture that is turned has to be larger
	-- to reach the corners of the screen: this wide and high.
	local turn = since(3)
	local cos, sin = math.cos(turn), math.abs(math.sin(turn))
	local wide, high = FilmKit.SHAPE * cos + sin, cos + FilmKit.SHAPE * sin
	local size = math.max(math.exp(since(2)), wide / (ROOM * FilmKit.SHAPE), high / ROOM)
	-- How far it can move along its own sides then.
	local spareX, spareY = (ROOM * FilmKit.SHAPE * size - wide) / 2, (ROOM * size - high) / 2
	local x, y = since(0), since(1)
	local own = math.sin(turn)
	local along = math.clamp(x * cos + y * own, -spareX, spareX)
	local across = math.clamp(y * cos - x * own, -spareY, spareY)
	return {
		x = along * cos - across * own,
		y = across * cos + along * own,
		size = size,
		turn = turn,
	}
end

-- The number of the picture that shows at this second, from 0 on, or -1 if there is none.
local function cellAt(plate: FilmKit.Plate, seconds: number): number
	if seconds < plate.t[1] - 1e-4 then
		return -1
	end
	local low, high = 1, #plate.t
	while low < high do
		local middle = (low + high + 1) // 2
		if plate.t[middle] <= seconds then
			low = middle
		else
			high = middle - 1
		end
	end
	return if low == #plate.t and seconds > plate.t[low] + plate.step + 0.02 then -1 else low - 1
end

-- The first and the last sheet of a run that have to be in memory at this second. The first number is the larger one if none has to.
function FilmLayers.window(plate: FilmKit.Plate, seconds: number): (number, number)
	local per = plate.cols * plate.rows
	local first, last = 1, math.ceil(#plate.t / per)
	while first < last and seconds > plate.t[first * per + 1] + AFTER do
		first += 1
	end
	while last > 0 and seconds < plate.t[(last - 1) * per + 1] - AHEAD do
		last -= 1
	end
	return first, last
end

-- Which of a shot's runs in front show, and how much of each, from 0 to 1: the last one that has started. Two at once are a flash
-- of light. Only one that `comes` over the run before it shows with that one, until it covers it. The names are in the order of
-- their time, and what is far off always shows.
function FilmLayers.shares(
	names: { string },
	plates: { [string]: FilmKit.Plate },
	seconds: number
): { [string]: number }
	local shares: { [string]: number } = {}
	local last: string? = nil
	for _, name in names do
		local plate = plates[name]
		if plate.far then
			shares[name] = 1
		elseif cellAt(plate, seconds) >= 0 then
			local share = if plate.comes then FilmKit.ease((seconds - plate.t[1]) / plate.comes) else 1
			if last and share == 1 then
				shares[last] = nil
			end
			shares[name] = share
			last = name
		end
	end
	return shares
end

-- How long this picture shows, in seconds.
local function long(plate: FilmKit.Plate, cell: number): number
	return (plate.t[cell + 2] or plate.t[cell + 1] + plate.step) - plate.t[cell + 1]
end

-- The picture that shows at this second, after the one that showed `before`. Where a run has as many pictures a second as the
-- screen draws, each frame shows the next one. By the clock alone, a frame that comes a little early shows the same one again, and
-- the frame after it leaves one out, so what flies would tremble.
function FilmLayers.next(plate: FilmKit.Plate, seconds: number, last: number, before: number): number
	local cell = cellAt(plate, seconds)
	if cell < 0 or last < 0 then
		return cell
	end
	local time = long(plate, cell)
	local passed = (seconds - before) / time
	local wanted = last + math.round(passed)
	if passed < 0.6 or wanted >= #plate.t or math.abs(long(plate, wanted) - time) > 1e-3 then
		return cell
	end
	return if math.abs(seconds - plate.t[wanted + 1] - time / 2) < 0.8 * time then wanted else cell
end

-- Two pictures that cover everything flow into each other, so nobody sees that there are only 15 a second: the one of this
-- moment, and how far the next one has come over it, from 0 to 1. Each is on its own at the middle of its time.
function FilmLayers.blend(plate: FilmKit.Plate, seconds: number): (number, number)
	local half = plate.step / 2
	local cell = cellAt(plate, seconds)
	if cell < 0 then
		return -1, 0
	end
	if seconds < plate.t[cell + 1] + half then
		cell -= 1
	end
	if cell < 0 then
		return 0, 0
	end
	local share = FilmKit.clamp((seconds - plate.t[cell + 1] - half) / plate.step)
	return cell, if cell + 1 < #plate.t then share else 0
end

-- Shows this picture on its sheet, or none for -1, and returns how it lies. `lie` says how a picture that was made at a second
-- has to lie now, and `place` turns heights of the screen into a size or a place.
local function flip(
	sheets: Sheets,
	cell: number,
	lie: (made: number) -> Lie,
	place: (x: number, y: number) -> UDim2
): Lie
	local plate = sheets.plate
	local now: Lie = if cell >= 0
		then lie(plate.t[cell + 1] + long(plate, cell) / 2)
		else { x = 0, y = 0, size = 1, turn = 0 }
	local size = place(FilmKit.SHAPE * ROOM * now.size, ROOM * now.size)
	local per = plate.cols * plate.rows
	for i, label in sheets.labels do
		local mine = cell >= 0 and cell // per + 1 == i
		-- A sheet that waits is one dot in the corner, so it stays loaded.
		label.Size = if mine then size else UDim2.fromOffset(1, 1)
		label.AnchorPoint = if mine then Vector2.new(0.5, 0.5) else Vector2.zero
		label.Position = if mine then CENTER + place(now.x, now.y) else UDim2.fromScale(0, 0)
		label.Rotation = if mine then math.deg(now.turn) else 0
		if mine then
			local own = cell % per
			label.ImageRectOffset = Vector2.new(own % plate.cols * plate.px + 2, own // plate.cols * plate.py + 2)
		end
	end
	return now
end

function FilmLayers.new(stage: FilmKit.Stage): Layers
	local kit = stage.kit
	local gui = kit.gui
	local front: { [string]: Sheets } = {}
	local back: { [string]: Sheets } = {}
	local early: { [string]: Sheets } = {}
	-- The same sheets as in `back` once more, for the picture that comes next.
	local over: { [string]: Sheets } = {}
	-- Sheets that nobody needs any more.
	local gone: { ImageLabel } = {}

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

	local digits = FilmNumber.new(stage)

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
		for _, held in { front, early } do
			for _, sheets in held do
				for _, label in sheets.labels do
					label:Destroy()
				end
			end
		end
		for _, label in gone do
			label:Destroy()
		end
	end)

	local function open(name: string, parent: Instance, zIndex: number): Sheets
		local plate = kit.plates[name]
		local labels: { [number]: ImageLabel } = {}
		local function bring(number: number)
			local label = Instance.new("ImageLabel")
			label.BackgroundTransparency = 1
			label.Image = kit.picture(`{name}-{number}`)
			label.ImageRectSize = Vector2.new(plate.w, plate.h)
			label.ZIndex = zIndex
			label.Size = UDim2.fromOffset(1, 1)
			label.Parent = parent
			labels[number] = label
		end
		return { plate = plate, labels = labels, last = -1, at = 0, bring = bring }
	end
	-- Takes a sheet out of the picture. It leaves the game later.
	local function drop(sheets: Sheets, number: number)
		local label = sheets.labels[number]
		label.Visible = false
		table.insert(gone, label)
		sheets.labels[number] = nil
	end

	-- Brings the sheets that the film needs soon into the game, and takes those away that it has shown.
	local function tend(seconds: number)
		local left = PER_FRAME
		for _, held in { front, back, early, over } do
			for _, sheets in held do
				local first, last = FilmLayers.window(sheets.plate, seconds)
				local per = sheets.plate.cols * sheets.plate.rows
				for number = first, last do
					-- One that shows now can't wait.
					if
						not sheets.labels[number] and (left > 0 or sheets.plate.t[(number - 1) * per + 1] <= seconds)
					then
						sheets.bring(number)
						left -= 1
					end
				end
				for number in sheets.labels do
					if number < first or number > last then
						drop(sheets, number)
					end
				end
			end
		end
		while left > 0 and #gone > 0 do
			local label = table.remove(gone)
			if label then
				label:Destroy()
			end
			left -= 1
		end
	end

	-- Only the pictures of this shot and the next two can be in memory.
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
				local plate = kit.plates[name]
				front[name] = front[name] or open(name, gui, if plate.far then 1 elseif plate.comes then 3 else 2)
			end
			for _, name in shot.back or {} do
				wanted[name] = true
				back[name] = back[name] or open(name, wallFace, 1)
				over[name] = over[name] or open(name, wallFace, 2)
				-- The wall isn't in the world before its shot, and its pictures would load too late. So each is on the screen
				-- as a dot meanwhile.
				early[name] = early[name] or open(name, gui, 1)
			end
		end
		for _, held in { front, back, early, over } do
			for name, sheets in held do
				if not wanted[name] then
					for sheet in sheets.labels do
						drop(sheets, sheet)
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
		isLoaded = function(shot)
			for _, name in shot.front or {} do
				for _, label in front[name].labels do
					if not label.IsLoaded then
						return false
					end
				end
			end
			return true
		end,
		side = sideOf,
		draw = function(shot, seconds, camera, tracks)
			tend(seconds)
			local coming = KingpinShots.SHOTS[loaded + 1]
			local hasWall = shot.back ~= nil
				or (coming ~= nil and coming.back ~= nil and seconds > coming.at - WALL_EARLY)
			wall.Parent = if hasWall then stage.folder else nil
			local screen = TvScale.at(camera.ViewportSize)
			local high = screen.Y
			local width = math.ceil(sideOf(screen))
			for _, bar in bars do
				bar.Size = UDim2.new(0, width, 1, 0)
			end
			local x = (seconds - tracks.a) * tracks.rate
			local function lie(made: number): Lie
				return FilmLayers.follow(tracks.track.eye, (made - tracks.a) * tracks.rate, x)
			end
			local function lieFar(made: number): Lie
				return FilmLayers.follow(tracks.track.far, (made - tracks.a) * tracks.rate, x)
			end
			local function onScreen(wide: number, tall: number): UDim2
				return UDim2.fromOffset(wide * high, tall * high)
			end
			local function onWall(wide: number, tall: number): UDim2
				return UDim2.fromScale(wide / FilmKit.SHAPE, tall)
			end
			digits.hide()
			local shares = FilmLayers.shares(shot.front or {}, kit.plates, seconds)
			for name, sheets in front do
				local share = shares[name]
				local cell = if share then FilmLayers.next(sheets.plate, seconds, sheets.last, sheets.at) else -1
				sheets.last, sheets.at = cell, seconds
				local now = flip(sheets, cell, if sheets.plate.far then lieFar else lie, onScreen)
				for _, label in sheets.labels do
					label.ImageTransparency = 1 - (share or 1)
				end
				if cell >= 0 then
					digits.draw(name, sheets.plate.t[cell + 1] + long(sheets.plate, cell) / 2, now, onScreen)
				end
			end
			for name, sheets in back do
				local cell, share = -1, 0
				if shot.back and table.find(shot.back, name) then
					cell, share = FilmLayers.blend(sheets.plate, seconds)
				end
				flip(sheets, cell, lieFar, onWall)
				local coverer = over[name]
				flip(coverer, if share > 0 then cell + 1 else -1, lieFar, onWall)
				for _, label in coverer.labels do
					label.ImageTransparency = 1 - share
				end
			end
			if hasWall then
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
