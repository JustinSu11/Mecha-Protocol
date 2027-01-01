--!strict
-- The parts a copied build still needs, each with a button that gets it: Scrap and Robux buy it right here, and any
-- other opens its best crate. Built to the "Missing parts" frame in docs/screens, after Robocraft's Robot Shop.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local BuilderLayout = require(Shared:WaitForChild("BuilderLayout"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local Crates = require(Shared:WaitForChild("Crates"))
local Grades = require(Shared:WaitForChild("Grades"))
local Parts = require(Shared:WaitForChild("Parts"))
local PartSources = require(Shared:WaitForChild("PartSources"))
local UiText = require(Shared:WaitForChild("UiText"))
local PartPreview = require(script.Parent:WaitForChild("PartPreview"))
local RobuxPrices = require(script.Parent:WaitForChild("RobuxPrices"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))

local MissingPanel = {}

-- Sizes on a computer and on a phone, in pixels.
type Sizes = { width: number, head: number, row: number, button: number, all: number, text: number }
local BIG: Sizes = { width = 340, head = 34, row = 52, button = 120, all = Ui.tall(38), text = 15 }
local SMALL: Sizes = { width = 300, head = Ui.tall(30), row = Ui.tall(42), button = 108, all = Ui.tall(34), text = 12 }
-- Seconds between two purchases of "Get all". The server takes no faster ones.
local BUY_EVERY = 0.2
-- A Robux price can arrive while the list is open, so it looks again this often, in seconds.
local PRICE_TIME = 2

type Row = { frame: Frame, view: ViewportFrame, name: TextLabel, grade: TextLabel, button: TextButton }
export type Panel = {
	-- Call after every change to the build or to what the player owns.
	show: (build: BuildRules.Build, owned: { [string]: number }) -> (),
	arrange: (layout: BuilderLayout.Layout) -> (),
	-- Brings the rows out, such as right after copying a build.
	open: () -> (),
	covers: (at: Vector2) -> boolean,
	destroy: () -> (),
}

