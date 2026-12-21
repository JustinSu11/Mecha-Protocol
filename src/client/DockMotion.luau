--!strict
-- Moves the hangar docks on this player's device, as the art director chose in HANDOFF D96. Looks only: collisions and
-- the pilot prompt stay as they are.
-- - The 12 clamp lights around the turntable light up in opposed pairs when the dock's pilot plugs in, starting from
--   the way out, one pair every 60 ms. They go out in the opposite order when the mech comes back.
-- - The rig's two umbilicals pull their free ends 0.35 studs toward the harness in 0.18 seconds when the pilot plugs
--   in, holding their gantry ends, and ease back in 0.32 seconds when they unplug.
-- - The rig's emitter light pulses amber twice when the mech leaves the dock, then goes back to how it was.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local DockMotion = {}

local PAIR_GAP = 0.06
local PULL, PULL_IN, PULL_OUT = 0.35, 0.18, 0.32
local AMBER = Color3.fromRGB(255, 170, 40)
-- How long one amber pulse takes, up and down, in seconds, and how bright it gets next to the light's own brightness.
local PULSE_TIME, PULSE_BRIGHT = 0.3, 2.5
-- A mech that has moved further than this across the ground from where it stood has left, in studs.
local LEFT = 40
-- Seconds between two looks at every dock.
local EVERY = 0.1
-- How high the harness sits above the rig's floor, in studs. Claude's guess for a standing pilot's chest.
local HARNESS_UP = 3

type Clamp = { part: BasePart, lights: { Light }, material: Enum.Material }
type Cable = { part: BasePart, rest: CFrame, pulled: CFrame }
type Dock = {
	model: Instance,
	rig: BasePart,
	spot: BasePart,
	pairs: { { Clamp } },
	cables: { Cable },
	glow: Light?,
	piloted: boolean,
	away: boolean,
	-- Where its mech stood when the pilot plugged in.
	start: Vector3?,
	-- Goes up with each change, so a sweep that was overtaken stops.
	turn: number,
}

local docks: { [Instance]: Dock } = {}

local function lightsOf(part: BasePart): { Light }
	local found: { Light } = {}
	for _, item in part:GetDescendants() do
		if item:IsA("Light") then
			table.insert(found, item)
		end
	end
	return found
end

-- A clamp is lit by its own lights, or by glowing if it has none.
local function light(clamp: Clamp, on: boolean)
	if #clamp.lights > 0 then
		for _, lamp in clamp.lights do
			lamp.Enabled = on
		end
	else
		clamp.part.Material = if on then Enum.Material.Neon else clamp.material
	end
end

-- The clamps in opposed pairs, the pair nearest the way out first. The way out is where the dock's floor faces.
local function pairsOf(model: Instance, spot: BasePart): { { Clamp } }
	type Placed = { clamp: Clamp, angle: number, side: number }
	local clamps: { Placed } = {}
	for _, tick in model:GetDescendants() do
		local part = if tick.Name == "Tick" then tick:FindFirstChild("Clamp") else nil
		if part and part:IsA("BasePart") then
			local at = spot.CFrame:PointToObjectSpace(part.Position)
			local angle = math.atan2(at.X, -at.Z)
			table.insert(clamps, {
				clamp = { part = part, lights = lightsOf(part), material = part.Material },
				angle = math.abs(angle),
				side = math.sign(angle),
			})
		end
	end
	table.sort(clamps, function(a: Placed, b: Placed): boolean
		return if math.abs(a.angle - b.angle) > 1e-3 then a.angle < b.angle else a.side < b.side
	end)
	local list: { { Clamp } } = {}
	for index = 1, #clamps, 2 do
		local pair = { clamps[index].clamp }
		if clamps[index + 1] then
			table.insert(pair, clamps[index + 1].clamp)
		end
		table.insert(list, pair)
	end
	return list
end

-- Each umbilical turns about its gantry end, the end further from the harness, so its free end moves `PULL` studs
-- toward the harness.
local function cablesOf(pilotRig: Instance, harness: Vector3): { Cable }
	local cables: { Cable } = {}
	for _, item in pilotRig:GetDescendants() do
		if item.Name ~= "Umbilical" or not item:IsA("BasePart") then
			continue
		end
		local size, frame = item.Size, item.CFrame
		-- Its longest side runs from one end to the other.
		local axis = if size.X >= size.Y and size.X >= size.Z
			then frame.RightVector * size.X
			elseif size.Y >= size.Z then frame.UpVector * size.Y
			else frame.LookVector * size.Z
		local one, other = frame.Position + axis / 2, frame.Position - axis / 2
		local fixed, free = one, other
		if (one - harness).Magnitude < (other - harness).Magnitude then
			fixed, free = other, one
		end
		local reach = free - fixed
		local toward = harness - free
		local turnAxis = reach:Cross(toward)
		if reach.Magnitude < 1e-3 or turnAxis.Magnitude < 1e-3 then
			continue
		end
		local turn = CFrame.fromAxisAngle(turnAxis.Unit, PULL / reach.Magnitude)
		local pulled = CFrame.new(fixed) * turn * CFrame.new(-fixed) * frame
		table.insert(cables, { part = item, rest = frame, pulled = pulled })
	end
	return cables
end

