--!strict
-- The outfit editor on the server: what a pilot wears stays on them, their own avatar waits underneath, and only
-- good requests change anything. Runs the real Outfits, Remotes/Outfit, PlayerData and OutfitBody on stand-ins.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local Outfit = require("../src/shared/Outfit")
local StandIns = require("./lib/standIns")

-- A HumanoidDescription, which StandIns doesn't have.
local PROPERTIES = {
	"Head",
	"Torso",
	"LeftArm",
	"RightArm",
	"LeftLeg",
	"RightLeg",
	"Face",
	"MoodAnimation",
	"Shirt",
	"Pants",
	"GraphicTShirt",
	"ClimbAnimation",
	"FallAnimation",
	"IdleAnimation",
	"JumpAnimation",
	"RunAnimation",
	"SwimAnimation",
	"WalkAnimation",
}
local function description(): any
	local made: any = { accessories = {}, parts = {} }
	for _, name in PROPERTIES do
		made[name] = 0
	end
	made.HeightScale, made.WidthScale, made.DepthScale = 1, 1, 1
	made.HeadScale, made.BodyTypeScale, made.ProportionScale = 1, 0, 0
	function made:Clone(): any
		local copy = table.clone(self)
		copy.accessories = {}
		for at, item in self.accessories do
			copy.accessories[at] = table.clone(item)
		end
		copy.parts = table.clone(self.parts)
		return copy
	end
	function made:GetAccessories(): any
		local list = {}
		for at, item in self.accessories do
			list[at] = table.clone(item)
		end
		return list
	end
	function made:SetAccessories(list: { any })
		self.accessories = {}
		for at, item in list do
			self.accessories[at] = table.clone(item)
		end
	end
	function made:GetChildren(): any
		return self.parts
	end
	return made
end

local KINDS = { "Hat", "Hair", "Face", "Neck", "Shoulder", "Front", "Back", "Waist", "Shirt", "Pants", "Jacket" }
local items = {}
for at, name in KINDS do
	items[at] = { Name = name }
end
local function accessoryType(name: string): any
	return items[assert(table.find(KINDS, name))]
end

-- OutfitBody needs real lists from Enum, which StandIns doesn't have.
local OutfitBody = luau.load(fs.readFile("src/shared/OutfitBody.luau"), {
	debugName = "src/shared/OutfitBody.luau",
	injectGlobals = true,
	environment = {
		require = function()
			return Outfit
		end,
		Color3 = roblox.Color3,
		Enum = {
			AccessoryType = {
				GetEnumItems = function()
					return items
				end,
			},
			BodyPart = { Head = "BodyPart.Head" },
		},
	},
})()

local docked = true
local world = StandIns.server({
	["shared/Outfit"] = Outfit,
	["shared/OutfitBody"] = OutfitBody,
	["server/Docks"] = {
		isDocked = function()
			return docked
		end,
		piloted = function() end,
		setInRig = function() end,
	},
	["server/Tracking"] = StandIns.silent(),
	["server/Admins"] = {
		isAdmin = function()
			return false
		end,
	},
})

local purchases: { any } = {}
local marketplace = world.services.MarketplaceService
-- Roblox gives this event only to local scripts, and stops a server script that asks for it.
marketplace.PromptBulkPurchaseFinished = {
	Connect = function()
		error("MarketplaceService.PromptBulkPurchaseFinished can only be subscribed to from a local script")
	end,
}
function marketplace:PromptBulkPurchase(player: any, lines: any)
	table.insert(purchases, { player = player, lines = lines })
end
world.services.DataStoreService.GetRequestBudgetForRequestType = function()
	return 1000
end

-- Every call of ApplyDescriptionAsync, and how many of the next ones fail.
local applied: { any } = {}
local failures = 0

-- The avatar a player came with: taller than usual, with a scarf they moved and a shirt.
local function avatar(): any
	local made = description()
	made.HeightScale, made.WidthScale, made.DepthScale = 1.05, 0.8, 0.9
	made.HeadScale, made.BodyTypeScale, made.ProportionScale = 0.95, 0.5, 0.25
	made.Shirt = 111
	made.accessories = {
		{
			AssetId = 222,
			AccessoryType = accessoryType("Neck"),
			IsLayered = false,
			Position = roblox.Vector3.new(0, 0.5, 0),
		},
	}
	return made
end

local bodies: { [any]: any } = {}
-- Roblox gives every new body the player's own avatar, then says that it is there.
local function spawnBody(player: any)
	local humanoid: any = { worn = avatar() }
	function humanoid:GetAppliedDescription(): any
		return self.worn:Clone()
	end
	function humanoid:ApplyDescriptionAsync(wanted: any, verification: any)
		table.insert(applied, { player = player, description = wanted:Clone(), verification = verification })
		assert(
			verification == "AssetTypeVerification.Always",
			`A made-up id could load anything: verification is {verification}`
		)
		if failures > 0 then
			failures -= 1
			error("Asset failed to load")
		end
		self.worn = wanted:Clone()
	end
	local character: any = {
		FindFirstChildOfClass = function()
			return humanoid
		end,
		GetDescendants = function()
			return {}
		end,
	}
	player.Character = character
	bodies[player] = humanoid
	for _, handler in player.appearance do
		handler(character)
	end
	world.pass(1)
