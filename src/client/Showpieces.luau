--!strict
-- Picks which showpieces move: the parts that have a full model with bones and an effect of their own ("Showpieces" in
-- docs/DESIGN.md). Only the closest few do, whatever part they are, so a crowd of mechs costs no more than a few. All others show
-- their light model.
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

local wanted: { [BasePart]: Near } = {}
local looked = -math.huge

local function look(mechs: Instance): { [BasePart]: Near }
	local near: { Near } = {}
	local camera = workspace.CurrentCamera
	local isPhone = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	for _, mech in if camera then mechs:GetChildren() else {} do
		if not mech:IsA("Model") or mech:GetAttribute("Cloaked") == true then
			continue
		end
		for _, block in WorkingParts.of(mech) do
			-- Until its own models are in the place, the part borrows the one of the first design.
			local skin = if IDS[block.Name] and FullSkin.has(block.Name) then block:FindFirstChild("Skin") else nil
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
		return a.distance < b.distance
	end)
	local found: { [BasePart]: Near } = {}
	local full, light = 0, 0
	for _, each in near do
		if each.isLight and light < MOST_LIGHT then
			light += 1
			found[each.block] = each
		elseif not each.isLight and full < MOST then
			full += 1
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
