--!strict
-- The alert at the top right when someone's party train sets off, with a button to hop on. It shows once for each ride,
-- as soon as the player stands in the hangar. Built to the "hop on" frames in docs/screens/extras.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Getaway = require(Shared:WaitForChild("Getaway"))
local UiText = require(Shared:WaitForChild("UiText"))
local GetawayLink = require(script.Parent:WaitForChild("GetawayLink"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local InviteAlert = require(script.Parent:WaitForChild("InviteAlert"))
local ShopUi = require(script.Parent:WaitForChild("ShopUi"))

local GetawayAlert = {}

local REFRESH_EVERY = 0.2
-- How long it stays, in seconds. The Travel menu has the train after that.
local OPEN_FOR = 30
-- A ride with less time left than this isn't worth the trip.
local TOO_LATE = Getaway.GIFT_AFTER
local RED, SCRAP = Color3.fromHex("#ff6a4d"), "FFCF3F"

function GetawayAlert.start()
	local player = Players.LocalPlayer
	local mechs = assert(workspace:WaitForChild("Mechs", math.huge))
	local alert = InviteAlert.create("GetawayAlert", RED, "Hop on")
	local gui, card = alert.gui, alert.card
	-- The ride it is about, by when that ends, and how much longer it stays up for it.
	local about, left = 0, 0

	local function canShow(ride: GetawayLink.Ride?): boolean
		local mech = mechs:FindFirstChild(tostring(player.UserId))
		local isDocked = mech ~= nil and mech:GetAttribute("Piloted") ~= true
		local isBusy = player:GetAttribute("Riding") ~= nil or player:GetAttribute("Watching") ~= nil
		return ride ~= nil
			and not ride.isMine
			and ride.left > TOO_LATE
			and left > 0
			and isDocked
			and not isBusy
			and not HangarMenu.isOpen()
			and not HangarMenu.showsResults()
	end
	local function above(): number
		local lowest = 0
		for _, name in { "ClanAlert", "SquadAlert" } do
			local other = player:WaitForChild("PlayerGui"):FindFirstChild(name)
			local reach = other and other:GetAttribute("Bottom")
			lowest = math.max(lowest, if type(reach) == "number" then reach else 0)
		end
		return lowest
	end
	local function update(passed: number)
		local ride = GetawayLink.ride()
		if ride and ride.ends ~= about then
			about, left = ride.ends, OPEN_FOR
		end
		if not ride or not canShow(ride) then
			card.Visible = false
			gui:SetAttribute("Bottom", 0)
			return
		end
		left -= passed
		alert.place(above())
		gui:SetAttribute("Bottom", card.Position.Y.Offset + card.Size.Y.Offset)
		if not card.Visible then
			card.Visible = true
			ShopUi.pop(card)
		end
		alert.from.Text = `{ride.owner} throws a party`
		alert.name.Text = if GetawayLink.hasGift()
			then `FREE RIDE {UiText.colored(`+{Getaway.GIFT} SCRAP`, SCRAP)}`
			else "FREE RIDE"
		alert.fill.Size = UDim2.fromScale(UiText.share(left, OPEN_FOR), 1)
	end

	alert.no.Activated:Connect(function()
		left = 0
		update(0)
	end)
	alert.join.Activated:Connect(function()
		left = 0
		update(0)
		GetawayLink.ask("HopOn")
	end)
	while true do
		update(task.wait(REFRESH_EVERY))
	end
end

return GetawayAlert
