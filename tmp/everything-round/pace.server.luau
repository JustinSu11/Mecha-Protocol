--!strict
-- For a local copy only. It prints lines that start with PACE: how long each mech of a match lives, how many are left
-- every 30 seconds, and how long the match took.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local mechs = workspace:WaitForChild("Mechs")
local state = ReplicatedStorage:WaitForChild("MatchState")

type Life = { from: number, parts: number, power: number }
local lives: { [Instance]: Life } = {}
local lived: { number } = {}
local startedAt = 0

local function say(...: any)
	print("PACE", ...)
end
local function number(from: Instance, name: string): number
	local value = from:GetAttribute(name)
	return if typeof(value) == "number" then value else 0
end
local function fighting(): boolean
	return state:GetAttribute("Phase") == "Fight"
end
local function follow(mech: Instance)
	if not fighting() or lives[mech] or mech:GetAttribute("Armed") ~= true or mech:GetAttribute("Practice") ~= nil then
		return
	end
	local parts = 0
	for _, thing in mech:GetChildren() do
		if thing:IsA("BasePart") and thing:GetAttribute("Index") ~= nil then
			parts += 1
		end
	end
	lives[mech] = { from = os.clock(), parts = parts, power = number(mech, "Power") }
end
local function watch(mech: Instance)
	mech:GetAttributeChangedSignal("Armed"):Connect(function()
		follow(mech)
	end)
	follow(mech)
end
mechs.ChildAdded:Connect(watch)
for _, mech in mechs:GetChildren() do
	watch(mech)
end
mechs.ChildRemoved:Connect(function(mech)
	local life = lives[mech]
	lives[mech] = nil
	if life and fighting() then
		local seconds = os.clock() - life.from
		table.insert(lived, seconds)
		say(
			"gone",
			mech.Name,
			`{life.parts} parts, Power {math.round(life.power)}, lived {math.round(seconds)} s`,
			`{number(mech, "Kills")} kills, {math.round(number(mech, "Dealt"))} dealt`,
			`took {string.format("%.2f", number(mech, "Taken"))} of its health`
		)
	end
end)
local function report(what: string)
	local left, most = 0, 0
	for mech in lives do
		left += 1
		most = math.max(most, number(mech, "Kills"))
	end
	say(
		what,
		`after {math.round(os.clock() - startedAt)} s: {left} left, {#lived} gone, most kills of those left {most}`
	)
end
state:GetAttributeChangedSignal("Phase"):Connect(function()
	local phase = tostring(state:GetAttribute("Phase"))
	if phase == "Fight" then
		table.clear(lives)
		table.clear(lived)
		startedAt = os.clock()
		for _, mech in mechs:GetChildren() do
			follow(mech)
		end
		say("fight starts with", #mechs:GetChildren(), "mechs in the folder")
		return
	end
	if startedAt > 0 then
		report("fight over")
		table.sort(lived)
		say("middle life of those destroyed", if #lived > 0 then math.round(lived[(#lived + 1) // 2]) else "none", "s")
		startedAt = 0
	end
	say("phase", phase)
end)
-- How fast the server runs. It should do 60 steps a second.
do
	local steps: { number } = {}
	game:GetService("RunService").Heartbeat:Connect(function(seconds: number)
		table.insert(steps, seconds)
		local sum = 0
		if #steps >= 600 then
			for _, each in steps do
				sum += each
			end
			table.sort(steps)
			print(
				`FRAMES server: {math.round(600 / sum)} steps a second, slowest 1% {math.round(steps[594] * 1000)} ms`
			)
			steps = {}
		end
	end)
end
-- A mech that flies off or sinks: faster than any mech drives, or far under the ground. In the yard's speed test one of 31
-- was gone once.
do
	local told: { [Instance]: number } = {}
	task.spawn(function()
		while true do
			task.wait(0.25)
			for _, mech in mechs:GetChildren() do
				local root = mech:IsA("Model") and mech.PrimaryPart
				if root and not root.Anchored and os.clock() > (told[mech] or 0) then
					local speed = root.AssemblyLinearVelocity
					local params = RaycastParams.new()
					params.FilterDescendantsInstances = { mechs }
					-- From the middle of what is left of it: the root is where the first part was, and once that is shot away it can be
					-- beside or under the rest, inside of a slope, without anything being wrong (three false alarms on 2026-12-26).
					local middle = mech:GetBoundingBox().Position
					local ground = workspace:Raycast(middle, Vector3.new(0, -3000, 0), params)
					if speed.Magnitude > 1200 or not ground then
						told[mech] = os.clock() + 10
						local next = math.huge
						for _, other in mechs:GetChildren() do
							local at = other ~= mech and other:IsA("Model") and other.PrimaryPart
							next = if at then math.min(next, (at.Position - root.Position).Magnitude) else next
						end
						local at = root.Position
						say(
							"OFF",
							mech.Name,
							`at {math.round(at.X)} {math.round(at.Y)} {math.round(at.Z)}`,
							`{math.round(speed.Magnitude)} studs a second, {math.round(speed.Y)} of it up`,
							`ground {if ground then math.round(ground.Distance) .. " below" else "missing"}, next mech {math.round(next)} away`,
							(function()
								local only = RaycastParams.new()
								only.FilterType = Enum.RaycastFilterType.Include
								only.FilterDescendantsInstances = { workspace.Terrain }
								local top = workspace:Raycast(at + Vector3.new(0, 900, 0), Vector3.new(0, -3000, 0), only)
								return `terrain at {if top then math.round(top.Position.Y) else "none"}, height {mech:GetAttribute("Height")}, fly {mech:GetAttribute("Fly")}, blocks {#mech:GetChildren()}`
							end)()
						)
					end
				end
			end
		end
	end)
end
say("ready")
while true do
	task.wait(30)
	if startedAt > 0 then
		report("now")
	end
end