end

world.services.Players.PlayerAdded:Connect(function(player: any)
	player.appearance = {}
	player.CharacterAppearanceLoaded = {
		Connect = function(_, handler: any)
			table.insert(player.appearance, handler)
		end,
	}
	player.HasAppearanceLoaded = function()
		return false
	end
end)
local PlayerData = world.load("server/PlayerData")
PlayerData.start()
world.load("server/Remotes/Outfit").start()
local remote = assert(world.made.Outfit, "The editor has no remote to ask")

local function join(id: number): any
	local player = world.join(id)
	world.pass(1)
	assert(PlayerData.get(player), "The save didn't load")
	spawnBody(player)
	return player
end
-- A player who waits long enough between two requests.
local function ask(player: any, action: unknown, value: unknown): (boolean, any)
	world.pass(5)
	return remote.OnServerInvoke(player, action, value)
end
local function save(player: any): any
	return PlayerData.get(player)
end
local function accessory(worn: any, id: number): any
	for _, item in worn.accessories do
		if item.AssetId == id then
			return item
		end
	end
	return nil
end
local function assertOwnScales(worn: any)
	local own = avatar()
	for _, name in { "HeightScale", "WidthScale", "DepthScale", "HeadScale", "BodyTypeScale", "ProportionScale" } do
		assert(worn[name] == own[name], `Dressing changed the pilot's size: {name} is {worn[name]}`)
	end
end

-- Their own avatar --------------------------------------------------------------------------------------------------------

