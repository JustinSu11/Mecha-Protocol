-- For a local copy only. Set the attribute OutfitProbe on Workspace, on the server's side, to start. It asks the
-- Marketplace through the game's own code, wears one thing of every kind, and checks the body that comes out.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local player = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Client = player:WaitForChild("PlayerScripts"):WaitForChild("Client")
local Outfit = require(Shared:WaitForChild("Outfit"))
local OutfitBody = require(Shared:WaitForChild("OutfitBody"))
local Catalog = require(Client:WaitForChild("OutfitCatalog"))
local Link = require(Client:WaitForChild("OutfitLink"))

local fails = 0
local function say(...)
	print("OUTFITTEST", ...)
end
local function check(isGood, name, more)
	if not isGood then
		fails += 1
	end
	say(if isGood then "ok  " else "FAIL", name, more or "")
end

-- Every picture that took longer than a tenth of a second, the whole time.
RunService.RenderStepped:Connect(function(step)
	if step > 0.1 then
		say("SLOW", math.round(step * 1000), "ms")
	end
end)

local function body()
	local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return if humanoid then OutfitBody.read(humanoid:GetAppliedDescription()) else { pieces = {} }
end
-- Waits until the body wears these pieces.
local function wearsSoon(pieces)
	local start = os.clock()
	repeat
		if Outfit.wears(body(), pieces) then
			return true, os.clock() - start
		end
		task.wait(0.1)
	until os.clock() - start > 10
	return false, 10
end

