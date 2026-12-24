--!nonstrict
-- Only for a test in a local copy, never for dev: once a second writes down what every bot of a match does and why. The
-- rows go into ServerStorage.BotWatch, one StringValue for each 30 seconds, and the ground of the arena and how long the bots plan too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local Parts = require(ReplicatedStorage.Shared.Parts)
local ArenaWays = require(script.Parent.ArenaWays)
local BotSquads = require(script.Parent.BotSquads)
local Bots = require(script.Parent.Bots)
local MechDrive = require(ReplicatedStorage.Shared.MechDrive)
local MechHealth = require(script.Parent.MechHealth)

local BotWatch = {}

local folder = Instance.new("Folder")
folder.Name = "BotWatch"
folder.Parent = ServerStorage

local function save(name: string, text: string)
	-- A StringValue holds up to 200,000 characters.
	for part = 1, math.ceil(#text / 190000) do
		local value = Instance.new("StringValue")
		value.Name = `{name}-{part}`
		value.Value = string.sub(text, (part - 1) * 190000 + 1, part * 190000)
		value.Parent = folder
	end
end

local function short(value: any): string
	return if typeof(value) == "Vector3" then `{value.X // 1} {value.Y // 1} {value.Z // 1}` else "-"
end

-- What stands between a bot and the middle of its target, and how many of the target's parts it could see.
local function look(mech: Model, target: Model): (string, string)
	local root, body = mech.PrimaryPart, target.PrimaryPart
	if not root or not body then
		return "-", "-"
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech }
	local hit = workspace:Raycast(root.Position, body.Position - root.Position, params)
	local what = "clear"
	if hit and not hit.Instance:IsDescendantOf(target) then
		local at, names = hit.Instance :: Instance?, {}
		while at and at ~= workspace and #names < 4 do
			table.insert(names, at.Name)
			at = at.Parent
		end
		what = `{table.concat(names, "<")} at {(hit.Position - root.Position).Magnitude // 1}`
	end
	local seen, all = 0, 0
	for _, part in target:GetChildren() do
		if part:IsA("BasePart") and part:GetAttribute("Index") ~= nil then
			all += 1
			local to = workspace:Raycast(root.Position, part.Position - root.Position, params)
			seen += if to == nil or to.Instance:IsDescendantOf(target) then 1 else 0
		end
	end
	return what, `{seen}/{all}`
end

local function row(second: number, mech: Model, name: string, names: { [Model]: string }, now: number): string
	local root, bot = mech.PrimaryPart, Bots.all[mech]
	if not root or not bot then
		return `{second},{name},no driver`
	end
	local guns, movers = 0, 0
	for _, block in mech:GetChildren() do
		local part = Parts.list[block.Name]
		if part and block:IsA("BasePart") and block:GetAttribute("Index") ~= nil then
			guns += if part.gun then 1 else 0
			movers += if part.carry then 1 else 0
		end
	end
	local target = bot.target
	local body = target and target.PrimaryPart
	local what, share = "-", "-"
	if target and body then
		what, share = look(mech, target)
	end
	local nearest = math.huge
	for other in names do
		if other ~= mech and other.Parent and other.PrimaryPart then
			nearest = math.min(nearest, (other.PrimaryPart.Position - root.Position).Magnitude)
		end
	end
	local shots = bot.shots or 0
	bot.shots = 0
	local state = if now < bot.backOutUntil
		then "backs"
		elseif bot.detour then `detour {if bot.detour.backs then "out " else ""}{bot.detour.lasts}`
		elseif now < bot.waitUntil then "waits"
		elseif bot.hunts then "hunts"
		else "fights"
	return table.concat({
		second,
		name,
		short(root.Position),
		short(root.AssemblyLinearVelocity),
		`near {nearest // 1}`,
		if target then names[target] or "player" else "no target",
		if body then (body.Position - root.Position).Magnitude // 1 else "-",
		if bot.saw then "sees" else "blind",
		what,
		share,
		state,
		`spot {short(bot.spot)}`,
		ArenaWays.rooms[mech] or "-",
		`shots {shots}`,
		`guns {guns}`,
		`movers {movers}`,
		`speed {mech:GetAttribute("Speed")}`,
		`fly {mech:GetAttribute("Fly")}`,
		if MechDrive.tipWait(mech) then "tipped" else "up",
		`up {math.round(root.CFrame.UpVector.Y * 100) / 100}`,
		`dir {math.round(bot.direction.Magnitude * 100) / 100}`,
		string.format("%.2f", MechHealth.condition(mech)),
	}, ",")
end

local matches = 0
local function watch(state: Instance)
	matches += 1
	local mine = matches
	local arena = workspace:FindFirstChild("SoloYard") and workspace.SoloYard:FindFirstChild("Arena")
	local layout = arena and arena:FindFirstChild("Layout")
	local modules = {}
	for _, slot in if layout then layout:GetChildren() else {} do
		table.insert(modules, `{slot.Name} {short(slot:GetPivot().Position)}`)
	end
	save(`match{mine}-layout`, table.concat(modules, "\n"))
	-- Later, so it doesn't slow down how the bots measure the arena.
	task.delay(40, function()
		save(`match{mine}-fine`, table.concat(ArenaWays.dump(workspace.SoloYard, 20), "\n"))
	end)
	local names: { [Model]: string } = {}
	local rows, second = {}, 0
	while state:GetAttribute("Phase") == "Fight" do
		task.wait(1)
		second += 1
		for mech, bot in BotSquads.list() do
			names[mech] = bot.name
		end
		for mech, name in names do
			if mech.Parent then
				local ok, text = pcall(row, second, mech, name, names, os.clock())
				table.insert(rows, if ok then text else `{second},{name},error {text}`)
			end
		end
		if second % 30 == 0 then
			save(`match{mine}-rows-{string.format("%03d", second)}`, table.concat(rows, "\n"))
			table.clear(rows)
			save(`match{mine}-ways-{string.format("%03d", second)}`, table.concat(ArenaWays.notes, "\n"))
			table.clear(ArenaWays.notes)
		end
	end
	save(`match{mine}-rows-end`, table.concat(rows, "\n"))
	save(`match{mine}-ways-end`, table.concat(ArenaWays.notes, "\n"))
	table.clear(ArenaWays.notes)
end

function BotWatch.start()
	local state = ReplicatedStorage:WaitForChild("MatchState")
	state:GetAttributeChangedSignal("Phase"):Connect(function()
		if state:GetAttribute("Phase") == "Fight" then
			watch(state)
		end
	end)
end

return BotWatch
