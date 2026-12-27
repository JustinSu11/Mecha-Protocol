--!strict
-- Shows what abilities and losses do to a mech, on every device: the crack of a blink at both ends, the shell of an
-- EMP and the arcs on the mechs it jammed, the skin of light of a cloak going on and off, sparks where a part breaks
-- off, and the blast of a mech that explodes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Ability = require(Shared:WaitForChild("Ability"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local Parts = require(Shared:WaitForChild("Parts"))
local ShotFx = require(Shared:WaitForChild("ShotFx"))
local Bursts = require(script.Parent:WaitForChild("Bursts"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local LookShows = require(script.Parent:WaitForChild("LookShows"))

local AbilityEffects = {}

-- Where a mech was one picture ago, and its middle and height. Its middle is counted from its pivot.
type Place = { pivot: CFrame, middle: Vector3, height: number }

-- The effects are made for a mech this tall, in studs.
local HEIGHT = 100
-- Seconds until a blinking mech has arrived on this device.
local ARRIVES = 0.12
-- Seconds between two arcs on a jammed mech.
local ARC_EVERY = 0.4
-- A mech that exploded was this close to the blast, in studs.
local SAME_SPOT = 20
-- Seconds that the place of a mech is kept after it is gone, for the blast that follows.
local KEPT = 2
local UP = CFrame.lookAlong(Vector3.zero, Vector3.yAxis, Vector3.xAxis)

local places: { [Model]: Place } = {}
local random = Random.new()

-- Measures a mech. This is too slow for every picture.
local function measure(mech: Model): Place
	local box, size = mech:GetBoundingBox()
	local pivot = mech:GetPivot()
	return { pivot = pivot, middle = pivot:PointToObjectSpace(box.Position), height = size.Y }
end

local function middleOf(place: Place): Vector3
	return place.pivot * place.middle
end

-- The ID of the mech's part with an ability. A valid build has at most one.
local function carried(mech: Model): string?
	for _, block in mech:GetChildren() do
		if Ability.of({ block.Name }) then
			return block.Name
		end
	end
	return nil
end

-- `from` is where its pivot was before the jump.
local function blink(mech: Model, from: CFrame, middle: Vector3, height: number)
	task.wait(ARRIVES)
	if not mech.Parent or mech:GetAttribute("Cloaked") == true then
		return
	end
	local left, here = from * middle, mech:GetPivot() * middle
	local scale = height / HEIGHT
	Bursts.play("BlinkOut", UP + left, scale, { to = here, floor = Bursts.floor(left) })
	Bursts.play("BlinkIn", UP + here, scale, { floor = Bursts.floor(here) })
	GameSounds.play("Blink", here)
end

local function used(mech: Model)
	local id, place = carried(mech), places[mech]
	local ability = id and Parts.list[id].ability
	if not id or not ability or not place then
		return
	end
	if ability.name == "Blink" then
		local from = mech:GetAttribute("BlinkFrom")
		if typeof(from) == "CFrame" then
			blink(mech, from, place.middle, place.height)
		end
	elseif ability.name == "Emp" then
		local middle = middleOf(place)
		local scale = (ability.far + MechSize.beyond(mech)) / 200
		Bursts.play("Emp", UP + middle, scale, { floor = Bursts.floor(middle) })
		GameSounds.play("Emp", middle)
	end
end

-- A cloaking part going on or off. Only going on is heard.
local function cloaked(mech: Model, isOn: boolean)
	local place = measure(mech)
	local middle = middleOf(place)
	Bursts.play(if isOn then "CloakOn" else "CloakOff", UP + middle, place.height / HEIGHT)
	if isOn then
		GameSounds.play("CloakOn", middle)
	end
end

-- Watches a mech's cloaking part. `CloakSeen` is only set by that part, which tells it from the passive. It can arrive
-- or go a moment before or after `Cloaked`, so both are read once both had the time to.
local function watchCloak(mech: Model): { RBXScriptConnection }
	local function isCloaking(): boolean
		return mech:GetAttribute("Cloaked") == true and mech:GetAttribute("CloakSeen") ~= nil
	end
	-- A mech that arrives here cloaked shows nothing: that would give it away.
	local isOn = isCloaking()
	local function check()
		if not isOn and mech.Parent and isCloaking() then
			isOn = true
			cloaked(mech, true)
		elseif isOn and mech:GetAttribute("Cloaked") ~= true then
			isOn = false
			if mech.Parent then
				cloaked(mech, false)
			end
		end
	end
	local function later()
		task.defer(check)
	end
	return {
		mech:GetAttributeChangedSignal("Cloaked"):Connect(later),
		mech:GetAttributeChangedSignal("CloakSeen"):Connect(later),
	}
end

-- Measures every mech again, and puts one arc somewhere on each one whose weapons are jammed.
local function arc(mechs: Instance)
	local now = workspace:GetServerTimeNow()
	for _, mech in mechs:GetChildren() do
		if not mech:IsA("Model") or not mech.PrimaryPart then
			continue
		end
		places[mech] = measure(mech)
		local jammed = mech:GetAttribute("JammedUntil")
		if typeof(jammed) ~= "number" or jammed <= now then
			continue
		end
		-- The player's own cloak hides nothing from them.
		local isOwn = mech.Name == tostring(Players.LocalPlayer.UserId)
		if mech:GetAttribute("Cloaked") == true and not isOwn then
			continue
		end
		local box, size = mech:GetBoundingBox()
		local offset =
			Vector3.new(random:NextNumber(-0.4, 0.4), random:NextNumber(-0.3, 0.4), random:NextNumber(-0.4, 0.4))
		Bursts.play("Jammed", UP + box * (size * offset), math.max(size.X, size.Y, size.Z) / 60)
		GameSounds.play("Jammed", box * (size * offset))
	end
end

-- The server marks an exploding mech with one of Roblox's own explosions, which is far too small for a mech. This
-- hides it and plays ours in its place.
local function blast(explosion: Explosion)
	local at, height = explosion.Position, HEIGHT
	local wreck: Model? = nil
	for mech, place in places do
		if (place.pivot.Position - at).Magnitude <= SAME_SPOT then
			at, height, wreck = middleOf(place), place.height, mech
			break
		end
	end
	-- Mechs rarely explode, and whoever shot one from afar has to see it.
	if Bursts.show(ShotFx.hits.Wreck, UP + at, height / HEIGHT, { floor = Bursts.floor(at), always = true }) then
		explosion.Visible = false
	end
	GameSounds.play("Explode", at)
	if wreck and wreck.Name == tostring(Players.LocalPlayer.UserId) then
		GameSounds.play("Wrecked")
	end
	if wreck then
		LookShows.wreck(wreck, at, height / HEIGHT)
	end
end

function AbilityEffects.start()
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local watches: { [Instance]: { RBXScriptConnection } } = {}
	local function watch(mech: Instance)
		if not mech:IsA("Model") or watches[mech] then
			return
		end
		watches[mech] = {
			mech:GetAttributeChangedSignal("AbilityUses"):Connect(function()
				used(mech)
			end),
			mech.ChildRemoved:Connect(function(block)
				-- A part that broke off lies loose in the world. One that went with its mech is nowhere.
				if block:IsA("BasePart") and block.Parent == workspace then
					Bursts.show(ShotFx.hits.Slug, UP + block.Position, 1)
					GameSounds.play("PartBreak", block.Position)
				end
			end),
		}
		for _, connection in watchCloak(mech) do
			table.insert(watches[mech], connection)
		end
	end
	mechs.ChildAdded:Connect(watch)
	mechs.ChildRemoved:Connect(function(mech)
		for _, connection in watches[mech] or {} do
			connection:Disconnect()
		end
		watches[mech] = nil
		if mech:IsA("Model") then
			task.delay(KEPT, function()
				places[mech] = nil
			end)
		end
	end)
	for _, mech in mechs:GetChildren() do
		watch(mech)
	end
	workspace.ChildAdded:Connect(function(child)
		if child:IsA("Explosion") then
			blast(child)
		end
	end)
	-- A mech is gone when its blast is seen, so this keeps where it last was.
	RunService.PreRender:Connect(function()
		for mech, place in places do
			if mech.Parent == mechs then
				place.pivot = mech:GetPivot()
			end
		end
	end)
	while true do
		arc(mechs)
		task.wait(ARC_EVERY)
	end
end

return AbilityEffects
