--!strict
-- Rotors blow the dust under them away over the ground, in the color of that ground. Looks only, on every screen.
-- It looks like the dust of a mech's steps in Stomp, but it keeps coming and hugs the ground.
-- Of the eight layers in AGENTS.md this has the body, motion, contact, debris and tail. Moving air has no bright core and
-- no light, and thin dust with a dark copy behind it looks like smoke.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local MechSize = require(Shared:WaitForChild("MechSize"))
local HoverAir = require(Shared:WaitForChild("HoverAir"))
local Parts = require(Shared:WaitForChild("Parts"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local HoverDust = {}

-- Puffs a second for a whole mech, however many rotors it has, so 32 mechs stay smooth. Phones and distant mechs get fewer.
local PUFFS: { [string]: number } = { Full = 55, Light = 24 }
-- Bits of dirt that fly out with each puff. Only up close, never on phones.
local BITS = 1
-- The dust of a step, and spray over water. The ground's own color is mixed with it.
local DUST, SPRAY = Color3.fromRGB(150, 135, 115), Color3.fromRGB(205, 218, 225)
local MIXED = 0.35
-- How much lighter than the ground dust is. In the ground's own color it can't be seen, as in Studio on 2026-12-22.
local PALER = 0.25
-- How much of a new color each puff takes on, so a patch of rock doesn't make the whole cloud flicker.
local BLEND = 0.15
-- How far above the ground a puff starts, and how far it points up from the ground, in studs and radians.
local ABOVE, UP = 2, math.rad(8)

type Cloud = {
	spot: Attachment,
	puffs: ParticleEmitter,
	bits: ParticleEmitter,
	color: Color3?,
	-- Puffs that are due, and the number of the last one.
	due: number,
	index: number,
}
local clouds: { [Model]: Cloud } = {}

local function point(when: number, value: number): NumberSequenceKeypoint
	return NumberSequenceKeypoint.new(when, value)
end

local function emitter(name: string, picture: string): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = name
	made.Enabled = false
	made.Texture = picture
	made.EmissionDirection = Enum.NormalId.Front
	made.LightInfluence = 1
	made.Rotation = NumberRange.new(0, 360)
	return made
end

local function cloudOf(mech: Model, root: BasePart): Cloud
	local was = clouds[mech]
	if was then
		return was
	end
	local spot = Instance.new("Attachment")
	spot.Name = "HoverDust"
	-- Fast at the rotor, then slower and wider until it is gone.
	-- Thin on purpose: Justin saw bigger, thicker puffs on 2026-12-22 and asked for lighter dust.
	local puffs = emitter("Puffs", "rbxasset://textures/particles/smoke_main.dds")
	puffs.Transparency = NumberSequence.new({ point(0, 0.8), point(0.1, 0.4), point(0.5, 0.75), point(1, 1) })
	puffs.Size = NumberSequence.new({ point(0, 4.25), point(0.3, 15.3), point(1, 32.3) })
	puffs.Lifetime = NumberRange.new(0.9, 1.7)
	puffs.Speed = NumberRange.new(70, 110)
	puffs.SpreadAngle = Vector2.new(12, 8)
	puffs.Drag = 2.5
	puffs.Acceleration = Vector3.new(0, 6, 0)
	puffs.RotSpeed = NumberRange.new(-40, 40)
	puffs.Parent = spot
	local bits = emitter("Bits", "rbxasset://textures/particles/sparkles_main.dds")
	bits.Transparency = NumberSequence.new({ point(0, 0.1), point(0.7, 0.2), point(1, 1) })
	bits.Size = NumberSequence.new({ point(0, 1.2), point(1, 0.8) })
	bits.Lifetime = NumberRange.new(0.4, 0.8)
	bits.Speed = NumberRange.new(60, 100)
	bits.SpreadAngle = Vector2.new(16, 12)
	bits.Drag = 1.5
	bits.Acceleration = Vector3.new(0, -50, 0)
	bits.Parent = spot
	spot.Parent = root
	local made: Cloud = { spot = spot, puffs = puffs, bits = bits, due = 0, index = 0 }
	clouds[mech] = made
	mech.Destroying:Once(function()
		clouds[mech] = nil
	end)
	return made
end

local function colorOf(hit: RaycastResult): Color3
	if hit.Material == Enum.Material.Water then
		return SPRAY
	end
	local ground = if hit.Instance:IsA("Terrain")
		then hit.Instance:GetMaterialColor(hit.Material)
		else (hit.Instance :: BasePart).Color
	return ground:Lerp(DUST, MIXED):Lerp(Color3.new(1, 1, 1), PALER)
end

-- One puff from the ground at the edge of a rotor, out along the ground.
local function blow(mech: Model, root: BasePart, cloud: Cloud, block: BasePart, params: RaycastParams, isFull: boolean)
	local x, z = HoverAir.spot(cloud.index, math.max(block.Size.X, block.Size.Z))
	local out = Vector3.new(x, 0, z)
	local from = block.Position + out
	local height, floats = mech:GetAttribute("Height"), mech:GetAttribute("HoverGap")
	-- A mech on nothing but rotors and wings floats on the air under its lowest block, wherever its rotors sit.
	local lowest = block.Position.Y - block.Size.Y / 2
	if typeof(height) == "number" and typeof(floats) == "number" and floats > 0 then
		lowest = math.min(lowest, root.Position.Y - height)
	end
	local far = block.Position.Y - lowest + HoverAir.MOST_GAP
	local hit = workspace:Raycast(from, Vector3.yAxis * -far, params)
	if not hit then
		return
	end
	local velocity = root.AssemblyLinearVelocity
	local speed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
	-- Less air makes fewer puffs, never fainter ones, because a change would show on the puffs that already fly.
	if math.random() >= HoverAir.strength(lowest - hit.Position.Y, speed) then
		return
	end
	local color = colorOf(hit)
	local now = if cloud.color then cloud.color:Lerp(color, BLEND) else color
	cloud.color = now
	cloud.puffs.Color = ColorSequence.new(now)
	cloud.bits.Color = ColorSequence.new(now:Lerp(Color3.new(), 0.4))
	local along = (out - hit.Normal * out:Dot(hit.Normal)).Unit
	cloud.spot.WorldCFrame = CFrame.lookAlong(
		hit.Position + hit.Normal * ABOVE,
		along * math.cos(UP) + hit.Normal * math.sin(UP),
		hit.Normal
	)
	cloud.puffs:Emit(1)
	if isFull then
		cloud.bits:Emit(BITS)
	end
end

function HoverDust.start()
	local own = tostring(Players.LocalPlayer.UserId)
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { assert(workspace:WaitForChild("Mechs", math.huge)) }
	params.RespectCanCollide = true
	local rotors: { BasePart } = {}
	Nearby.animate(function(mech, root, seconds)
		local camera = workspace.CurrentCamera
		-- On a lift it doesn't fly by itself. Dust would give a cloaked mech away to other players.
		if not camera or root.Anchored or mech:GetAttribute("Cloaked") == true and mech.Name ~= own then
			return
		end
		table.clear(rotors)
		for _, block in WorkingParts.of(mech) do
			if Parts.jobs[block.Name] == "Rotor" then
				table.insert(rotors, block)
			end
		end
		if #rotors == 0 then
			return
		end
		local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
		local distance = (root.Position - camera.CFrame.Position).Magnitude
		local detail = Detail.wake(MechSize.looksAway(mech, distance), isPhone, GuiService.ReducedMotionEnabled, nil)
		if not detail then
			return
		end
		local cloud = cloudOf(mech, root)
		cloud.due = math.min(cloud.due + PUFFS[detail] * seconds, 3)
		-- One puff in each frame, because an emitter can only be in one place in a frame.
		if cloud.due >= 1 then
			cloud.due -= 1
			cloud.index += 1
			blow(mech, root, cloud, rotors[cloud.index % #rotors + 1], params, detail == "Full")
		end
	end)
end

return HoverDust
