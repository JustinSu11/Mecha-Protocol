--!strict
-- Tells a buyer's game that a Robux purchase was handed out, so it can thank them. It says what was bought, and decides
-- nothing.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PurchaseThanks = {}

local event = Instance.new("RemoteEvent")
event.Name = "PurchaseDone"
event.Parent = ReplicatedStorage

function PurchaseThanks.send(buyer: Player, product: number, isGift: boolean)
	event:FireClient(buyer, product, isGift)
end

return PurchaseThanks
