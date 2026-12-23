--!strict
-- Picks which showpieces move: the parts that have a full model with bones and an effect of their own ("Showpieces" in
-- docs/DESIGN.md), and the parts whose effect plays on the model that every mech carries. Only the closest few do, whatever part they
-- are, so a crowd of mechs costs no more than a few. All others show their model at rest.
local GuiService = game:GetService("GuiService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Detail = require(Shared:WaitForChild("Detail"))
local FullSkin = require(script.Parent:WaitForChild("FullSkin"))
local LightningDragon = require(Shared:WaitForChild("LightningDragon"))
local ShowpieceScenes = require(Shared:WaitForChild("ShowpieceScenes"))
local WorkingParts = require(script.Parent:WaitForChild("WorkingParts"))

local Showpieces = {}

-- Seconds until the next look at which ones are close.
Showpieces.CHECK_EVERY = 0.25
-- Seconds between two frames of one that is light.
Showpieces.LIGHT_EVERY = 1 / 20

export type Near = { block: BasePart, mech: Model, skin: Model, distance: number, isLight: boolean }

local IDS = { [LightningDragon.ID] = true }
for id in ShowpieceScenes do
	IDS[id] = true
end
-- The most that move at once, on a computer and on a phone or further away.
local MOST, MOST_LIGHT = 3, 1
-- The same for the plain ones, which only add a few lights and soft pictures.
local MOST_PLAIN, MOST_PLAIN_LIGHT = 8, 3

-- Whether the place has what this part needs. Until its own models are there, a part borrows the one of the first design.
function Showpieces.isReady(id: string): boolean
	local scene = ShowpieceScenes[id]
	if not scene or not scene.plain then
		return FullSkin.has(id)
	end
	local models = ReplicatedStorage:FindFirstChild("PartModels")
	return models ~= nil and models:FindFirstChild(id) ~= nil and (not scene.needsFull or FullSkin.has(id))
end

-- One that moves already counts as closer, so two at the same distance don't take turns. Laying a fine model over a part costs time.
local KEEPS = 0.75

local wanted: { [BasePart]: Near } = {}
local looked = -math.huge

local function rank(near: Near): number
	return if wanted[near.block] then near.distance * KEEPS else near.distance
end

local function look(mechs: Instance): { [BasePart]: Near }
	local near: { Near } = {}
	local camera = workspace.CurrentCamera
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, mech in if camera then mechs:GetChildren() else {} do
		if not mech:IsA("Model") or mech:GetAttribute("Cloaked") == true then
			continue
		end
		for _, block in WorkingParts.of(mech) do
			local skin = if IDS[block.Name] and Showpieces.isReady(block.Name)
				then block:FindFirstChild("Skin")
				else nil
			if not skin or not skin:IsA("Model") then
				continue
			end
			local distance = (block.Position - camera.CFrame.Position).Magnitude
			local now = wanted[block]
			local was = if now then (if now.isLight then "Light" else "Full") else nil
			local strength = Detail.wake(distance, isPhone, GuiService.ReducedMotionEnabled, was)
			if strength then
				table.insert(near, {
					block = block,
					mech = mech,
					skin = skin,
					distance = distance,
					isLight = strength == "Light",
				})
			end
		end
	end
	table.sort(near, function(a: Near, b: Near): boolean
		return rank(a) < rank(b)
	end)
	local found: { [BasePart]: Near } = {}
	local counts: { [string]: number } = { Full = 0, Light = 0, Plain = 0, PlainLight = 0 }
	local most: { [string]: number } =
		{ Full = MOST, Light = MOST_LIGHT, Plain = MOST_PLAIN, PlainLight = MOST_PLAIN_LIGHT }
	for _, each in near do
		local scene = ShowpieceScenes[each.block.Name]
		local kind = if scene and scene.plain
			then (if each.isLight then "PlainLight" else "Plain")
			else (if each.isLight then "Light" else "Full")
		if counts[kind] < most[kind] then
			counts[kind] += 1
			found[each.block] = each
		end
	end
	return found
end

-- The ones that move now. Every kind of showpiece asks, and only the first one to ask looks again.
function Showpieces.near(mechs: Instance): { [BasePart]: Near }
	local clock = os.clock()
	if clock - looked >= Showpieces.CHECK_EVERY / 2 then
		looked = clock
		wanted = look(mechs)
	end
	return wanted
end

return Showpieces
