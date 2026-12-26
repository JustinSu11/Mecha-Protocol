--!strict
-- What a pilot wears: things from Roblox's Marketplace, by the place on the body they go to. Everything here is plain
-- data, so the save, the share codes and both sides of the remote use the same text. OutfitBody puts it on a pilot.
local Outfit = {}

export type Group = "Body" | "Clothes" | "Accessories" | "Animations"
-- `accessory` is the name in Enum.AccessoryType of what Roblox counts as one. `most` is how many of it a pilot wears at
-- once. What fits itself to the body has an `order`, and a higher one goes over the others.
export type Slot = { group: Group, accessory: string?, most: number, order: number? }
-- One thing: Roblox's id, and the bundle it was picked from, because bodies and animations are only sold as a whole.
export type Piece = { slot: string, id: number, bundle: number? }
-- `skin` is the color of the whole body as hex, or nothing for the one of their Roblox avatar.
export type Outfit = { pieces: { Piece }, skin: string? }
-- One line of what they wear. `bundle` is what to buy, if it is known, and else the first piece is.
export type Row = { key: string, group: Group, pieces: { Piece }, bundle: number? }

local FEW, ONE = 3, 1

-- By the names of Enum.AvatarAssetType, which is what the Marketplace calls each kind.
Outfit.SLOTS = {
	Head = { group = "Body", most = ONE },
	Torso = { group = "Body", most = ONE },
	LeftArm = { group = "Body", most = ONE },
	RightArm = { group = "Body", most = ONE },
	LeftLeg = { group = "Body", most = ONE },
	RightLeg = { group = "Body", most = ONE },
	Face = { group = "Body", most = ONE },
	MoodAnimation = { group = "Body", most = ONE },
	EyebrowAccessory = { group = "Body", accessory = "Eyebrow", most = ONE, order = 10 },
	EyelashAccessory = { group = "Body", accessory = "Eyelash", most = ONE, order = 11 },

	Shirt = { group = "Clothes", most = ONE },
	Pants = { group = "Clothes", most = ONE },
	TShirt = { group = "Clothes", most = ONE },
	LeftShoeAccessory = { group = "Clothes", accessory = "LeftShoe", most = ONE, order = 1 },
	RightShoeAccessory = { group = "Clothes", accessory = "RightShoe", most = ONE, order = 2 },
	PantsAccessory = { group = "Clothes", accessory = "Pants", most = ONE, order = 3 },
	ShortsAccessory = { group = "Clothes", accessory = "Shorts", most = ONE, order = 4 },
	TShirtAccessory = { group = "Clothes", accessory = "TShirt", most = ONE, order = 5 },
	ShirtAccessory = { group = "Clothes", accessory = "Shirt", most = ONE, order = 6 },
	DressSkirtAccessory = { group = "Clothes", accessory = "DressSkirt", most = ONE, order = 7 },
	SweaterAccessory = { group = "Clothes", accessory = "Sweater", most = ONE, order = 8 },
	JacketAccessory = { group = "Clothes", accessory = "Jacket", most = ONE, order = 9 },

	Hat = { group = "Accessories", accessory = "Hat", most = FEW },
	HairAccessory = { group = "Accessories", accessory = "Hair", most = FEW },
	FaceAccessory = { group = "Accessories", accessory = "Face", most = FEW },
	NeckAccessory = { group = "Accessories", accessory = "Neck", most = FEW },
	ShoulderAccessory = { group = "Accessories", accessory = "Shoulder", most = FEW },
	FrontAccessory = { group = "Accessories", accessory = "Front", most = FEW },
	BackAccessory = { group = "Accessories", accessory = "Back", most = FEW },
	WaistAccessory = { group = "Accessories", accessory = "Waist", most = FEW },

	ClimbAnimation = { group = "Animations", most = ONE },
	FallAnimation = { group = "Animations", most = ONE },
	IdleAnimation = { group = "Animations", most = ONE },
	JumpAnimation = { group = "Animations", most = ONE },
	RunAnimation = { group = "Animations", most = ONE },
	SwimAnimation = { group = "Animations", most = ONE },
	WalkAnimation = { group = "Animations", most = ONE },
} :: { [string]: Slot }

