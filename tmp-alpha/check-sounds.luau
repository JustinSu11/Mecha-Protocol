-- Counts which of the game's sounds play, and how loud. It changes nothing in the game.
-- 1. Press Play, wait for the hangar, and run this on the CLIENT. It starts to listen.
-- 2. Play. Run it again at any time to print what was heard so far. NOT HEARD and LOOK are the lines that matter.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local GameSound = require(ReplicatedStorage.Shared.GameSound)

local tally = ReplicatedStorage:FindFirstChild("SoundTally")
if not tally then
	tally = Instance.new("Folder")
	tally.Name = "SoundTally"
	tally.Parent = ReplicatedStorage
	local all = {}
	local function listen(sound)
		if not sound:IsA("Sound") or not GameSound.list[sound.Name] or all[sound] then
			return
		end
		all[sound] = true
		sound.Played:Connect(function()
			local name = sound.Name
			tally:SetAttribute(name, (tally:GetAttribute(name) or 0) + 1)
		end)
	end
	for _, place in { SoundService, workspace.Terrain } do
		for _, item in place:GetDescendants() do
			listen(item)
		end
		place.DescendantAdded:Connect(listen)
	end
	RunService.Heartbeat:Connect(function()
		for sound in all do
			if sound.IsPlaying then
				local key = `{sound.Name}_loud`
				if sound.PlaybackLoudness > (tally:GetAttribute(key) or 0) then
					tally:SetAttribute(key, sound.PlaybackLoudness)
				end
			end
		end
	end)
	print("Listening. Run this again to see what was heard.")
	return
end

local names, silent, missing, broken = {}, {}, {}, {}
for name in GameSound.list do
	table.insert(names, name)
end
table.sort(names)
for _, name in names do
	local count, loud = tally:GetAttribute(name) or 0, tally:GetAttribute(`{name}_loud`) or 0
	if count == 0 then
		table.insert(missing, name)
	elseif loud == 0 then
		table.insert(silent, `{name} (played {count} times)`)
	else
		print(`heard {name}: {count} times, loudest {math.floor(loud)}`)
	end
end
for _, place in { SoundService, workspace.Terrain } do
	for _, item in place:GetDescendants() do
		if item:IsA("Sound") and GameSound.list[item.Name] and not item.IsLoaded then
			table.insert(broken, `{item.Name} {item.SoundId}`)
		end
	end
end
print(`NOT HEARD yet: {table.concat(missing, ", ")}`)
print(`LOOK, played without a sound: {table.concat(silent, ", ")}`)
print(`LOOK, not loaded: {table.concat(broken, ", ")}`)
