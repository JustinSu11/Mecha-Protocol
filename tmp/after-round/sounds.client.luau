--!strict
-- For a local copy only. It prints a line that starts with SOUND each time one of the pilot's six new sounds is really
-- played, with whether the player's mech is in a fight then.
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local NAMES = { Spotted = 1, HitSelf = 1, PartLost = 1, EnergyEmpty = 1, BoostEmpty = 1, AbilityReady = 1 }
local mechs = workspace:WaitForChild("Mechs")
local counts: { [string]: number } = {}
local lastAt: { [string]: number } = {}
local closest: { [string]: number } = {}

local function watch(sound: Instance)
	if not sound:IsA("Sound") or not NAMES[sound.Name] then
		return
	end
	local name = sound.Name
	sound.Played:Connect(function()
		local now = os.clock()
		counts[name] = (counts[name] or 0) + 1
		if lastAt[name] then
			closest[name] = math.min(closest[name] or math.huge, now - lastAt[name])
		end
		lastAt[name] = now
		local mech = mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
		local isFighting = mech ~= nil and mech:GetAttribute("Armed") == true
		if not isFighting or counts[name] <= 3 then
			print("SOUND", name, "number", counts[name], if isFighting then "in the fight" else "WHILE NOT IN A FIGHT")
		end
	end)
end
SoundService.ChildAdded:Connect(watch)
for _, sound in SoundService:GetChildren() do
	watch(sound)
end
print("SOUND ready")
while true do
	task.wait(30)
	local list = {}
	for name, count in counts do
		table.insert(list, `{name} {count} (closest {string.format("%.2f", closest[name] or 0)} s)`)
	end
	table.sort(list)
	if #list > 0 then
		print("SOUND so far:", table.concat(list, ", "))
	end
end