-- The order of the lines in the list of what they wear.
local GROUPS: { [Group]: number } = { Accessories = 1, Clothes = 2, Body = 3, Animations = 4 }
-- Groups whose pieces share one line when nobody knows which bundle they came from.
local WHOLE: { [Group]: boolean } = { Body = true, Animations = true }

-- How many outfits a pilot can keep, and how long one can be as text.
Outfit.MOST_SAVED = 20
Outfit.LONGEST = 2000
-- The most things one purchase window of Roblox takes (MarketplaceService:PromptBulkPurchase).
Outfit.MOST_BOUGHT = 20
-- Every id has to stay exact as a number.
local LARGEST_ID = 2 ^ 53

-- The skin colors to pick from: the ten tones of the Monk Skin Tone Scale (skintone.google), then two for robots.
Outfit.SKINS = {
	"f6ede4",
	"f3e7db",
	"f7ead0",
	"eadaba",
	"d7bd96",
	"a07e56",
	"825c43",
	"604134",
	"3a312a",
	"292420",
	"f5cd30",
	"a3a2a5",
}

function Outfit.isId(value: unknown): boolean
	return type(value) == "number" and value >= 1 and value < LARGEST_ID and value % 1 == 0
end

-- The slot for a kind of the Marketplace, or nothing for what a pilot can't wear, such as gear.
function Outfit.slotOf(assetType: string): string?
	-- The newer heads go where the older ones do.
	local name = if assetType == "DynamicHead" then "Head" else assetType
	return if Outfit.SLOTS[name] then name else nil
end

local function has(outfit: Outfit, slot: string, id: number): boolean
	for _, piece in outfit.pieces do
		if piece.slot == slot and piece.id == id then
			return true
		end
	end
	return false
end

-- Whether every one of these is on.
function Outfit.wears(outfit: Outfit, pieces: { Piece }): boolean
	for _, piece in pieces do
		if not has(outfit, piece.slot, piece.id) then
			return false
		end
	end
	return #pieces > 0
end

-- Puts things on. What was there first makes room when a place is full.
function Outfit.wear(outfit: Outfit, pieces: { Piece }): Outfit
	local worn = table.clone(outfit.pieces)
	for _, piece in pieces do
		local slot = Outfit.SLOTS[piece.slot]
		if slot then
			local count, first = 0, nil :: number?
			for at = #worn, 1, -1 do
				if worn[at].slot == piece.slot then
					if worn[at].id == piece.id then
						table.remove(worn, at)
						if first then
							first -= 1
						end
					else
						count += 1
						first = at
					end
				end
			end
			if first and count >= slot.most then
				table.remove(worn, first)
			end
			table.insert(worn, table.clone(piece))
		end
	end
	return { pieces = worn, skin = outfit.skin }
end

function Outfit.takeOff(outfit: Outfit, pieces: { Piece }): Outfit
	local left: { Piece } = {}
	for _, piece in outfit.pieces do
		if not has({ pieces = pieces }, piece.slot, piece.id) then
			table.insert(left, piece)
		end
	end
	return { pieces = left, skin = outfit.skin }
end

function Outfit.paint(outfit: Outfit, skin: string?): Outfit
	return { pieces = outfit.pieces, skin = skin }
end

-- What they wear, one line for each thing they could buy: accessories and clothes first, then the body and the moves.
function Outfit.rows(outfit: Outfit): { Row }
	local rows: { Row } = {}
	local byKey: { [string]: Row } = {}
	for _, piece in outfit.pieces do
		local group = Outfit.SLOTS[piece.slot].group
		local key = if piece.bundle
			then `bundle {piece.bundle}`
			elseif WHOLE[group] then group
			else `{piece.slot} {piece.id}`
		local row = byKey[key]
		if row then
			table.insert(row.pieces, piece)
			-- A bundle with a body in it is a body, whatever hat comes with it.
			if GROUPS[group] > GROUPS[row.group] then
				row.group = group
			end
		else
			local made: Row = { key = key, group = group, pieces = { piece }, bundle = piece.bundle }
			byKey[key] = made
			table.insert(rows, made)
		end
	end
	local place: { [Row]: number } = {}
	for at, row in rows do
		place[row] = GROUPS[row.group] * 1000 + at
	end
	table.sort(rows, function(a: Row, b: Row): boolean
		return place[a] < place[b]
	end)
	return rows