local player = join(1)
spawnBody(player)
assert(#applied == 0, "A player without an outfit had their avatar loaded again")
local ok, answer = ask(player, "open", nil)
assert(ok and answer.worn == nil and #answer.saved == 0, "A new player's editor shows an outfit they never made")
local own = Outfit.read(answer.own)
assert(own and Outfit.wears(own, { { slot = "Shirt", id = 111 }, { slot = "NeckAccessory", id = 222 } }))

-- Wearing ------------------------------------------------------------------------------------------------------------------

local first = "Shirt:333;Hat:444;NeckAccessory:222;Skin:a3a2a5"
ok = ask(player, "wear", first)
assert(ok, "A good outfit was refused")
local worn = bodies[player].worn
assert(worn.Shirt == 333 and accessory(worn, 444), "The outfit isn't on the pilot")
assertOwnScales(worn)
local scarf = accessory(worn, 222)
assert(
	scarf and scarf.Position == roblox.Vector3.new(0, 0.5, 0),
	"The accessory of their own avatar lost where they moved it"
)
assert(save(player).outfit and Outfit.read(save(player).outfit), "What they wear isn't kept")
local kept = save(player).outfit

spawnBody(player)
worn = bodies[player].worn
assert(worn.Shirt == 333 and accessory(worn, 444), "After a respawn the outfit is gone")
assertOwnScales(worn)

-- An outfit that doesn't load changes nothing.
failures = 1
ok, answer = ask(player, "wear", "Shirt:555")
assert(ok == false and type(answer) == "string", "A failed load was answered as if it worked")
assert(save(player).outfit == kept, "A failed load replaced the saved outfit")
assert(
	bodies[player].worn.Shirt == 333 and applied[#applied].description.Shirt == 333,
	"The old outfit wasn't put back"
)

ok = ask(player, "wear", "Banana:1")
assert(not ok and save(player).outfit == kept, "Took something that is no outfit")

-- A pilot in a mech.
docked = false
local calls = #applied
for _, request in { { "wear", "Shirt:555" }, { "save", "Shirt:555" }, { "buy", { { id = 5 } } } } do
	ok = ask(player, request[1], request[2])
	assert(not ok, `A pilot in a mech could {tostring(request[1])}`)
end
ok = ask(player, "wear", nil)
assert(not ok and #applied == calls and save(player).outfit == kept, "A pilot in a mech was dressed")
assert(#save(player).outfits == 0 and #purchases == 0)
docked = true

ok = ask(player, "wear", nil)
assert(ok, "Can't go back to their own avatar")
worn = bodies[player].worn
assert(worn.Shirt == 111 and not accessory(worn, 444), "Their own avatar didn't come back")
assert(save(player).outfit == nil, "The old outfit would come back after a respawn")
calls = #applied
spawnBody(player)
assert(#applied == calls, "A player back in their own avatar was dressed after a respawn")

-- Saving -------------------------------------------------------------------------------------------------------------------

ok = ask(player, "save", "Hat:1")
assert(ok and #save(player).outfits == 1, "An outfit wasn't saved")
ok = ask(player, "save", "Hat:1")
assert(ok and #save(player).outfits == 1, "Saving the same outfit twice kept it twice")
for id = 2, 20 do
	ok = ask(player, "save", `Hat:{id}`)
	assert(ok, `Couldn't save outfit {id} of 20`)
end
assert(#save(player).outfits == 20)
ok, answer = ask(player, "save", "Hat:21")
assert(not ok and type(answer) == "string", "A 21st outfit was saved")
assert(#save(player).outfits == 20 and not table.find(save(player).outfits, "Hat:21"))

for _, at in { 0, 99, 1.5, 0 / 0, -1, math.huge } do
	ask(player, "drop", at)
	assert(#save(player).outfits == 20, `Deleting number {at} deleted an outfit`)
end
ok = ask(player, "drop", 3)
local left = save(player).outfits
assert(ok and #left == 19 and not table.find(left, "Hat:3"), "The wrong outfit was deleted")
assert(left[2] == "Hat:2" and left[3] == "Hat:4" and left[19] == "Hat:20", "Deleting mixed up the other outfits")

-- Buying -------------------------------------------------------------------------------------------------------------------

local wanted = { { id = 123456789012345, isBundle = false }, { id = 1000000000000000, isBundle = true } }
ok = ask(player, "buy", wanted)
assert(ok and #purchases == 1 and purchases[1].player == player, "The purchase window didn't open")
local lines = purchases[1].lines
assert(#lines == 2, "Not everything they picked is in the window")
assert(
	lines[1].Id == "123456789012345" and lines[1].Type == "MarketplaceProductType.AvatarAsset",
	`Roblox is asked for the wrong thing: {lines[1].Type} {lines[1].Id}`
)
assert(
	lines[2].Id == "1000000000000000" and lines[2].Type == "MarketplaceProductType.AvatarBundle",
	`Roblox is asked for the wrong bundle: {lines[2].Type} {lines[2].Id}`
)
for name, bad in
	{
		["an empty list"] = {},
		["the same thing twice"] = { { id = 5 }, { id = 5 } },
		["an id of zero"] = { { id = 0 } },
		["a negative id"] = { { id = -5 } },
		["half an id"] = { { id = 1.5 } },
		["a text for an id"] = { { id = "5" } },
		["an id that is no number"] = { { id = 0 / 0 } },
		["a huge id"] = { { id = 2 ^ 60 } },
		["a bad id after a good one"] = { { id = 5 }, { id = 0 } },
		["a number for an item"] = { 5 } :: { any },
		["no list"] = 5,
	} :: { [string]: any }
do
	ok = ask(player, "buy", bad)
	assert(not ok and #purchases == 1, `Opened the purchase window for {name}`)
end
local crowd = {}
for id = 1, 50 do
	crowd[id] = { id = id }
end
ask(player, "buy", crowd)
for _, purchase in purchases do
	assert(#purchase.lines <= 20, `{#purchase.lines} things in a window that takes 20`)
end

-- Sharing ------------------------------------------------------------------------------------------------------------------

local shared = "Hat:607702162;Torso:37754607:279;Skin:a3a2a5"
local code
ok, code = ask(player, "share", shared)
assert(ok and type(code) == "string" and #code == 8, "No code to share")
local friend = join(2)
local found
ok, found = ask(friend, "find", string.lower(code))
local its, meant = Outfit.read(found), assert(Outfit.read(shared))
assert(ok and its, "The code doesn't find the outfit")
assert(
	#its.pieces == #meant.pieces and Outfit.wears(its, meant.pieces) and its.skin == meant.skin,
	`The code finds another outfit: {found}`
)
local unknown = if code == "AAAAAAAA" then "BBBBBBBB" else "AAAAAAAA"
ok, answer = ask(friend, "find", unknown)
assert(not ok and type(answer) == "string", "A code nobody shared found something")
for _, damaged in { "Banana:1", 7, { "Hat:1" } } :: { any } do
	world.stored.OutfitCodes[code] = damaged
	ok, answer = ask(friend, "find", code)
	assert(not ok and type(answer) == "string" and Outfit.read(answer) == nil, "A damaged entry was handed out")
end

assert(#world.errors == 0, table.concat(world.errors, "\n"))

-- Last, so everything above runs: someone with a full list saves one they already have. That is not a 21st one.
ok = ask(player, "save", "Hat:21")
assert(ok, "Couldn't fill the list again")
assert(#save(player).outfits == 20)
ok, answer = ask(player, "save", "Hat:5")
assert(#save(player).outfits == 20)
assert(ok, `Saving an outfit they already have was refused on a full list: {tostring(answer)}`)

print("ok outfit server")
