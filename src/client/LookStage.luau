--!strict
-- Shows a mech look on the player's own mech in a window of the shop: standing as in a fight, arriving, or destroyed.
-- It uses the pieces and the motion of the real thing, so nobody buys something that looks different in a match.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local Drawing = require(Shared:WaitForChild("Drawing"))
local Looks = require(Shared:WaitForChild("Looks"))
local BlueprintShow = require(script.Parent:WaitForChild("BlueprintShow"))
local LookShows = require(script.Parent:WaitForChild("LookShows"))
local MechLooks = require(script.Parent:WaitForChild("MechLooks"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))

local LookStage = {}

export type Moment = "Fight" | "Arrival" | "Destroyed"
export type Stage = {
	-- Puts a build in the window that wears a look.
	show: (build: BuildRules.Build, look: Looks.Look) -> (),
	-- Empties the window until the next `show`.
	clear: () -> (),
	-- Starts one of the three moments.
	play: (moment: Moment) -> (),
	-- Call every frame while the window shows, with the seconds since the last one.
	step: (passed: number) -> (),
}

-- The arrival in seconds: the cage is up and the mech inside, it opens, it is gone, and it starts over. The same times as
-- in a match, but the cage grows out of the floor, because the window shows what is below it.
local CAGE_UP, CAGE_OPENS, CAGE_GONE, CAGE_AGAIN = 1.6, 3.1, 4.3, 6
-- How long the mech still stands there before it is destroyed.
local STANDS = 1
-- The pieces are made for a mech that is this wide with its legs, in studs, and how far from that they may be stretched.
local WIDE, LEAST, MOST = 110, 0.6, 1.5
-- How much room the arrival and the end need, in studs around a mech of that size.
local ROOM: { [Moment]: Vector3 } = {
	Arrival = Vector3.new(130, 90, 130),
	Destroyed = Vector3.new(110, 100, 110),
}
local BLOOMS = 30
-- Blueprint builds the mech into its lines from the feet up, until this many seconds after they are drawn.
local BUILT = 1.3
local MOST_LINES = Drawing.MOST + Drawing.MOST_PARTS
-- A still picture of each moment, for players who asked for less motion.
local STILL: { [Moment]: number } = { Fight = 0, Arrival = 2.5, Destroyed = STANDS + 1.9 }

