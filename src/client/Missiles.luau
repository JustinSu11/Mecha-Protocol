--!strict
-- Draws missiles in the air, on the same flight that the server works out for them.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Homing = require(Shared:WaitForChild("Homing"))

local Missiles = {}

type Missile = { body: PVInstance, flight: Homing.Flight, params: RaycastParams, gun: BasePart }

local SIZE = Vector3.new(2, 2, 7)
local COLOR = Color3.fromRGB(255, 190, 90)
-- How long the streak behind it lasts, in seconds.
local STREAK = 0.35

local missiles: { [Missile]: true } = {}
-- Hears where every missile hit something.
local listener: ((shot: Barrel.Shot) -> ())? = nil

-- The model of a missile is `GradeEffects.Parts.<part id>.Missile`, or else `GradeEffects.Missile`. Its front is its
-- nose. Until there is one, it is a plain glowing block with a streak.
local function newBody(gun: BasePart): PVInstance
	local folder = ReplicatedStorage:FindFirstChild("GradeEffects")
	local parts = folder and folder:FindFirstChild("Parts")
	local set = parts and parts:FindFirstChild(gun.Name)
	local model = (set and set:FindFirstChild("Missile")) or (folder and folder:FindFirstChild("Missile"))
	local copy = model and model:Clone()
	if copy and copy:IsA("PVInstance") then
		return copy
	end
	local body = Instance.new("Part")
	body.Name = "Missile"
	body.Anchored = true
	body.CanCollide = false
	body.CanTouch = false
	body.CanQuery = false
	body.CastShadow = false
	body.Material = Enum.Material.Neon
	body.Color = COLOR
	body.Size = SIZE
	local above, below = Instance.new("Attachment"), Instance.new("Attachment")
	above.Position, below.Position = Vector3.new(0, 1, 3.5), Vector3.new(0, -1, 3.5)
	above.Parent, below.Parent = body, body
	local streak = Instance.new("Trail")
	streak.Attachment0, streak.Attachment1 = above, below
	streak.Color = ColorSequence.new(COLOR)
	streak.Transparency = NumberSequence.new(0.2, 1)
	streak.WidthScale = NumberSequence.new(1, 0)
	streak.Lifetime = STREAK
	streak.FaceCamera = true
	streak.Parent = body
	return body
end

-- Calls `run` with a shot that ends where a missile hit something.
function Missiles.listen(run: (shot: Barrel.Shot) -> ())
	listener = run
end

function Missiles.show(gun: BasePart, shot: Barrel.Shot, range: number, speed: number)
	if (shot.to - shot.from).Magnitude < 1e-3 then
		return
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local mech = gun.Parent
	params.FilterDescendantsInstances = if mech then { mech } else {}
	local flight = Homing.launch(shot.from, shot.to, range, speed, shot.chases)
	local body = newBody(gun)
	body:PivotTo(CFrame.lookAlong(flight.at, flight.way))
	body.Parent = workspace
	local missile: Missile = { body = body, flight = flight, params = params, gun = gun }
	missiles[missile] = true
end

function Missiles.start()
	RunService.PreRender:Connect(function(seconds)
		for missile in table.clone(missiles) do
			local flight = missile.flight
			local from = flight.at
			local isOver, hit = Homing.step(flight, seconds, missile.params)
			if isOver then
				missiles[missile] = nil
				missile.body:Destroy()
				local hear = listener
				if hit and hear then
					hear({ gun = missile.gun, from = from, to = hit.Position })
				end
			else
				missile.body:PivotTo(CFrame.lookAlong(flight.at, flight.way))
			end
		end
	end)
end

return Missiles
