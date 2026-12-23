-- TEST ONLY. Counts every sound that the game plays on this device, by name, as attributes of workspace.SoundLog.
-- "<Name>" = how often it started, "<Name>Most" = most of it at once, "AllMost" = most sounds at once,
-- "LoopsNow" = names of the loops that can be heard right now, "Names" = everything heard so far, in order.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local GameSound = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("GameSound"))

local log = Instance.new("Folder")
log.Name = "SoundLog"
log.Parent = workspace
local sounds: { [Sound]: true } = {}
local names: { string } = {}

local function watch(sound: Instance)
	if not sound:IsA("Sound") or not GameSound.list[sound.Name] or sounds[sound] then
		return
	end
	sounds[sound] = true
	local function count()
		local before = log:GetAttribute(sound.Name) or 0
		if before == 0 then
			table.insert(names, sound.Name)
			log:SetAttribute("Names", table.concat(names, " "))
		end
		log:SetAttribute(sound.Name, before + 1)
	end
	sound.Played:Connect(count)
	if sound.Playing then
		count()
	end
end
workspace.Terrain.DescendantAdded:Connect(watch)
SoundService.ChildAdded:Connect(watch)
for _, sound in workspace.Terrain:GetDescendants() do
	watch(sound)
end
for _, sound in SoundService:GetChildren() do
	watch(sound)
end

RunService.Heartbeat:Connect(function()
	local now: { [string]: number } = {}
	local all, loops = 0, {}
	for sound in sounds do
		if sound.Playing then
			all += 1
			now[sound.Name] = (now[sound.Name] or 0) + 1
			if sound.Looped and sound.Volume > 0 and not table.find(loops, sound.Name) then
				table.insert(loops, sound.Name)
			end
		end
	end
	for name, count in now do
		if count > (log:GetAttribute(name .. "Most") or 0) then
			log:SetAttribute(name .. "Most", count)
		end
	end
	if all > (log:GetAttribute("AllMost") or 0) then
		log:SetAttribute("AllMost", all)
	end
	table.sort(loops)
	local text = table.concat(loops, " ")
	if text ~= log:GetAttribute("LoopsNow") then
		log:SetAttribute("LoopsNow", text)
	end
end)