local function run()
	local ok, opened = Link.ask("open", nil)
	check(ok and type(opened) == "table", "the server answers when the window opens", if ok then "" else tostring(opened))
	if not ok then
		return
	end
	local own = assert(Outfit.read(opened.own), "their own avatar can't be read")
	say("their own avatar has", #own.pieces, "pieces")

	-- 1. The first cards of every kind.
	local picked = {}
	for _, group in { "Body", "Clothes", "Accessories", "Animations" } do
		for _, chip in Catalog.CHIPS[group] do
			if chip.name == Catalog.SKIN then
				continue
			end
			local start = os.clock()
			local list, isLast = Catalog.search(chip, "", Catalog.SORTS[1])()
			local took = os.clock() - start
			local priced, slots = 0, {}
			for _, item in list or {} do
				priced += if item.price then 1 else 0
				for _, piece in item.pieces do
					slots[piece.slot] = (slots[piece.slot] or 0) + 1
				end
			end
			local kinds = {}
			for slot, count in slots do
				table.insert(kinds, `{slot} {count}`)
			end
			table.sort(kinds)
			check(
				list ~= nil and #list >= 20 and priced >= 15,
				`{group} {chip.name}`,
				`{if list then #list else "no answer"} cards, {priced} with a price, last page {isLast}, {math.round(took * 1000)} ms: {table.concat(kinds, ", ")}`
			)
			for _, item in list or {} do
				if item.price and #item.pieces > 0 then
					picked[chip.name] = item
					break
				end
			end
			task.wait(0.3)
		end
	end

	-- 2. Words, the six orders, a second page, and a number.
	local hats = Catalog.CHIPS.Accessories[1]
	for _, sort in Catalog.SORTS do
		local list = Catalog.search(hats, "hard hat", sort)()
		local first = {}
		for at = 1, math.min(5, #(list or {})) do
			table.insert(first, `{list[at].name} ({list[at].price or "-"})`)
		end
		check(list ~= nil and #list > 0, `"hard hat" by {sort.name}`, table.concat(first, "; "))
		task.wait(0.3)
	end
	local more = Catalog.search(hats, "", Catalog.SORTS[1])
	local one, two = more(), more()
	check(one ~= nil and two ~= nil and #two > 0 and one[1].id ~= two[1].id, "a second page has other cards")
	if picked.Hats then
		local list = Catalog.search(hats, string.format("%.0f", picked.Hats.id), Catalog.SORTS[1])()
		check(list ~= nil and #list > 0 and list[1].id == picked.Hats.id, "a hat is found by its number")
	end
	check(Catalog.checkOwned(1028606, false), "Roblox says whether they own a hat", tostring(Catalog.owns(1028606, false)))

	-- 3. One thing of every kind on the real pilot, then many together.
	for name, item in picked do
		local outfit = Outfit.wear(own, item.pieces)
		local good, problem = Link.ask("wear", Outfit.write(outfit))
		local shows, after = false, 0
		if good then
			shows, after = wearsSoon(item.pieces)
		end
		check(
			good and shows,
			`wears {name}`,
			`{item.name} {string.format("%.0f", item.id)}, {math.round(after * 1000)} ms after the answer {if good then "" else tostring(problem)}`
		)
	end
	local all = own
	for _, name in { "Bodies", "Shirts", "Jackets", "Pants", "Shoes", "Hair", "Hats", "Back", "Packs" } do
		if picked[name] then
			all = Outfit.wear(all, picked[name].pieces)
		end
	end
	all = Outfit.paint(all, "8d5524")
	local text = Outfit.write(all)
	local good, problem = Link.ask("wear", text)
	check(good and wearsSoon(all.pieces), "wears many things together", `{#all.pieces} pieces, {#text} letters {if good then "" else tostring(problem)}`)
	task.wait(1)
	local limbs, lost = 0, {}
	for _, item in player.Character:GetDescendants() do
		if item:IsA("IKControl") then
			limbs += 1
			if not item.EndEffector or not item.EndEffector:IsDescendantOf(player.Character) then
				table.insert(lost, item.Name)
			end
		end
	end
	check(limbs == 4 and #lost == 0, "feet, head and hand still react", `{limbs} controls, lost: {table.concat(lost, " ")}`)
	local rows = Outfit.rows(Catalog.complete(all, own))
	say("lines in the list of what they wear:", #rows)

	-- 4. After a new body.
	ReplicatedStorage:WaitForChild("OutfitProbeRespawn"):InvokeServer()
	check(wearsSoon(all.pieces), "still wears it in a new body")

	-- 5. Keeping, sharing and the way back.
	local isKept, list = Link.ask("save", text)
	check(isKept and type(list) == "table" and #list == 1, "keeps an outfit", tostring(list))
	local isShared, code = Link.ask("share", text)
	check(isShared and type(code) == "string" and #code == 8, "makes a code", tostring(code))
	local isFound, found = Link.ask("find", code)
	check(isFound and found == text, "the code finds the same outfit")
	local isGone, left = Link.ask("drop", 1)
	check(isGone and type(left) == "table" and #left == 0, "deletes it again")
	check(Link.ask("wear", nil) and wearsSoon(own.pieces), "goes back to their own avatar")
	-- 6. What a made body brings along. The figure in the window needs its moves.
	local made = Players:CreateHumanoidModelFromDescriptionAsync(
		OutfitBody.dress(Players:GetHumanoidDescriptionFromUserIdAsync(player.UserId), all),
		Enum.HumanoidRigType.R15,
		Enum.AssetTypeVerification.Always
	)
	local animate = made:FindFirstChild("Animate")
	local names = {}
	for _, child in if animate then animate:GetChildren() else {} do
		table.insert(names, child.Name)
	end
	check(animate ~= nil and #names > 5, "a made body has its moves", table.concat(names, " "))
	say("size of the made body", tostring(made:GetExtentsSize()))
	made:Destroy()
	say("RESULT done,", fails, "failed")
end

local function look()
	if workspace:GetAttribute("OutfitProbe") then
		local ok, problem = pcall(run)
		if not ok then
			say("RESULT broke off:", problem)
		end
	end
end
workspace:GetAttributeChangedSignal("OutfitProbe"):Connect(look)
say("ready")
look()

-- Only a local script may listen to these. After a purchase it prints what Roblox reported and how long its own answer
-- to "does the player own this" takes to follow.
local MarketplaceService = game:GetService("MarketplaceService")
local function owns(id, isBundle)
	local ok, answer = pcall(function()
		return if isBundle
			then MarketplaceService:PlayerOwnsBundleAsync(player, id)
			else MarketplaceService:PlayerOwnsAssetAsync(player, id)
	end)
	return if ok then answer else `error: {answer}`
end
MarketplaceService.PromptBulkPurchaseFinished:Connect(function(_, status, results)
	local start = os.clock()
	say("the purchase window closed:", tostring(status), "spent", results and results.RobuxSpent)
	local got = require(Shared:WaitForChild("MarketItem")).bought(results)
	say("the game reads", #got, "things as theirs now")
	for _, item in results and results.Items or {} do
		say("result:", tostring(item.type), typeof(item.id), item.id, tostring(item.status))
	end
	for _, item in got do
		task.spawn(function()
			for _, at in { 0, 2, 10, 30, 60 } do
				task.wait(math.max(0, at - (os.clock() - start)))
				say("Roblox says they own", item.id, "after", at, "s:", owns(item.id, item.isBundle))
			end
		end)
	end
end)