-- Reads the dock's pieces, again whenever more of them stream in. A clamp or cable it already knew keeps its entry, so
-- the material and the resting place it saved before anything moved stay right.
local function refresh(model: Instance)
	local rig, spot = model:FindFirstChild("Rig"), model:FindFirstChild("MechSpot")
	local pilotRig = model:FindFirstChild("PilotRig", true)
	if not rig or not rig:IsA("BasePart") or not spot or not spot:IsA("BasePart") then
		return
	end
	local harness = rig.Position + Vector3.yAxis * HARNESS_UP
	local emitter = pilotRig and pilotRig:FindFirstChild("Emitter", true)
	local glow = emitter and emitter:FindFirstChild("Illumination")
	local pairsNow = pairsOf(model, spot)
	local cables = if pilotRig then cablesOf(pilotRig, harness) else {}
	local dock = docks[model]
	if dock then
		local clamps: { [BasePart]: Clamp } = {}
		for _, pair in dock.pairs do
			for _, clamp in pair do
				clamps[clamp.part] = clamp
			end
		end
		for _, pair in pairsNow do
			for at, clamp in pair do
				pair[at] = clamps[clamp.part] or clamp
			end
		end
		local known: { [BasePart]: Cable } = {}
		for _, cable in dock.cables do
			known[cable.part] = cable
		end
		for at, cable in cables do
			cables[at] = known[cable.part] or cable
		end
		dock.rig, dock.spot, dock.pairs, dock.cables = rig, spot, pairsNow, cables
		dock.glow = if glow and glow:IsA("Light") then glow else dock.glow
		return
	end
	docks[model] = {
		model = model,
		rig = rig,
		spot = spot,
		pairs = pairsNow,
		cables = cables,
		glow = if glow and glow:IsA("Light") then glow else nil,
		piloted = false,
		away = false,
		start = nil,
		turn = 0,
	}
end

local watched: { [Instance]: boolean } = {}

-- With streaming on, a dock's Rig, MechSpot and lights can arrive after the dock itself, in any order. So every dock is
-- read again a moment after each piece that arrives, however late.
local function watch(model: Instance)
	if watched[model] then
		return
	end
	watched[model] = true
	local waiting = false
	local function soon()
		if waiting then
			return
		end
		waiting = true
		task.delay(0.5, function()
			waiting = false
			if model.Parent then
				refresh(model)
			end
		end)
	end
	soon()
	local arriving = model.DescendantAdded:Connect(soon)
	model.Destroying:Once(function()
		arriving:Disconnect()
		watched[model] = nil
		docks[model] = nil
	end)
end

local function ownerOf(dock: Dock): Player?
	local prompt = dock.rig:FindFirstChild("PilotPrompt")
	local id = prompt and prompt:GetAttribute("Owner")
	return if typeof(id) == "number" then Players:GetPlayerByUserId(id) else nil
end

local function sweep(dock: Dock, on: boolean)
	dock.turn += 1
	local turn = dock.turn
	task.spawn(function()
		local order = table.clone(dock.pairs)
		if not on then
			-- Back the other way: the last pair to light up goes out first.
			for low = 1, #order // 2 do
				local high = #order - low + 1
				order[low], order[high] = order[high], order[low]
			end
		end
		for _, pair in order do
			if dock.turn ~= turn then
				return
			end
			for _, clamp in pair do
				light(clamp, on)
			end
			task.wait(PAIR_GAP)
		end
	end)
end

local function pull(dock: Dock, on: boolean)
	for _, cable in dock.cables do
		local info = TweenInfo.new(if on then PULL_IN else PULL_OUT, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(cable.part, info, { CFrame = if on then cable.pulled else cable.rest }):Play()
	end
end

local function pulse(glow: Light)
	local color, brightness = glow.Color, glow.Brightness
	task.spawn(function()
		for _ = 1, 2 do
			glow.Color = AMBER
			local info = TweenInfo.new(PULSE_TIME / 2, Enum.EasingStyle.Sine, Enum.EasingDirection.Out, 0, true)
			local tween = TweenService:Create(glow, info, { Brightness = math.max(brightness, 1) * PULSE_BRIGHT })
			tween:Play()
			tween.Completed:Wait()
		end
		glow.Color, glow.Brightness = color, brightness
	end)
end

local function look(dock: Dock)
	local owner = ownerOf(dock)
	local character = owner and owner.Character
	local piloted = character ~= nil and character:GetAttribute("SyncSince") ~= nil
	if piloted ~= dock.piloted then
		dock.piloted = piloted
		sweep(dock, piloted)
		pull(dock, piloted)
		dock.away = false
		dock.start = nil
	end
	if not piloted or dock.away or not owner then
		return
	end
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(owner.UserId))
	local root = mech and mech:IsA("Model") and mech.PrimaryPart
	if not root then
		return
	end
	local start = dock.start
	if not start then
		dock.start = root.Position
		return
	end
	if Vector3.new(root.Position.X - start.X, 0, root.Position.Z - start.Z).Magnitude > LEFT then
		dock.away = true
		if dock.glow then
			pulse(dock.glow)
		end
	end
end

function DockMotion.start()
	local function found(item: Instance)
		if item.Parent and item.Parent.Name == "Docks" then
			watch(item)
		end
	end
	for _, item in workspace:GetDescendants() do
		found(item)
	end
	workspace.DescendantAdded:Connect(found)
	local since = 0
	RunService.Heartbeat:Connect(function(seconds)
		since += seconds
		if since < EVERY then
			return
		end
		since = 0
		for _, dock in docks do
			look(dock)
		end
	end)
end

return DockMotion
