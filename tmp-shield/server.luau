-- Temporary test script, only for a local copy. Breaks and hits a mech's shield with the game's own server code and
-- times how it refills. Prints SHIELDTEST lines and ends with SHIELDTEST RESULT.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared, Server =
	ReplicatedStorage:WaitForChild("Shared"), game:GetService("ServerScriptService"):WaitForChild("Server")

local player = Players:GetPlayers()[1] or Players.PlayerAdded:Wait()
local character = player.Character or player.CharacterAdded:Wait()
local body = character:WaitForChild("HumanoidRootPart")
local folder = workspace:WaitForChild("Mechs")
task.wait(15)

local BuildEdit = require(Shared.BuildEdit)
local Parts = require(Shared.Parts)
local StarterKit = require(Shared.StarterKit)
local MechAssembly = require(Server.MechAssembly)
local MechHealth = require(Server.MechHealth)

local lines, failed = {}, 0
local function check(ok, text)
	failed += if ok then 0 else 1
	local line = `{if ok then "PASS" else "FAIL"} {text}`
	table.insert(lines, line)
	print("SHIELDTEST", line)
end

-- High over the hangar, where nothing is in the way.
local middle = body.Position + Vector3.new(0, 1500, 0)
local function add(name, shieldId, offset)
	local build = BuildEdit.add(StarterKit.build, shieldId, { cell = { x = 0, y = 3, z = 0 }, face = 1 })
	local mech = MechAssembly.create(build, CFrame.new(middle + offset))
	mech.Name = name
	mech.PrimaryPart.Anchored = true
	MechHealth.add(mech, build, function()
		print("SHIELDTEST", name, "exploded")
	end)
	mech:SetAttribute("Armed", true)
	mech.Parent = folder
	return mech, #build
end
local shooter = add("ShieldShooter", "JunkShield", Vector3.new(400, 0, 0))
local target, shieldPart = add("ShieldTarget", "JunkShield", Vector3.zero)
player.ReplicationFocus = target.PrimaryPart
workspace:SetAttribute("ShieldTestMiddle", middle)
task.wait(4)

local function left(mech)
	return mech:GetAttribute("Shield")
end
local function hit(mech, amount, index)
	return MechHealth.hitPart(mech, index or 1, amount, shooter, "Shot")
end
-- Waits until `done`, at most `limit` seconds, and returns how long it took.
local function untilTrue(limit, done)
	local from = os.clock()
	while not done() and os.clock() - from < limit do
		task.wait()
	end
	return os.clock() - from
end
local function between(value, low, high)
	return value >= low and value <= high
end

check(left(target) == 300, `a Junk shield starts at 300: {left(target)}`)
print("SHIELDSHOT full")
task.wait(6)

-- 1. Broken: starts after 10 seconds, full after 15.
hit(target, 300)
check(left(target) == 0, "300 damage break it")
print("SHIELDSHOT broken")
local starts = untilTrue(20, function()
	return left(target) > 0
end)
check(between(starts, 9.9, 10.6), string.format("a broken shield starts to refill after %.2f s", starts))
local fills = untilTrue(20, function()
	return left(target) >= 300
end)
check(between(starts + fills, 14.7, 15.9), string.format("it is full after %.2f s", starts + fills))
print("SHIELDSHOT refilled")
task.wait(6)

-- 2. Damaged, and hit again meanwhile.
hit(target, 100)
task.wait(5)
hit(target, 1)
local wait = untilTrue(20, function()
	return left(target) > 199
end)
check(between(wait, 9.9, 10.6), string.format("another hit starts the wait again: %.2f s", wait))
task.wait(0.6)
hit(target, 10)
local held = left(target)
task.wait(9)
check(held > 199 and left(target) == held, `a hit stops the refill at {held}: {left(target)}`)
untilTrue(10, function()
	return left(target) >= 300
end)
check(left(target) == 300, `full again: {left(target)}`)

-- 3. Without its part nothing comes back, until a repair brings the part back.
hit(target, 300)
hit(target, 100000, shieldPart)
task.wait(16)
check(left(target) == 0, `no shield part, no shield: {left(target)}`)
MechHealth.repair(target, 1e5, 1e6)
local back = untilTrue(10, function()
	return left(target) >= 300
end)
check(between(back, 4.5, 6), string.format("full %.2f s after a repair brought the part back", back))

-- 4. Second wind under fire, next to a plain shield under the same fire.
local windy = add("ShieldWindy", "StreetShield", Vector3.new(0, 0, 200))
local full = Parts.list.StreetShield.shield
check(left(windy) == math.ceil(full), `a Street shield starts at {left(windy)}`)
hit(windy, full)
hit(target, 300)
local best, plain = 0, 0
for _ = 1, 24 do
	task.wait(0.5)
	best, plain = math.max(best, left(windy)), math.max(plain, left(target))
	hit(windy, 1)
	hit(target, 1)
end
check(math.abs(best - full / 4) <= 1, `Second wind brings {best} of {full} back under fire`)
check(plain == 0, `a plain shield stays broken under fire: {plain}`)

local result = `SHIELDTEST RESULT {#lines - failed} of {#lines} passed`
print(result)
workspace:SetAttribute("ShieldTestResult", result .. "\n" .. table.concat(lines, "\n"))