-- `changed` hears how many of a part the player owns after getting one. `toCrates` leaves for the page of a crate.
function MissingPanel.new(
	parent: Instance,
	changed: (id: string, count: number) -> (),
	toCrates: (crate: string) -> ()
): Panel
	local player = Players.LocalPlayer
	local panel = Ui.panel(parent)
	panel.Name = "MissingParts"
	panel.AnchorPoint = Vector2.new(1, 0)
	panel.Active = true
	panel.Visible = false
	panel.ZIndex = 5
	local head = Instance.new("TextButton")
	head.BackgroundColor3 = Ui.colors.bad
	head.BorderSizePixel = 0
	head.FontFace = Ui.fonts.title
	head.TextColor3 = Color3.new(1, 1, 1)
	head.TextXAlignment = Enum.TextXAlignment.Left
	head.Parent = panel
	Ui.pad(head, 10, 0)
	local list = Ui.scroll(panel, 0, 0)
	local all = Ui.button(panel, "")
	all.AnchorPoint = Vector2.new(0, 1)

	local rows: { Row } = {}
	local shorts: { PartSources.Short } = {}
	local ways: { PartSources.Way } = {}
	local sizes, free = BIG, 0
	local isOut, busy, isGone = false, false, false
	-- The part list and the paint panel open over the same place.
	local isCovered = false
	local problem: string? = nil

	local function isSold(product: number): boolean
		return RobuxPrices.get(product) ~= nil
	end

	-- Asks the server to buy or look at a part. Returns whether it worked.
	local function trade(action: string, id: string): boolean
		local remote = ReplicatedStorage:FindFirstChild("TradePart")
		if not remote or not remote:IsA("RemoteFunction") then
			return false
		end
		local sent, worked, have = pcall(function()
			return remote:InvokeServer(action, id)
		end)
		if isGone or not sent or worked ~= true or type(have) ~= "number" then
			return false
		end
		changed(id, have)
		return true
	end

	local update: () -> ()
	local function run(work: () -> boolean)
		if busy then
			return
		end
		busy, problem = true, nil
		update()
		if not work() then
			problem = "THAT DIDN'T WORK. TRY AGAIN"
		end
		busy = false
		if not isGone then
			update()
		end
	end

	-- Whether the player has this much Scrap. If not, the heading says how much is missing and nothing gets bought, or
	-- GET ALL would spend the Scrap on some of the parts and stop halfway.
	local function canPay(cost: number): boolean
		local lacks = cost - Ui.scrap()
		if lacks > 0 and not busy then
			problem = `YOU NEED {UiText.number(lacks)} MORE SCRAP`
			update()
		end
		return lacks <= 0
	end

	local function get(at: number)
		local short, way = shorts[at], ways[at]
		if not short or not way or busy then
			return
		end
		if way.kind == "Crate" then
			toCrates(way.crate)
		elseif way.kind == "Scrap" then
			if canPay(way.price) then
				run(function()
					return trade("buy", short.id)
				end)
			end
		else
			-- Roblox shows its own window now. The part arrives through Purchases below.
			run(function()
				local remote = ReplicatedStorage:FindFirstChild("BuyProduct")
				if not remote or not remote:IsA("RemoteFunction") then
					return false
				end
				local sent, opened = pcall(function()
					return remote:InvokeServer(way.product)
				end)
				return sent and opened == true
			end)
		end
	end

	local function makeRow(at: number): Row
		local frame = Instance.new("Frame")
		frame.BackgroundColor3 = Ui.colors.plate
		frame.BackgroundTransparency = if at % 2 == 0 then 1 else 0.55
		frame.BorderSizePixel = 0
		frame.LayoutOrder = at
		frame.Parent = list
		local view = Ui.view(frame)
		view.Position = UDim2.fromOffset(6, 4)
		local name = Ui.label(frame, "", 15, Ui.fonts.title)
		name.TextWrapped = false
		name.TextTruncate = Enum.TextTruncate.AtEnd
		local grade = Ui.label(frame, "", 14, Ui.fonts.title)
		grade.TextWrapped = false
		local button = Ui.button(frame, "")
		button.AnchorPoint = Vector2.new(1, 0.5)
		button.Position = UDim2.new(1, -8, 0.5, 0)
		button.Activated:Connect(function()
			get(at)
		end)
		return { frame = frame, view = view, name = name, grade = grade, button = button }
	end

	-- What buying every part that Scrap can buy costs, and how many that is.
	local function total(): (number, number)
		local cost, count = 0, 0
		for at, short in shorts do
			local way = ways[at]
			if way and way.kind == "Scrap" then
				cost += way.price * short.count
				count += short.count
			end
		end
		return cost, count
	end

	function update()
		panel.Visible = #shorts > 0 and not isCovered
		if #shorts == 0 then
			return
		end
		local missing = 0
		for at, short in shorts do
			missing += short.count
			local way = PartSources.way(short.id, isSold)
			ways[at] = way
			local row = rows[at] or makeRow(at)
			rows[at] = row
			local part = Parts.list[short.id]
			row.frame.Visible = true
			row.frame.Size = UDim2.new(1, 0, 0, sizes.row)
			row.view.Size = UDim2.fromOffset(sizes.row - 8, sizes.row - 8)
			PartPreview.part(row.view, short.id)
			local left = sizes.row + 6
			for line, label in { row.name, row.grade } do
				label.TextSize =
					Ui.text(sizes.text - (line - 1), if sizes == SMALL then sizes.text - (line - 1) else nil)
				-- The name above the middle of the row, and the grade below it.
				label.Position = UDim2.new(0, left, 0.5, if line == 1 then -label.TextSize else 0)
				label.Size = UDim2.new(1, -left - sizes.button - 14, 0, label.TextSize)
			end
			row.name.Text = string.upper(`{short.count}x {part.name}`)
			row.grade.Text = string.upper(Grades.shown[part.grade])
			row.grade.TextColor3 = Ui.gradeText(part.grade)
			row.button.Size = UDim2.fromOffset(sizes.button, math.min(Ui.tall(34), sizes.row))
			row.button.TextSize = Ui.text(sizes.text, if sizes == SMALL then sizes.text else nil)
			-- A press buys one, also when the row says that two are missing. The word stands before the price, because the
			-- button drops what comes after it. See BuyText.read.
			local each = if short.count > 1 then "EACH " else ""
			if way.kind == "Scrap" then
				Ui.tintBuy(row.button, way.price)
				row.button.Text = `{each}{UiText.number(way.price)} SCRAP`
			elseif way.kind == "Robux" then
				Ui.tintBuy(row.button)
				row.button.Text = `{each}{UiText.number(RobuxPrices.get(way.product) or 0)} ROBUX`
			else
				Ui.tint(row.button, "Plain")
				row.button.Text = string.upper(Crates.list[way.crate].name)
			end
		end
		for at = #shorts + 1, #rows do
			rows[at].frame.Visible = false
		end
		head.Text = problem or `MISSING PARTS   {missing} TO GO   {if isOut then "–" else "+"}`
		head.TextSize = Ui.text(sizes.text, if sizes == SMALL then sizes.text else nil)
		head.Size = UDim2.new(1, 0, 0, sizes.head)
		local cost, count = total()
		local foot = if count > 1 then sizes.all + 14 else 0
		all.Visible = isOut and count > 1
		list.Visible = isOut
		if count > 1 then
			Ui.tintBuy(all, cost)
			all.Text = if busy then "GETTING THEM" else `GET ALL {count} FOR {UiText.number(cost)} SCRAP`
			all.TextSize = Ui.text(sizes.text, if sizes == SMALL then sizes.text else nil)
			all.Position = UDim2.new(0, 7, 1, -7)
			all.Size = UDim2.new(1, -14, 0, sizes.all)
		end
		-- As tall as its rows, but never past the room it has. The rest scrolls.
		local tall = math.clamp(#shorts * sizes.row, sizes.row, math.max(free - sizes.head - foot, sizes.row))
		list.Position = UDim2.fromOffset(0, sizes.head)
		list.Size = UDim2.new(1, 0, 0, tall)
		panel.Size = UDim2.fromOffset(sizes.width, sizes.head + (if isOut then tall + foot else 0))
	end

	head.Activated:Connect(function()
		isOut = not isOut
		problem = nil
		update()
	end)
	all.Activated:Connect(function()
		if not canPay((total())) then
			return
		end
		run(function()
			-- What is missing now. Each part that arrives changes the list.
			local wanted: { string } = {}
			for at, short in shorts do
				local way = ways[at]
				if way and way.kind == "Scrap" then
					for _ = 1, short.count do
						table.insert(wanted, short.id)
					end
				end
			end
			for _, id in wanted do
				if isGone or not trade("buy", id) then
					return isGone
				end
				task.wait(BUY_EVERY)
			end
			return true
		end)
	end)
	local connections = {
		player:GetAttributeChangedSignal("Scrap"):Connect(function()
			-- How much Scrap was missing is out of date now.
			problem = nil
			update()
		end),
		-- A part bought with Robux arrived.
		player:GetAttributeChangedSignal("Purchases"):Connect(function()
			for _, short in table.clone(shorts) do
				if PartSources.way(short.id, isSold).kind == "Robux" then
					trade("look", short.id)
					task.wait(BUY_EVERY)
				end
			end
		end),
	}

	-- A part shows its crate until Roblox has said what the part costs, and then its price.
	local function watch()
		task.delay(PRICE_TIME, function()
			if isGone then
				return
			end
			for at, short in shorts do
				local shown = ways[at]
				if not busy and shown and PartSources.way(short.id, isSold).kind ~= shown.kind then
					update()
					break
				end
			end
			watch()
		end)
	end
	watch()

	return {
		show = function(build: BuildRules.Build, owned: { [string]: number })
			shorts = PartSources.short(build, owned)
			update()
		end,
		arrange = function(layout: BuilderLayout.Layout)
			sizes = if layout.compact then SMALL else BIG
			isCovered = layout.cards ~= nil or layout.paint ~= nil
			local room = layout.free
			free = room.h
			-- Beside the mech's numbers, never on top of them.
			panel.Position = UDim2.fromOffset(room.x + room.w, room.y)
			update()
		end,
		open = function()
			isOut = true
			update()
		end,
		covers = function(at: Vector2): boolean
			local from, size = panel.AbsolutePosition, panel.AbsoluteSize
			return panel.Visible
				and at.X >= from.X
				and at.X <= from.X + size.X
				and at.Y >= from.Y
				and at.Y <= from.Y + size.Y
		end,
		destroy = function()
			isGone = true
			for _, connection in connections do
				connection:Disconnect()
			end
			panel:Destroy()
		end,
	}
end

return MissingPanel