function LookStage.create(view: ViewportFrame): Stage
	local mech, scene = Instance.new("Folder"), Instance.new("Folder")
	mech.Name, scene.Name = "Mech", "Scene"
	-- The camera follows this box, so it doesn't jump when the mech is gone or a flower flies off.
	local box = Instance.new("Part")
	box.Anchored, box.Transparency = true, 1
	local middle, size = Vector3.zero, Vector3.one
	local pieces: Instance? = nil
	-- What the mech wears, and its blocks with how high the middle of each one is.
	local worn: { MechLooks.Item } = {}
	local blocks: { { block: Instance, height: number } } = {}
	local moment: Moment = "Fight"
	local now = 0
	local move: ((now: number) -> ())? = nil

	local function setMech(isThere: boolean)
		local home = if isThere then view else nil
		if mech.Parent ~= home then
			mech.Parent = home
		end
	end
	local function add(parts: { BasePart })
		for _, part in parts do
			part.Parent = scene
		end
	end

	-- Only the blocks up to a height are there.
	local function setBuilt(height: number)
		for _, entry in blocks do
			local home = if entry.height <= height then mech else nil
			if entry.block.Parent ~= home then
				entry.block.Parent = home
			end
		end
	end

	local function drawnArrival(from: Instance, ground: CFrame)
		local parts, lasts, step = BlueprintShow.arrival(from, worn, ground, CFrame.identity, MOST_LINES)
		add(parts)
		move = function(time: number)
			local at = time % CAGE_AGAIN
			scene.Parent = if at < lasts then view else nil
			step(math.min(at, lasts))
			local built = math.clamp((at - BlueprintShow.DRAWN) / BUILT, 0, 1)
			setBuilt(if built <= 0 then -math.huge else ground.Y + size.Y * built)
		end
	end

	local function scrapped(from: Instance, ground: CFrame)
		-- Readable from where the camera starts.
		local page = ground * CFrame.Angles(0, PartPreview.TURN, 0)
		local parts, lasts, step = BlueprintShow.scrapped(from, worn, page, CFrame.identity, MOST_LINES)
		add(parts)
		move = function(time: number)
			local at = time % (STANDS + lasts + STANDS) - STANDS
			setMech(at < 0)
			scene.Parent = if at < 0 or at > lasts then nil else view
			step(math.clamp(at, 0, lasts))
		end
	end

	local function arrival(from: Instance, ground: CFrame, scale: number)
		local made, cage = from:FindFirstChild("Cage"), LookShows.copy(from, "Cage")
		if not made or not made:IsA("BasePart") or not cage then
			return
		end
		add({ cage })
		move = function(time: number)
			local at = time % CAGE_AGAIN
			local up = LookShows.ease(0, CAGE_UP, at) * (1 - LookShows.ease(CAGE_OPENS, CAGE_GONE, at))
			cage.Transparency = if up <= 0 then 1 else 0
			LookShows.put(cage, made, ground, Vector3.new(scale, math.max(up, 0.01) * scale, scale))
			setMech(at >= CAGE_UP)
		end
	end

	local function destroyed(from: Instance, ground: CFrame, scale: number)
		local blooms, bloomsLast, moveBlooms = LookShows.flowers(from, middle, scale, BLOOMS)
		local tree, _, moveTree = LookShows.tree(from, ground, scale)
		add(blooms)
		add(tree)
		move = function(time: number)
			local at = time % (STANDS + LookShows.TREE_STANDS) - STANDS
			setMech(at < 0)
			scene.Parent = if at < 0 then nil else view
			if at >= 0 then
				moveBlooms(math.min(at, bloomsLast))
				moveTree(at)
			end
		end
	end

	local function play(wanted: Moment)
		moment, now, move = wanted, 0, nil
		scene:ClearAllChildren()
		scene.Parent = view
		setMech(true)
		setBuilt(math.huge)
		local scale = math.clamp(math.max(size.X, size.Z) / WIDE, LEAST, MOST)
		local floor = middle - Vector3.yAxis * size.Y / 2
		local room = ROOM[wanted]
		box.Size = if room then (room * scale):Max(size) else size
		box.Position = floor + Vector3.yAxis * box.Size.Y / 2
		if pieces and pieces.Name == "Blueprint" then
			if wanted == "Arrival" then
				drawnArrival(pieces, CFrame.new(floor))
			elseif wanted == "Destroyed" then
				scrapped(pieces, CFrame.new(floor))
			end
		elseif pieces and wanted == "Arrival" then
			arrival(pieces, CFrame.new(floor), scale)
		elseif pieces and wanted == "Destroyed" then
			destroyed(pieces, CFrame.new(floor), scale)
		end
		if move and GuiService.ReducedMotionEnabled then
			move(STILL[wanted])
			move = nil
		end
	end

	return {
		show = function(build, look)
			setBuilt(math.huge)
			mech:ClearAllChildren()
			worn, blocks = {}, {}
			-- The window destroys what it showed last, and this is needed again.
			box.Parent = nil
			PartPreview.clear(view)
			PartPreview.build(view, look.id, Looks.painted(build, look))
			local model = view:FindFirstChildOfClass("Model")
			if not model then
				return
			end
			local frame, extents = model:GetBoundingBox()
			middle, size = frame.Position, extents
			for _, block in model:GetChildren() do
				block.Parent = mech
				if block:IsA("BasePart") then
					table.insert(blocks, { block = block, height = block.CFrame.Y })
				end
			end
			box.Parent = model
			pieces = MechLooks.pieces(look.id)
			if pieces then
				worn = MechLooks.dress(mech, pieces, UserInputService.PreferredInput ~= Enum.PreferredInput.Touch)
			end
			play(moment)
			PartPreview.aim(view, PartPreview.TURN)
		end,
		clear = function()
			mech:ClearAllChildren()
			scene:ClearAllChildren()
			worn, blocks, pieces, move = {}, {}, nil, nil
			box.Parent = nil
			PartPreview.clear(view)
		end,
		play = play,
		step = function(passed)
			now += passed
			if move then
				move(now)
			end
		end,
	}
end

return LookStage
