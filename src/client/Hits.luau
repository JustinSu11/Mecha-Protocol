--!strict
-- Shows where every shot ends: sparks for a small one, a blast for a heavy one, a burst with a ring as wide as its
-- damage for a shell, and a black cloud for flak in the air. A gun whose grade has an effect of its own in
-- `ReplicatedStorage.GradeEffects` keeps that one.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Barrel = require(Shared:WaitForChild("Barrel"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local Vfx = require(Shared:WaitForChild("Vfx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local Missiles = require(script.Parent:WaitForChild("Missiles"))
local Shells = require(script.Parent:WaitForChild("Shells"))

local Hits = {}

-- How far around the end of a shot its surface is looked for, in studs.
local NEAR = 5

-- Whether `GradeEffects` shows this gun's hits on a surface.
local function hasOwn(id: string, grade: number): boolean
	local folder = ReplicatedStorage:FindFirstChild("GradeEffects")
	local parts = folder and folder:FindFirstChild("Parts")
	local set = parts and parts:FindFirstChild(id)
	local forGrade = folder and folder:FindFirstChild(Grades.names[grade])
	return (set ~= nil and set:FindFirstChild("Impact") ~= nil)
		or (forGrade ~= nil and forGrade:FindFirstChild("Impact") ~= nil)
end

local function show(shot: Barrel.Shot)
	local gun = shot.gun
	local part = gun and Parts.list[gun.Name]
	local way = shot.to - shot.from
	if not gun or not part or not part.gun or way.Magnitude < 0.05 then
		return
	end
	-- The server only sends where the shot ended, so this finds the surface there.
	local ignored: { Instance } = if gun.Parent then { gun.Parent } else {}
	local hit: RaycastResult? = nil
	if shot.lands then
		hit = Shells.under(shot.to, ignored)
	else
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = ignored
		hit = workspace:Raycast(shot.to - way.Unit * NEAR, way.Unit * 2 * NEAR, params)
	end
	local name, scale = Vfx.hit(part.gun, hit == nil, way.Magnitude)
	if not name then
		return
	end
	if not hit then
		Bursts.play(name, CFrame.lookAlong(shot.to, way), scale)
	elseif not hasOwn(gun.Name, part.grade) then
		Bursts.on(name, hit.Position, hit.Normal, scale)
	end
end

function Hits.start()
	-- A missile shows its hit when it gets there.
	Missiles.listen(show)
	local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
	if shown:IsA("UnreliableRemoteEvent") then
		shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
			for _, shot in shots do
				local part = shot.gun and Parts.list[shot.gun.Name]
				if part and part.gun and part.gun.fly then
					continue
				elseif shot.lands then
					task.delay(shot.lands, show, shot)
				else
					show(shot)
				end
			end
		end)
	end
end

return Hits