end

-- The outfit as one line of text, such as "Hat:607702162;Torso:37754607:279;Skin:a3a2a5".
function Outfit.write(outfit: Outfit): string
	local words: { string } = {}
	for _, piece in outfit.pieces do
		local id = string.format("%s:%.0f", piece.slot, piece.id)
		table.insert(words, if piece.bundle then string.format("%s:%.0f", id, piece.bundle) else id)
	end
	if outfit.skin then
		table.insert(words, `Skin:{outfit.skin}`)
	end
	return table.concat(words, ";")
end

-- A whole number written plainly, or nothing.
local function readId(text: string): number?
	local value = if string.match(text, "^[1-9]%d*$") then tonumber(text) else nil
	return if Outfit.isId(value) then value else nil
end

-- Reads an outfit without trusting it: it may come from a client, a code or an old save. Nothing if any of it is wrong.
function Outfit.read(raw: unknown): Outfit?
	if type(raw) ~= "string" or #raw > Outfit.LONGEST then
		return nil
	end
	local outfit: Outfit = { pieces = {} }
	if raw == "" then
		return outfit
	end
	local counts: { [string]: number } = {}
	for _, word in string.split(raw, ";") do
		local parts = string.split(word, ":")
		local name = parts[1]
		if name == "Skin" then
			local skin = parts[2]
			if #parts ~= 2 or outfit.skin or not string.match(skin, "^%x%x%x%x%x%x$") then
				return nil
			end
			outfit.skin = string.lower(skin)
			continue
		end
		local slot = Outfit.SLOTS[name]
		if not slot or #parts < 2 or #parts > 3 then
			return nil
		end
		local id = readId(parts[2])
		local bundle = if parts[3] then readId(parts[3]) else nil
		if not id or (parts[3] and not bundle) or has(outfit, name, id) then
			return nil
		end
		counts[name] = (counts[name] or 0) + 1
		if counts[name] > slot.most then
			return nil
		end
		table.insert(outfit.pieces, { slot = name, id = id, bundle = bundle })
	end
	return outfit
end

-- The outfits in a save. A bad one is left out, so the save always opens.
function Outfit.readSaved(raw: unknown): { string }
	local saved: { string } = {}
	if type(raw) == "table" then
		local list = raw :: { [unknown]: unknown }
		for at = 1, Outfit.MOST_SAVED do
			local text = list[at]
			if type(text) == "string" and Outfit.read(text) then
				table.insert(saved, text)
			end
		end
	end
	return saved
end

-- The letters of a code to share. None of them looks like another one, so a code can be read out or typed on a TV.
local LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
Outfit.CODE_LENGTH = 8

-- The code of an outfit. The same outfit always has the same one.
function Outfit.code(text: string): string
	-- Two sums of 32 bits (FNV-1a) with different starts give the 40 bits that eight letters hold.
	local function sum(from: number): number
		local value = from
		for at = 1, #text do
			value = bit32.bxor(value, string.byte(text, at))
			-- 16777619 in two steps, because the whole product wouldn't stay exact.
			value = (value * 403 + bit32.lshift(bit32.band(value, 0xFF), 24)) % 2 ^ 32
		end
		return value
	end
	local code = ""
	for _, value in { sum(2166136261), sum(84696351) } do
		for at = 0, Outfit.CODE_LENGTH / 2 - 1 do
			local letter = bit32.extract(value, at * 5 + 6, 5) + 1
			code ..= string.sub(LETTERS, letter, letter)
		end
	end
	return code
end

-- A code as someone typed it, or nothing if it can't be one.
function Outfit.readCode(raw: unknown): string?
	if type(raw) ~= "string" or #raw > 40 then
		return nil
	end
	local code = string.gsub(string.upper(raw), "[%s%-]", "")
	return if #code == Outfit.CODE_LENGTH and not string.find(code, `[^{LETTERS}]`) then code else nil
end

return Outfit
