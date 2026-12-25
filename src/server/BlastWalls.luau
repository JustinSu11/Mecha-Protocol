--!strict
-- Walls that come out of the ground around each lift before its lid opens, and sink again a few seconds after everyone
-- is up. With 32 mechs at once most lifts have a rival in sight, and nobody should get shot before they stand.
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local Plan = require(script.Parent.BlastWallPlan)

local BlastWalls = {}

-- The client knows them by this name, inside the lift's model.
local NAME = "BlastWalls"
-- Seconds the walls stay after the lifts are up, and seconds they take to sink.
local HOLD = 3
local SINK = 1.5
-- How thick a wall is when it has its full size.
local THICK = 10

-- The four walls hang on one anchored root, so the server only moves one part for each lift. `up` is where the root ends.
export type Ring = { model: Model, root: BasePart, up: CFrame, rise: number }

-- The map's wall: its pivot is the middle of its top edge, its front is -Z. Older maps don't have one.
local function template(): Model?
	local kit = ServerStorage:FindFirstChild("ScrapyardKit")
	local wall = kit and kit:FindFirstChild("BlastWall")
	return if wall and wall:IsA("Model") then wall else nil
end

-- Builds the walls around a lift, still under the ground. `ground` is the middle of the ground it stands on, `half` is
-- half its size, and `tallest` is the height of the tallest mech on it. Returns nothing on a map without walls.
function BlastWalls.build(lift: Model, ground: CFrame, half: Vector3, tallest: number): Ring?
	local wall = template()
	if not wall then
		return nil
	end
	local full = wall:GetExtentsSize()
	local thick = THICK * half.X * 2 / full.X
	local model = Instance.new("Model")
	model.Name = NAME
	local root: BasePart = Instance.new("Part")
	root.Name = "Root"
	root.Size = Vector3.one
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide, root.CanQuery, root.CanTouch = false, false, false
	root.CFrame = CFrame.identity
	root.Parent = model
	model.PrimaryPart = root
	local tall = math.huge
	for _, side in Plan.sides(half.X, half.Z, thick) do
		local copy = wall:Clone()
		local scale = side.long / full.X
		copy:ScaleTo(copy:GetScale() * scale)
		copy:PivotTo(CFrame.new(side.x, 0, side.z) * CFrame.Angles(0, side.turn, 0))
		tall = math.min(tall, full.Y * scale)
		for _, item in copy:GetDescendants() do
			if item:IsA("BasePart") then
				local weld = Instance.new("Weld")
				weld.Part0, weld.Part1 = root, item
				weld.C0 = item.CFrame
				weld.Parent = item
				item.Massless = true
				item.Anchored = false
			end
		end
		copy.Parent = model
	end
	local rise = Plan.rise(tallest, tall)
	local ring: Ring = { model = model, root = root, up = ground * CFrame.new(0, rise, 0), rise = rise }
	BlastWalls.move(ring, 0)
	model.Parent = lift
	return ring
end

-- `out` goes from 0, under the ground, to 1.
function BlastWalls.move(ring: Ring, out: number)
	-- A little deeper than the ground, so no edge shows.
	ring.root.CFrame = ring.up * CFrame.new(0, (ring.rise + 3) * (out - 1), 0)
end

-- Sinks all walls together, and takes them away. Doesn't wait for it.
function BlastWalls.drop(rings: { Ring })
	task.delay(HOLD, function()
		local elapsed = 0
		repeat
			elapsed += RunService.Heartbeat:Wait()
			local t = math.min(1, elapsed / SINK)
			for _, ring in rings do
				BlastWalls.move(ring, 1 - t * t * (3 - 2 * t))
			end
		until elapsed >= SINK
		BlastWalls.clear(rings)
	end)
end

function BlastWalls.clear(rings: { Ring })
	for _, ring in rings do
		ring.model:Destroy()
	end
end

return BlastWalls
