--!strict
-- Reads an outfit off a pilot's HumanoidDescription and puts one on it. See Outfit.
local Outfit = require("./Outfit")

local OutfitBody = {}

-- One accessory, as Roblox lists it.
type Worn = {
	AssetId: number,
	AccessoryType: Enum.AccessoryType,
	IsLayered: boolean,
	Order: number?,
	Puffiness: number?,
}

local slotOf: { [string]: string } = {}
for name, slot in Outfit.SLOTS do
	if slot.accessory then
		slotOf[slot.accessory] = name
	end
end
local typeOf: { [string]: Enum.AccessoryType } = {}
for _, item in Enum.AccessoryType:GetEnumItems() do
	typeOf[item.Name] = item
end

-- The ids of everything that isn't an accessory, by slot. Zero is nothing.
local function readIds(from: HumanoidDescription): { [string]: number }
	return {
		Head = from.Head,
		Torso = from.Torso,
		LeftArm = from.LeftArm,
		RightArm = from.RightArm,
		LeftLeg = from.LeftLeg,
		RightLeg = from.RightLeg,
		Face = from.Face,
		MoodAnimation = from.MoodAnimation,
		Shirt = from.Shirt,
		Pants = from.Pants,
		TShirt = from.GraphicTShirt,
		ClimbAnimation = from.ClimbAnimation,
		FallAnimation = from.FallAnimation,
		IdleAnimation = from.IdleAnimation,
		JumpAnimation = from.JumpAnimation,
		RunAnimation = from.RunAnimation,
		SwimAnimation = from.SwimAnimation,
		WalkAnimation = from.WalkAnimation,
	}
end

local function writeIds(to: HumanoidDescription, ids: { [string]: number })
	to.Head = ids.Head or 0
	to.Torso = ids.Torso or 0
	to.LeftArm = ids.LeftArm or 0
	to.RightArm = ids.RightArm or 0
	to.LeftLeg = ids.LeftLeg or 0
	to.RightLeg = ids.RightLeg or 0
	to.Face = ids.Face or 0
	to.MoodAnimation = ids.MoodAnimation or 0
	to.Shirt = ids.Shirt or 0
	to.Pants = ids.Pants or 0
	to.GraphicTShirt = ids.TShirt or 0
	to.ClimbAnimation = ids.ClimbAnimation or 0
	to.FallAnimation = ids.FallAnimation or 0
	to.IdleAnimation = ids.IdleAnimation or 0
	to.JumpAnimation = ids.JumpAnimation or 0
	to.RunAnimation = ids.RunAnimation or 0
	to.SwimAnimation = ids.SwimAnimation or 0
	to.WalkAnimation = ids.WalkAnimation or 0
end

function OutfitBody.read(description: HumanoidDescription): Outfit.Outfit
	local pieces: { Outfit.Piece } = {}
	for _, item in description:GetAccessories(true) do
		local slot = slotOf[item.AccessoryType.Name]
		if slot and Outfit.isId(item.AssetId) then
			table.insert(pieces, { slot = slot, id = item.AssetId })
		end
	end
	for slot, id in readIds(description) do
		if Outfit.isId(id) then
			table.insert(pieces, { slot = slot, id = id })
		end
	end
	-- The same avatar always reads the same way.
	table.sort(pieces, function(a: Outfit.Piece, b: Outfit.Piece): boolean
		return if a.slot ~= b.slot then a.slot < b.slot else a.id < b.id
	end)
	-- Through `wear`, so it never holds more of a kind than an outfit can.
	return Outfit.wear({ pieces = {} }, pieces)
end

-- A copy of `own`, the player's Roblox avatar, that wears the outfit. It keeps the avatar's size, and where the player
-- moved an accessory of their own.
function OutfitBody.dress(own: HumanoidDescription, outfit: Outfit.Outfit): HumanoidDescription
	local dressed = own:Clone()
	-- An entry of theirs also says how they moved it, so it is passed on whole.
	local moved: { [number]: Worn } = {}
	for _, item in own:GetAccessories(true) do
		moved[item.AssetId] = item
	end
	local ids: { [string]: number } = {}
	local accessories: { Worn } = {}
	for _, piece in outfit.pieces do
		local slot = Outfit.SLOTS[piece.slot]
		if slot.accessory then
			table.insert(accessories, moved[piece.id] or {
				AssetId = piece.id,
				AccessoryType = typeOf[slot.accessory],
				IsLayered = slot.order ~= nil,
				Order = slot.order,
			})
		else
			ids[piece.slot] = piece.id
		end
	end
	writeIds(dressed, ids)
	dressed:SetAccessories(accessories, true)
	-- The shape belongs to the head of their own avatar.
	if dressed.Head ~= own.Head then
		for _, part in dressed:GetChildren() do
			if part:IsA("BodyPartDescription") and part.BodyPart == Enum.BodyPart.Head then
				part.HeadShape = ""
			end
		end
	end
	if outfit.skin then
		local color = Color3.fromHex(outfit.skin)
		dressed.HeadColor, dressed.TorsoColor = color, color
		dressed.LeftArmColor, dressed.RightArmColor = color, color
		dressed.LeftLegColor, dressed.RightLegColor = color, color
	end
	return dressed
end

return OutfitBody
