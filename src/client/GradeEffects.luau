--!strict
-- Shows the effects of high grades on this player's device: a wake on each mech's best part, and a burst where shots
-- of a gun with a hit of its own land, a storm of scrap under a charging gun, and a ring where any shot hits the dome.
-- The templates are in ReplicatedStorage.GradeEffects.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Auras = require(Shared:WaitForChild("Auras"))
local Barrel = require(Shared:WaitForChild("Barrel"))
local Detail = require(Shared:WaitForChild("Detail"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Footprint = require(Shared:WaitForChild("Footprint"))
local Grades = require(Shared:WaitForChild("Grades"))
local LightningDragon = require(Shared:WaitForChild("LightningDragon"))
local Parts = require(Shared:WaitForChild("Parts"))
local ShotFx = require(Shared:WaitForChild("ShotFx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local Missiles = require(script.Parent:WaitForChild("Missiles"))
local Shells = require(script.Parent:WaitForChild("Shells"))
local Shields = require(script.Parent:WaitForChild("Shields"))
local Showpieces = require(script.Parent:WaitForChild("Showpieces"))
local Stomp = require(script.Parent:WaitForChild("Stomp"))
local WakeMotion = require(script.Parent:WaitForChild("WakeMotion"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local GradeEffects = {}

local CHECK_EVERY = 0.25
-- All that is left of each effect on phones and for mechs further away.
local LIGHT_WAKE: { [string]: boolean } = { Ribbon = true, Halo = true }
local LIGHT_IMPACT: { [string]: boolean } = { Flash = true, Shock = true }
local LIGHT_STEP: { [string]: boolean } = { Print = true }
local LIGHT_CHARGE: { [string]: boolean } = { Scrap = true, Pulse = true }
-- A charging gun needs this much room below it, and the effect sits a little above the ground. Both in studs.
local CHARGE_ROOM, CHARGE_LIFT = 8, 0.2
-- From the highest gun of the biggest mech, on a slope.
local FARTHEST_GROUND = 400
-- Where the ground next to it is this much higher or lower, in studs, that part of the effect doesn't show.
local MOST_STEP = 6
local IMPACT_TIME = 0.8
local FADE_STEPS = 8
-- How long a footprint stays, in seconds, and how many there are at once.
local STEP_TIME, MOST_STEPS = 2, 24
-- The ground has to be this close above or below the sole, in studs.
local STEP_REACH = 20
-- From how far the hits of others show, in studs. The player's own always do, because guns reach further.
local FARTHEST_IMPACT = 1500
-- Seconds until the sound of a hit has certainly finished. It may last longer than the effect.
local IMPACT_SOUND_TIME = 4
-- Fast guns would fill the screen otherwise.
local MOST_IMPACTS = 12
-- A repair beam pulses many times a second. It leaves its own mark this often, in seconds, and only where it heals.
local MEND_EVERY = 0.8
-- The ring on the dome: how wide it starts and ends, in studs, and how long it grows and fades, in seconds.
local RING_FROM, RING_TO = 4, 24
local RING_GROWS, RING_FADES = 0.2, 0.4
local RING_COLOR = Color3.fromRGB(128, 204, 217)

-- `spots` has where each attachment of the effect belongs, counted from its middle. The end of the barrel isn't one:
-- `tip` sits on the gun's model, so it stays there while the mech moves.
type ChargeEffect = {
	root: Attachment,
	tip: Attachment?,
	spots: { [Attachment]: Vector3 },
	shown: { [Instance]: boolean },
}
type Wake = {
	block: BasePart,
	strength: string,
	effect: Instance,
	motion: WakeMotion.Motion?,
	startedAt: number,
	-- The share of its full size that it was made for.
	size: number,
}

local wakes: { [Model]: Wake } = {}
local impacts, steps = 0, 0
-- The guns that are charging, and the effect under each one that has ground below it.
local charging: { [BasePart]: { mech: Model, effect: ChargeEffect? } } = {}

-- A part's own effect is in `GradeEffects.Parts.<part id>`.
local function ownTemplate(folder: Instance, id: string, name: string): Instance?
	local parts = folder:FindFirstChild("Parts")
	local set = parts and parts:FindFirstChild(id)
	return set and set:FindFirstChild(name)
end

-- The effect of a part's grade only stands in until it has its own.
local function template(folder: Instance, id: string, name: string): Instance?
	-- A part in the approved look has the aura of its set instead, which PartAuras plays, and a showpiece its own effect.
	if name == "Wake" and (Auras.list[id] or id == LightningDragon.ID or Showpieces.isReady(id)) then
		return nil
	end
	local own = ownTemplate(folder, id, name)
	if own then
		return own
	end
	local grade = folder:FindFirstChild(Grades.names[Parts.list[id].grade])
	return grade and grade:FindFirstChild(name)
end

local function switch(item: Instance, on: boolean)
	if item:IsA("Beam") or item:IsA("Trail") or item:IsA("ParticleEmitter") then
		item.Enabled = on
	end
end

local function removeWake(mech: Model)
	local wake = wakes[mech]
	if not wake then
		return
	end
	wakes[mech] = nil
	-- This also removes the trails and particles that are still in the air.
	wake.effect:Destroy()
end

-- The part of the highest grade that has a wake. Body blocks have no rarity, so they never do. Out of equals, the one furthest from the middle, where it shows best.
local function bestBlock(folder: Instance, mech: Model, root: BasePart): BasePart?
	local best: BasePart? = nil
	local bestGrade, bestReach = 0, 0
	for _, block in WorkingParts.of(mech) do
		local part = Parts.list[block.Name]
		if part.grade < bestGrade then
			continue
		end
		local reach = root.CFrame:PointToObjectSpace(block.Position).Magnitude
		-- The small margin keeps two parts at the same distance from taking turns.
		if (part.grade > bestGrade or reach > bestReach + 0.1) and template(folder, block.Name, "Wake") then
			best, bestGrade, bestReach = block, part.grade, reach
		end
	end
	return best
end

-- How much of a wake a mech gets right now, or nothing for none at all.
local function strengthOf(mech: Model): string?
	local camera, root = workspace.CurrentCamera, mech.PrimaryPart
	local isInPlay = mech.Parent ~= nil and mech.Parent == workspace:FindFirstChild("Mechs")
	if not camera or not root or not isInPlay or mech:GetAttribute("Cloaked") == true then
		return nil
	end
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local distance = (root.Position - camera.CFrame.Position).Magnitude
	local wake = wakes[mech]
	return Detail.wake(
		MechSize.looksAway(mech, distance),
		isPhone,
		GuiService.ReducedMotionEnabled,
		wake and wake.strength
	)
end

-- What a wake hangs on. The block that gets hit stays put while the model on it walks, aims and rolls, and the effect
-- belongs to the model. A template can name the piece of a leg it follows: `Shin` or `Foot`. At rest the model's root
-- and those pieces are exactly where the block is. `Rotor` follows the turning barrels of a rotary gun. Their middle is
-- somewhere else, so this also returns where the block is, seen from them.
local function wakeParent(block: BasePart, effect: Instance): (BasePart, CFrame)
	local name = effect:GetAttribute("Follow")
	if name == "Rotor" then
		local link = block:FindFirstChild("Rotor")
		local hold = if link and link:IsA("ObjectValue") then link.Value else nil
		local barrels = if hold and hold:IsA("Weld") then hold.Part1 else nil
		local rest = if hold then hold:GetAttribute("Rest") else nil
		if barrels and typeof(rest) == "CFrame" then
			return barrels, rest:Inverse()
		end
	end
	local piece = if typeof(name) == "string" then block:FindFirstChild(name) else nil
	if piece and piece:IsA("BasePart") then
		return piece, CFrame.identity
	end
	local skin = block:FindFirstChild("Skin")
	return if skin and skin:IsA("Model") then skin.PrimaryPart or block else block, CFrame.identity
end

-- The share of its full size that the model of a part has. A drone that is squeezed between two parts is smaller.
local function sizeOf(block: BasePart): number
	local skin = block:FindFirstChild("Skin")
	local shrunk = skin and skin:GetAttribute("Shrunk")
	return if typeof(shrunk) == "number" then shrunk else 1
end

-- Gives a wake the color that the player picked for the part's effects. Its bright and dark places stay where they are.
local function tint(effect: Instance, picked: { number })
	local function shade(color: Color3): Color3
		local made = EffectColor.tint({ color.R * 255, color.G * 255, color.B * 255 }, picked)
		return Color3.fromRGB(made[1], made[2], made[3])
	end
	for _, item in effect:GetDescendants() do
		if item:IsA("Beam") or item:IsA("Trail") or item:IsA("ParticleEmitter") then
			local keys: { ColorSequenceKeypoint } = {}
			for _, key in item.Color.Keypoints do
				table.insert(keys, ColorSequenceKeypoint.new(key.Time, shade(key.Value)))
			end
			item.Color = ColorSequence.new(keys)
		elseif item:IsA("Light") then
			item.Color = shade(item.Color)
		end
	end
end

local function addWake(block: BasePart, source: Instance, strength: string): Wake
	local effect = source:Clone()
	local picked = EffectColor.of(block:GetAttribute(EffectColor.ATTRIBUTE))
	if picked then
		tint(effect, picked)
	end
	local parent, offset = wakeParent(block, effect)
	if effect:IsA("Attachment") then
		effect.CFrame = offset * (effect.CFrame + Vector3.yAxis * Detail.wakeLift(block.Size.Y))
	end
	local size = sizeOf(block)
	if size < 1 then
		-- Only a model can be scaled, with everything in it.
		local box = Instance.new("Model")
		effect.Parent = box
		box:ScaleTo(size)
		effect.Parent = nil
		box:Destroy()
	end
	local function isShown(item: Instance): boolean
		return strength == "Full" or LIGHT_WAKE[item.Name] == true
	end
	for _, item in effect:GetChildren() do
		switch(item, isShown(item))
		if item:IsA("ParticleEmitter") then
			item.Rate *= Auras.CALM.rate
		elseif item:IsA("Light") then
			item.Brightness *= Auras.CALM.light
		end
	end
	local motion = WakeMotion.of(effect, isShown)
	effect.Parent = parent
	return { block = block, strength = strength, effect = effect, motion = motion, startedAt = os.clock(), size = size }
end

local function refreshWake(folder: Instance, mech: Model)
	local strength, root, wake = strengthOf(mech), mech.PrimaryPart, wakes[mech]
	local block = if strength and root then bestBlock(folder, mech, root) else nil
	-- A model can arrive later than its block, or be replaced together with the effect on it.
	-- Its motion starts from its size, so a drone that shrinks or grows needs a new one.
	local isSame = wake ~= nil and wake.block == block and wake.strength == strength and wake.size == sizeOf(wake.block)
	local parent = if wake and isSame then wake.effect.Parent else nil
	if wake and parent and parent == (wakeParent(wake.block, wake.effect)) then
		return
	end
	removeWake(mech)
	local source = if block then template(folder, block.Name, "Wake") else nil
	if strength and block and source then
		wakes[mech] = addWake(block, source, strength)
	end
end

local function moveWakes()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	for _, wake in wakes do
		local effect = wake.effect
		if wake.motion and effect:IsA("Attachment") and effect.Parent then
			local eye = effect.WorldCFrame:PointToObjectSpace(camera.CFrame.Position)
			wake.motion(os.clock() - wake.startedAt, eye)
		end
	end
end

-- Plays a copy of a hit's sound at a place of its own, so it isn't cut off when the effect goes.
local function playImpact(source: Instance, position: Vector3)
	local sound = source:FindFirstChildWhichIsA("Sound")
	if not sound then
		return
	end
	local at = Instance.new("Attachment")
	at.Name = "ImpactSound"
	at.Parent = workspace.Terrain
	at.WorldPosition = position
	local copy = sound:Clone()
	copy.Parent = at
	copy:Play()
	task.delay(IMPACT_SOUND_TIME, function()
		at:Destroy()
	end)
end

-- Plays an effect once at a spot, and fades its beams out over `seconds`. With `only`, the rest of it doesn't show.
local function play(source: Instance, at: CFrame, seconds: number, only: { [string]: boolean }?, done: () -> ())
	local effect = source:Clone()
	if not effect:IsA("Attachment") then
		done()
		return
	end
	effect.CFrame = at
	effect.Parent = workspace.Terrain
	local cracks: { Beam } = {}
	for _, item in effect:GetDescendants() do
		if only and not only[item.Name] then
			continue
		end
		local count = item:GetAttribute("Burst")
		if item:IsA("ParticleEmitter") and typeof(count) == "number" then
			item:Emit(count)
		elseif item:IsA("Beam") then
			item.Enabled = true
			table.insert(cracks, item)
		end
	end
	task.spawn(function()
		for step = 1, FADE_STEPS do
			task.wait(seconds / FADE_STEPS)
			for _, crack in cracks do
				crack.Transparency = NumberSequence.new(step / FADE_STEPS)
			end
		end
		effect:Destroy()
		done()
	end)
end

local function burst(source: Instance, position: Vector3, normal: Vector3)
	if impacts >= MOST_IMPACTS then
		-- Shots that were fired together get there together.
		return
	end
	local isLight = UserInputService.PreferredInput == Enum.PreferredInput.Touch or GuiService.ReducedMotionEnabled
	local up = if math.abs(normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	playImpact(source, position)
	impacts += 1
	-- The effect points along its own +Z.
	local at = CFrame.lookAlong(position, -normal, up)
	play(source, at, IMPACT_TIME, if isLight then LIGHT_IMPACT else nil, function()
		impacts -= 1
	end)
end

-- Leaves the print of a foot that just landed. Like the wake, only a mech's best part has one, but on all its legs.
local function showStep(folder: Instance, block: BasePart, sole: Vector3)
	local mech = block.Parent
	local wake = if mech and mech:IsA("Model") then wakes[mech] else nil
	if not mech or not wake or wake.block.Name ~= block.Name or steps >= MOST_STEPS then
		return
	end
	local source = template(folder, block.Name, "Step")
	if not source then
		return
	end
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { mech.Parent or mech }
	local reach = Vector3.yAxis * STEP_REACH
	local ground = workspace:Raycast(sole + reach, -2 * reach, params)
	if not ground then
		return
	end
	steps += 1
	local at = Footprint.frame(ground.Position, ground.Normal, block.CFrame.LookVector)
	play(source, at, STEP_TIME, if wake.strength == "Full" then nil else LIGHT_STEP, function()
		steps -= 1
	end)
end

-- A thin ring that spreads over the forcefield.
local function ring(position: Vector3, normal: Vector3)
	if impacts >= MOST_IMPACTS then
		return
	end
	local up = if math.abs(normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	local part = Instance.new("Part")
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Transparency = 1
	-- Its front looks back at the arena, just off the surface.
	part.CFrame = CFrame.lookAlong(position + normal * 0.5, normal, up)
	part.Size = Vector3.new(RING_FROM, RING_FROM, 0.1)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.CanvasSize = Vector2.new(400, 400)
	gui.LightInfluence = 0
	-- No limit. Whether it is close enough to show was decided before.
	gui.MaxDistance = 0
	gui.Parent = part
	local circle = Instance.new("Frame")
	circle.AnchorPoint = Vector2.new(0.5, 0.5)
	circle.Position = UDim2.fromScale(0.5, 0.5)
	circle.Size = UDim2.fromScale(0.9, 0.9)
	circle.BackgroundTransparency = 1
	circle.Parent = gui
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = circle
	local line = Instance.new("UIStroke")
	line.Color = RING_COLOR
	line.Thickness = 10
	line.Parent = circle
	part.Parent = workspace
	impacts += 1
	local size = Vector3.new(RING_TO, RING_TO, 0.1)
	if GuiService.ReducedMotionEnabled then
		part.Size = size
	else
		TweenService:Create(part, TweenInfo.new(RING_GROWS), { Size = size }):Play()
	end
	TweenService:Create(line, TweenInfo.new(RING_FADES, Enum.EasingStyle.Linear), { Transparency = 1 }):Play()
	task.delay(RING_FADES, function()
		part:Destroy()
		impacts -= 1
	end)
end

local function isDome(hit: Instance): boolean
	return hit.Name == "Panel" and hit.Parent ~= nil and hit.Parent.Name == "Dome"
end

local function showImpact(folder: Instance, shot: Barrel.Shot)
	local gun, camera = shot.gun, workspace.CurrentCamera
	local part = gun and Parts.list[gun.Name]
	if not gun or not part or not camera or impacts >= MOST_IMPACTS then
		return
	end
	local isMend = part.gun ~= nil and part.gun.mend == true
	-- When it last left a mark is kept on the gun. A table with weak keys forgets guns that are still there.
	local markedAt = gun:GetAttribute("MarkedAt")
	if isMend and (not shot.mends or (typeof(markedAt) == "number" and os.clock() - markedAt < MEND_EVERY)) then
		return
	end
	local farthest = if Bursts.isOwn(gun) then math.huge else FARTHEST_IMPACT + MechSize.pulledBack(camera)
	if (shot.to - camera.CFrame.Position).Magnitude > farthest then
		return
	end
	-- The server only sends where the shot ended, so this finds the surface there. A shot into the sky finds nothing.
	local ignored: { Instance } = if gun.Parent then { gun.Parent } else {}
	local hit: RaycastResult? = nil
	if shot.lands then
		hit = Shells.under(shot.to, ignored)
	else
		local way = shot.to - gun.Position
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		params.FilterDescendantsInstances = ignored
		hit = workspace:Raycast(shot.to - way.Unit * 5, way.Unit * 10, params)
	end
	if not hit then
		return
	end
	-- It shows once the shot gets there.
	local flight = if shot.lands then 0 else ShotFx.flight(gun.Name, (shot.to - shot.from).Magnitude)
	if isDome(hit.Instance) then
		task.delay(flight, ring, hit.Position, hit.Normal)
	end
	-- Flak that went off touched nothing. Its cloud is in `Hits`.
	if shot.bursts then
		return
	end
	-- The armor shows nothing of a shot that a shield stopped. A blast still shows, like in `Hits`.
	if not shot.lands and not (part.gun and part.gun.splash) then
		local _, isOnArmor = Shields.struck(shot, hit)
		if not isOnArmor then
			return
		end
	end
	-- Only a part's own effect. `Hits` shows every other hit in the color of the gun's set.
	local source = ownTemplate(folder, gun.Name, "Impact")
	if source then
		if isMend then
			gun:SetAttribute("MarkedAt", os.clock())
		end
		task.delay(flight, burst, source, hit.Position, hit.Normal)
	end
end

local function removeCharge(effect: ChargeEffect)
	effect.root:Destroy()
	if effect.tip then
		effect.tip:Destroy()
	end
end

local function stopCharge(block: BasePart)
	local charge = charging[block]
	charging[block] = nil
	if charge and charge.effect then
		removeCharge(charge.effect)
	end
end

local function refreshCharge(mech: Model, block: BasePart)
	local isHidden = mech:GetAttribute("Armed") ~= true or mech:GetAttribute("Cloaked") == true
	if block:GetAttribute("Charging") ~= true or block.Parent ~= mech or isHidden then
		stopCharge(block)
	elseif not charging[block] then
		charging[block] = { mech = mech, effect = nil }
	end
end

-- `barrel` is the part the gun's model hangs on, and `length` is how long the gun is.
local function addCharge(source: Instance, barrel: BasePart, length: number): ChargeEffect?
	local effect = source:Clone()
	if not effect:IsA("Attachment") then
		return nil
	end
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	local spots: { [Attachment]: Vector3 } = {}
	local shown: { [Instance]: boolean } = {}
	effect.Parent = workspace.Terrain
	for _, item in effect:GetDescendants() do
		if item:IsA("Attachment") and item.Name ~= "Muzzle" then
			spots[item] = effect.WorldCFrame:PointToObjectSpace(item.WorldPosition)
		elseif item:IsA("Beam") or item:IsA("ParticleEmitter") then
			shown[item] = not isPhone or LIGHT_CHARGE[item.Name] == true
		end
	end
	local tip = effect:FindFirstChild("Muzzle")
	if not tip or not tip:IsA("Attachment") then
		return { root = effect, tip = nil, spots = spots, shown = shown }
	end
	tip.Parent = barrel
	tip.CFrame = CFrame.new(0, 0, -length / 2)
	return { root = effect, tip = tip, spots = spots, shown = shown }
end

-- Sets every part of the effect on the ground below it, and hides the ones that have none close by.
local function settle(effect: ChargeEffect, ground: Vector3, params: RaycastParams)
	effect.root.WorldCFrame = CFrame.new(ground + Vector3.yAxis * CHARGE_LIFT)
	local lost: { [Instance]: true } = {}
	for spot, offset in effect.spots do
		local above = ground + Vector3.new(offset.X, MOST_STEP, offset.Z)
		local hit = workspace:Raycast(above, -Vector3.yAxis * 2 * MOST_STEP, params)
		if hit then
			spot.WorldPosition = hit.Position + Vector3.yAxis * (offset.Y + CHARGE_LIFT)
		else
			lost[spot] = true
		end
	end
	for item, isShown in effect.shown do
		local isLost = item.Parent ~= nil and lost[item.Parent] == true
		if item:IsA("Beam") then
			local from, to = item.Attachment0, item.Attachment1
			isLost = isLost or (from ~= nil and lost[from] == true) or (to ~= nil and lost[to] == true)
		end
		-- Scrap that is already flying would cross the edge.
		if isLost and item:IsA("ParticleEmitter") and item.Enabled then
			item:Clear()
		end
		switch(item, isShown and not isLost)
	end
end

-- Keeps the effect on the ground below the gun.
local function moveCharges(folder: Instance)
	for block, charge in charging do
		local joint = block:FindFirstChild("SkinJoint")
		local aim = if joint and joint:IsA("Weld") then (joint.Part0 or block).CFrame * joint.C0 else block.CFrame
		local muzzle = aim.Position + aim.LookVector * block.Size.Z / 2
		local params = RaycastParams.new()
		params.FilterType = Enum.RaycastFilterType.Exclude
		local mechs = charge.mech.Parent
		params.FilterDescendantsInstances = if mechs then { mechs } else {}
		local ground = workspace:Raycast(muzzle, -Vector3.yAxis * FARTHEST_GROUND, params)
		if not ground or ground.Distance < CHARGE_ROOM or GuiService.ReducedMotionEnabled then
			if charge.effect then
				removeCharge(charge.effect)
				charge.effect = nil
			end
			continue
		end
		local source = if charge.effect then nil else template(folder, block.Name, "Charge")
		if source then
			local barrel = if joint and joint:IsA("Weld") then joint.Part1 else nil
			charge.effect = addCharge(source, barrel or block, block.Size.Z)
		end
		local effect = charge.effect
		if effect then
			settle(effect, ground.Position, params)
		end
	end
end

function GradeEffects.start()
	local folder = assert(ReplicatedStorage:WaitForChild("GradeEffects", math.huge))
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local watches: { [Instance]: { RBXScriptConnection } } = {}
	local function watch(mech: Instance)
		if not mech:IsA("Model") or watches[mech] then
			return
		end
		local connections: { RBXScriptConnection } = {}
		watches[mech] = connections
		local function watchGun(block: Instance)
			local part = Parts.list[block.Name]
			if part and part.gun and part.gun.charge and block:IsA("BasePart") then
				local signal = block:GetAttributeChangedSignal("Charging")
				table.insert(
					connections,
					signal:Connect(function()
						refreshCharge(mech, block)
					end)
				)
				refreshCharge(mech, block)
			end
		end
		-- A cloak or a lost part can't wait for the next check.
		local function refreshCharges()
			for _, block in mech:GetChildren() do
				if block:IsA("BasePart") then
					refreshCharge(mech, block)
				end
			end
		end
		local cloaked = mech:GetAttributeChangedSignal("Cloaked"):Connect(function()
			refreshWake(folder, mech)
			refreshCharges()
		end)
		table.insert(connections, mech:GetAttributeChangedSignal("Armed"):Connect(refreshCharges))
		local lost = mech.ChildRemoved:Connect(function(block)
			refreshWake(folder, mech)
			if block:IsA("BasePart") then
				stopCharge(block)
			end
		end)
		table.insert(connections, cloaked)
		table.insert(connections, lost)
		table.insert(connections, mech.ChildAdded:Connect(watchGun))
		for _, block in mech:GetChildren() do
			watchGun(block)
		end
	end
	Missiles.listen(function(shot)
		showImpact(folder, shot)
	end)
	Stomp.listen(function(block, sole)
		showStep(folder, block, sole)
	end)
	mechs.ChildAdded:Connect(watch)
	mechs.ChildRemoved:Connect(function(mech)
		for _, connection in watches[mech] or {} do
			connection:Disconnect()
		end
		watches[mech] = nil
		if mech:IsA("Model") then
			removeWake(mech)
		end
		for block, charge in table.clone(charging) do
			if charge.mech == mech then
				stopCharge(block)
			end
		end
	end)
	RunService.PreRender:Connect(function()
		moveCharges(folder)
		moveWakes()
	end)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	task.spawn(function()
		local shown = assert(ReplicatedStorage:WaitForChild("Shots", math.huge))
		if shown:IsA("UnreliableRemoteEvent") then
			shown.OnClientEvent:Connect(function(shots: { Barrel.Shot })
				for _, shot in shots do
					local part = shot.gun and Parts.list[shot.gun.Name]
					if part and part.gun and part.gun.fly then
						-- It shows its hit when it gets there.
						continue
					elseif shot.lands then
						task.delay(shot.lands, showImpact, folder, shot)
					else
						showImpact(folder, shot)
					end
				end
			end)
		end
	end)
	while true do
		for _, mech in mechs:GetChildren() do
			if mech:IsA("Model") then
				refreshWake(folder, mech)
			end
		end
		task.wait(CHECK_EVERY)
	end
end

return GradeEffects
