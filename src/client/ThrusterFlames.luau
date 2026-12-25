--!strict
-- Thrusters burn while they push their mech: a flame out of the back of each one that fires, on every screen.
-- Built from Roblox's own particle pictures, so it needs no uploads. Looks only.
-- The layers follow the eight in AGENTS.md. Contact is left out on purpose: a thruster is usually far off the ground,
-- and looking for the ground under every one each frame costs more than it shows.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local EffectColor = require(Shared:WaitForChild("EffectColor"))
local Parts = require(Shared:WaitForChild("Parts"))
local ShowpieceScenes = require(Shared:WaitForChild("ShowpieceScenes"))
local Nearby = require(script.Parent:WaitForChild("Nearby"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local ThrusterFlames = {}

local FIRE = "rbxasset://textures/particles/fire_main.dds"
local SMOKE = "rbxasset://textures/particles/smoke_main.dds"
local SPARK = "rbxasset://textures/particles/sparkles_main.dds"
-- A Junk-Grade thruster is this wide, in studs. Wider ones get a bigger flame.
local USUAL_WIDTH = 12
-- What phones show of a flame, so many mechs on screen stay smooth.
local ON_PHONES: { [string]: boolean } = { Core = true, Flame = true, Light = true }

type Layer = {
	name: string,
	picture: string,
	-- Start and end color, start and end size in studs, and how clear it starts and ends, from 0 to 1.
	colors: { Color3 },
	sizes: { number },
	clear: { number },
	-- Seconds it lives, studs per second it flies out of the back, and how many a second.
	lives: number,
	speed: number,
	rate: number,
	-- How far from straight back it may fly, in degrees, how much it glows, and how far in front it is drawn.
	spread: number,
	glow: number,
	front: number,
}

local LAYERS: { Layer } = {
	-- The core: a white-hot point in the nozzle.
	{
		name = "Core",
		picture = FIRE,
		colors = { Color3.fromRGB(255, 255, 235), Color3.fromRGB(255, 214, 120) },
		sizes = { 3, 1 },
		clear = { 0, 0.4 },
		lives = 0.08,
		speed = 25,
		rate = 60,
		spread = 0,
		glow = 1,
		front = 2,
	},
	-- The body: the orange flame.
	{
		name = "Flame",
		picture = FIRE,
		colors = { Color3.fromRGB(255, 170, 60), Color3.fromRGB(230, 70, 20) },
		sizes = { 5, 1.5 },
		clear = { 0.1, 1 },
		lives = 0.25,
		speed = 60,
		rate = 70,
		spread = 6,
		glow = 1,
		front = 1,
	},
	-- The dark copy behind the flame, so it shows against a bright sky.
	{
		name = "Shadow",
		picture = FIRE,
		colors = { Color3.fromRGB(80, 30, 10), Color3.fromRGB(40, 20, 10) },
		sizes = { 6, 2 },
		clear = { 0.55, 1 },
		lives = 0.25,
		speed = 55,
		rate = 30,
		spread = 8,
		glow = 0,
		front = -1,
	},
	-- Motion: fast streaks that show which way it pushes.
	{
		name = "Streaks",
		picture = SPARK,
		colors = { Color3.fromRGB(255, 220, 150), Color3.fromRGB(255, 120, 40) },
		sizes = { 1.2, 0.2 },
		clear = { 0, 1 },
		lives = 0.15,
		speed = 140,
		rate = 40,
		spread = 4,
		glow = 1,
		front = 2,
	},
	-- Debris: a few embers that fly off to the sides.
	{
		name = "Embers",
		picture = SPARK,
		colors = { Color3.fromRGB(255, 200, 90), Color3.fromRGB(200, 60, 20) },
		sizes = { 0.6, 0.1 },
		clear = { 0, 1 },
		lives = 0.6,
		speed = 35,
		rate = 10,
		spread = 30,
		glow = 1,
		front = 0,
	},
	-- The tail: smoke that spreads and fades.
	{
		name = "Smoke",
		picture = SMOKE,
		colors = { Color3.fromRGB(90, 85, 80), Color3.fromRGB(60, 58, 55) },
		sizes = { 4, 12 },
		clear = { 0.6, 1 },
		lives = 1.2,
		speed = 20,
		rate = 12,
		spread = 15,
		glow = 0,
		front = -2,
	},
}

-- The flame on each thruster, by its block.
local flames: { [BasePart]: Attachment } = {}
setmetatable(flames, { __mode = "k" })

-- The color a flame gets instead of orange: the one the player gave the part's effects, or that of the flame the part has
-- anyway, so that a blue flame isn't covered by an orange one.
local function colorOf(block: BasePart): { number }?
	local picked = EffectColor.of(block:GetAttribute(EffectColor.ATTRIBUTE))
	local scene = ShowpieceScenes[block.Name]
	return picked or if scene and scene.burns then scene.colors(nil)[scene.burns] else nil
end

-- A color of the flame, or the same shade of `picked`.
local function shade(color: Color3, picked: { number }?): Color3
	if not picked then
		return color
	end
	local made = EffectColor.tint({ color.R * 255, color.G * 255, color.B * 255 }, picked)
	return Color3.fromRGB(made[1], made[2], made[3])
end

local function emitter(layer: Layer, scale: number, picked: { number }?): ParticleEmitter
	local made = Instance.new("ParticleEmitter")
	made.Name = layer.name
	made.Texture = layer.picture
	made.Color = ColorSequence.new(shade(layer.colors[1], picked), shade(layer.colors[2], picked))
	made.Size = NumberSequence.new(layer.sizes[1] * scale, layer.sizes[2] * scale)
	made.Transparency = NumberSequence.new(layer.clear[1], layer.clear[2])
	made.Lifetime = NumberRange.new(layer.lives * 0.8, layer.lives * 1.2)
	made.Speed = NumberRange.new(layer.speed * scale * 0.8, layer.speed * scale)
	made.Rate = layer.rate
	made.SpreadAngle = Vector2.new(layer.spread, layer.spread)
	made.LightEmission = layer.glow
	made.ZOffset = layer.front
	-- Out of the back of the thruster, which pushes the other way.
	made.EmissionDirection = Enum.NormalId.Back
	made.Rotation = NumberRange.new(0, 360)
	made.Enabled = false
	return made
end

local function light(nozzle: Attachment, on: boolean)
	for _, item in nozzle:GetChildren() do
		if (item:IsA("ParticleEmitter") or item:IsA("PointLight")) and item.Enabled ~= on then
			item.Enabled = on
		end
	end
end

-- Puts a flame, unlit, on the back of a thruster. It hangs on the model, so it rides along when the body bounces.
local function flameOn(block: BasePart): Attachment
	local skin = block:FindFirstChild("Skin")
	local parent = if skin and skin:IsA("Model") and skin.PrimaryPart then skin.PrimaryPart else block
	local scale = block.Size.X / USUAL_WIDTH
	local picked = colorOf(block)
	local nozzle = Instance.new("Attachment")
	nozzle.Name = "ThrusterFlame"
	-- The model's root is where the block is, so this is the middle of the block's back.
	nozzle.CFrame = CFrame.new(0, 0, block.Size.Z / 2)
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, layer in LAYERS do
		if not isPhone or ON_PHONES[layer.name] then
			emitter(layer, scale, picked).Parent = nozzle
		end
	end
	-- Light on what is nearby.
	local glow = Instance.new("PointLight")
	glow.Name = "Light"
	glow.Color = shade(Color3.fromRGB(255, 150, 60), picked)
	glow.Range = math.min(20 * scale, 60)
	glow.Brightness = 3
	glow.Enabled = false
	glow.Parent = nozzle
	nozzle.Parent = parent
	flames[block] = nozzle
	-- A thruster that breaks off goes out.
	block:GetPropertyChangedSignal("Parent"):Once(function()
		light(nozzle, false)
	end)
	return nozzle
end

function ThrusterFlames.start()
	local own = tostring(Players.LocalPlayer.UserId)
	Nearby.animate(function(mech)
		-- A cloak hides the flames from other players.
		local isHidden = mech:GetAttribute("Cloaked") == true and mech.Name ~= own
		local thrusting = mech:GetAttribute("Thrusting")
		local pushes = if typeof(thrusting) == "Vector3" and not isHidden then thrusting else Vector3.zero
		local lifts = mech:GetAttribute("Lifting") == true and not isHidden
		local root = mech.PrimaryPart
		for _, block in WorkingParts.of(mech) do
			local part = Parts.list[block.Name]
			if not part or not part.thrust or not block:IsA("BasePart") then
				continue
			end
			-- A flyer holds its height without the thrusters that push it along.
			local way = if root then root.CFrame:VectorToObjectSpace(block.CFrame.LookVector) else Vector3.zero
			local on = if way.Y > 0.5 then lifts else way:Dot(pushes) > 0.5
			local nozzle = flames[block]
			if nozzle and nozzle.Parent == nil then
				nozzle = nil
			end
			if not nozzle and on then
				nozzle = flameOn(block)
			end
			if nozzle then
				light(nozzle, on)
			end
		end
	end)
end

return ThrusterFlames
