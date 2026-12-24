--!nonstrict
-- LOCAL COPY ONLY. Plays the real crate film, start to end, and measures it. Client attributes on workspace:
-- FilmCrate = crate id (Kingpin if empty), FilmPlay = part id. It prints how long building took, the frame times of each shot, and
-- what is left afterwards. FilmHeroes = true uses the three hero mechs instead of the docked ones.
local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local Run = game:GetService("RunService")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Shared")
local CrateFilm = require(Shared:WaitForChild("CrateFilm"))
local Parts = require(Shared:WaitForChild("Parts"))
local CrateDrop = require(script.Parent:WaitForChild("CrateDrop"))
local CrateScene = require(script.Parent:WaitForChild("CrateScene"))
local FilmMechs = require(script.Parent:WaitForChild("FilmMechs"))
local player = Players.LocalPlayer

local own, others = FilmMechs.own, FilmMechs.others
FilmMechs.own = function()
	return workspace:GetAttribute("FilmHeroes") and workspace.Mechs:FindFirstChild("Hero1") or own()
end
FilmMechs.others = function(count)
	if workspace:GetAttribute("FilmHeroes") then
		return { workspace.Mechs:FindFirstChild("Hero2"), workspace.Mechs:FindFirstChild("Hero3") }
	end
	return others(count)
end

local shots, started, frames = nil, 0, {}
local build = CrateDrop.build
CrateDrop.build = function(name, camera, id, best, list)
	shots = list
	local before = os.clock()
	local film = build(name, camera, id, best, list)
	print(("FILM built in %.0f ms"):format((os.clock() - before) * 1000))
	local draw = film.draw
	film.draw = function(now)
		local at = os.clock()
		draw(now)
		local shot = CrateFilm.at(shots, now)
		frames[shot.name] = frames[shot.name] or { count = 0, worst = 0, draw = 0, from = at, to = at }
		local one = frames[shot.name]
		one.count += 1
		one.draw = math.max(one.draw, os.clock() - at)
		one.worst = math.max(one.worst, at - (started > 0 and started or at))
		one.to = at
		started = at
	end
	return film
end

local CrateAction = require(script.Parent:WaitForChild("CrateAction"))
local buildAction = CrateAction.build
CrateAction.build = function(...)
	shots = nil
	local before = os.clock()
	local film = buildAction(...)
	print(("FILM built in %.0f ms"):format((os.clock() - before) * 1000))
	local draw, last, second, count, worst = film.draw, nil, 0, 0, 0
	film.draw = function(now)
		local at = os.clock()
		draw(now)
		worst = math.max(worst, at - (last or at))
		last, count = at, count + 1
		if now // 1 > second then
			print(("FILM second %d: %d frames, worst %.0f ms"):format(second, count, worst * 1000))
			second, count, worst = now // 1, 0, 0
		end
	end
	return film
end

local function light()
	local names = {}
	for _, it in Lighting:GetChildren() do
		table.insert(names, it.Name)
	end
	table.sort(names)
	return ("clock %.2f bright %.2f exposure %.2f fx %s"):format(Lighting.ClockTime, Lighting.Brightness, Lighting.ExposureCompensation, table.concat(names, ","))
end

workspace:GetAttributeChangedSignal("FilmPlay"):Connect(function()
	local best = workspace:GetAttribute("FilmPlay")
	if not Parts.list[best] then
		return
	end
	print("FILM before:", light())
	started, frames = 0, {}
	CrateScene.play(workspace:GetAttribute("FilmCrate") or "Kingpin", best)
	for _, shot in shots or {} do
		local one = frames[shot.name]
		if one then
			print(("FILM %s: %.0f fps, worst frame %.0f ms, worst draw %.1f ms"):format(shot.name, one.count / math.max(one.to - one.from, 0.01), one.worst * 1000, one.draw * 1000))
		end
	end
	task.wait(0.5)
	local mechs = 0
	for _, it in workspace.Mechs:GetChildren() do
		mechs += if it.Name == "FilmMech" then 1 else 0
	end
	print("FILM after:", light(), "left:", workspace:FindFirstChild("CrateScene"), workspace:FindFirstChild("FilmStage"), player.PlayerGui:FindFirstChild("CrateScene"), "copies", mechs, workspace.CurrentCamera.CameraType)
	workspace:SetAttribute("FilmPlay", "")
	workspace:SetAttribute("FilmDone", best)
end)
print("FILM loaded")
