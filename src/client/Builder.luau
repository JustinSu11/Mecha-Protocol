--!strict
-- The mech builder. Point at the mech to see where the picked part would go, click to add it, and turn, mirror,
-- undo, remove or paint from there. On a computer it builds the way Robocraft's garage did: the mouse steers the
-- camera, the part goes where the crosshair points, and Q opens the part list. BuilderStage draws the workshop
-- and BuilderUi the screen. The server checks every build again when it is saved.
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Achievements = require(Shared:WaitForChild("Achievements"))
local Archive = require(Shared:WaitForChild("Archive"))
local BuildEdit = require(Shared:WaitForChild("BuildEdit"))
local BuilderLayout = require(Shared:WaitForChild("BuilderLayout"))
local BuildHistory = require(Shared:WaitForChild("BuildHistory"))
local BuildRules = require(Shared:WaitForChild("BuildRules"))
local BuildSummary = require(Shared:WaitForChild("BuildSummary"))
local Chassis = require(Shared:WaitForChild("Chassis"))
local ColorLocks = require(Shared:WaitForChild("ColorLocks"))
local FirstBuild = require(Shared:WaitForChild("FirstBuild"))
local Flight = require(Shared:WaitForChild("Flight"))
local HudText = require(Shared:WaitForChild("HudText"))
local Inventory = require(Shared:WaitForChild("Inventory"))
local Levels = require(Shared:WaitForChild("Levels"))
local MechLayout = require(Shared:WaitForChild("MechLayout"))
local MechStats = require(Shared:WaitForChild("MechStats"))
local Paint = require(Shared:WaitForChild("Paint"))
local PartSources = require(Shared:WaitForChild("PartSources"))
local PadBuild = require(Shared:WaitForChild("PadBuild"))
local PadPick = require(Shared:WaitForChild("PadPick"))
local Parts = require(Shared:WaitForChild("Parts"))
local Passives = require(Shared:WaitForChild("Passives"))
local BuilderPaint = require(script.Parent:WaitForChild("BuilderPaint"))
local BuilderStage = require(script.Parent:WaitForChild("BuilderStage"))
local BuilderUi = require(script.Parent:WaitForChild("BuilderUi"))
local Draft = require(script.Parent:WaitForChild("Draft"))
local FightQueue = require(script.Parent:WaitForChild("FightQueue"))
local GameSounds = require(script.Parent:WaitForChild("GameSounds"))
local HangarMenu = require(script.Parent:WaitForChild("HangarMenu"))
local KeyNames = require(script.Parent:WaitForChild("KeyNames"))
local MissingPanel = require(script.Parent:WaitForChild("MissingPanel"))
local StartView = require(script.Parent:WaitForChild("StartView"))
local Tablet = require(script.Parent:WaitForChild("Tablet"))
local TopStrip = require(script.Parent:WaitForChild("TopStrip"))
local Track = require(script.Parent:WaitForChild("Track"))
local Ui = require(script.Parent:WaitForChild("ShopUi"))
local TvScale = require(script.Parent:WaitForChild("TvScale"))

local Builder = {}

-- Moving further than this while pressing turns the camera instead of clicking, in pixels.
local TAP_SLOP = 10
local KEPT = "These changes weren't saved before your match. SAVE keeps them."
-- How far the camera turns for each pixel the mouse moves while it looks through the crosshair, compared with a drag.
local LOOK_SPEED = 0.4
-- How far a stick pushed all the way turns the camera in a second, in the same pixels.
local STICK_SPEED = 300
local PAD = PadBuild.BUTTONS
local FLY_KEYS = {
	Enum.KeyCode.W,
	Enum.KeyCode.A,
	Enum.KeyCode.S,
	Enum.KeyCode.D,
	Enum.KeyCode.Space,
	Enum.KeyCode.LeftShift,
	Enum.KeyCode.Up,
	Enum.KeyCode.Left,
	Enum.KeyCode.Down,
	Enum.KeyCode.Right,
}
local TOOL_KEYS = {
	Enum.KeyCode.R,
	Enum.KeyCode.M,
	Enum.KeyCode.Z,
	Enum.KeyCode.Y,
	Enum.KeyCode.B,
	Enum.KeyCode.X,
	Enum.KeyCode.P,
	Enum.KeyCode.F,
	Enum.KeyCode.H,
	Enum.KeyCode.Q,
	Enum.KeyCode.T,
	Enum.KeyCode.Return,
	Enum.KeyCode.KeypadEnter,
	Enum.KeyCode.LeftBracket,
	Enum.KeyCode.RightBracket,
}
local NUMBER_KEYS = {
	Enum.KeyCode.One,
	Enum.KeyCode.Two,
	Enum.KeyCode.Three,
	Enum.KeyCode.Four,
	Enum.KeyCode.Five,
	Enum.KeyCode.Six,
	Enum.KeyCode.Seven,
	Enum.KeyCode.Eight,
	Enum.KeyCode.Nine,
}

-- What the builder keeps between visits: the mirror, the quick slots and the open tab.
local mirror = false
-- Where the mirror runs, in half cells right of the middle of the grid. It goes on in the middle of the mech, and [ and ]
-- move it, as in Robocraft.
local mirrorLine = 0
local slots: { string } = {}
local tab: Parts.Kind? = nil
-- Whether the player put the tips for new players away. They come back on the next visit to the game.
local hasSkipped = false

-- What TEST does. TestBar sets it, because the test drive comes back to the builder.
local testDrive: (() -> ())? = nil
function Builder.onTest(run: () -> ())
	testDrive = run
end

-- Writes on the open builder's bar.
local setClock: ((text: string, fight: HudText.BarFight?) -> ())? = nil

-- Shows what the match is doing on the builder's bar, and FIGHT there if they can queue. Returns whether the builder is
-- open, so nobody else shows it.
function Builder.showClock(text: string, fight: HudText.BarFight?): boolean
	local write = setClock
	if write then
		write(text, fight)
	end
	return write ~= nil
end

-- What a test drive comes back to: the tool, the part in hand and the camera.
export type Visit = {
	tool: BuilderUi.Tool,
	picked: string?,
	turn: number,
	block: string,
	drawer: BuilderLayout.Drawer?,
	view: BuilderStage.View,
}

-- Set while the builder is open. See Builder.leaveFor.
local leaveForOpen: ((go: () -> string?) -> Visit?)? = nil

type Remotes = { load: RemoteFunction, save: RemoteFunction, saveSchemes: RemoteFunction }
-- A mouse button or a finger held down. A finger is told apart from the others by its own input.
type Press = { kind: Enum.UserInputType, input: InputObject, travel: number, last: Vector2, isDrag: boolean }

-- Whether this is still the finger or the mouse button that started the press.
local function isSame(press: Press, input: InputObject): boolean
	return press.kind == input.UserInputType and (press.kind ~= Enum.UserInputType.Touch or press.input == input)
end

-- What its thrusters will do by themselves while it drives, so nobody spins by accident.
local function describeThrust(stats: MechStats.Stats): string?
	local push = stats.push
	local effects: { string } = {}
	for _, side in
		{
			{ way = "forward", speed = push.ahead },
			{ way = "back", speed = push.back },
			{ way = "left", speed = push.left },
			{ way = "right", speed = push.right },
		}
	do
		local speed = math.round(side.speed)
		if speed > 0 then
			table.insert(effects, `push {side.way} {speed}`)
		end
	end
	if stats.spin ~= 0 then
		table.insert(effects, `spin {if stats.spin < 0 then "clockwise" else "counterclockwise"}`)
	end
	return if #effects > 0 then "Thrusters: " .. table.concat(effects, ", ") else nil
end

-- What the jump key will do.
local function describeJump(stats: MechStats.Stats): string?
	local effects: { string } = {}
	if stats.jump > 0 then
		table.insert(effects, `jump {math.round(stats.jump ^ 2 / (2 * workspace.Gravity))} studs`)
	end
	if stats.fly > 0 then
		local isAble = Flight.canFly(stats.fly)
		table.insert(effects, if isAble then `fly up {math.round(stats.fly)}` else "too heavy to fly")
	end
	if stats.float > 0 then
		table.insert(effects, `hover {math.round(stats.float)} s in the air`)
	end
	return if #effects > 0 then "Jump key: " .. table.concat(effects, ", ") else nil
end

-- Warns about a mech that is too tall for its feet.
local function describeBalance(stats: MechStats.Stats): string?
	local balance = stats.balance
	if balance >= 0.995 then
		return nil
	end
	local more = math.round((1 / balance - 1) * 100)
	return `Top-heavy: pushed around {more}% more. Build lower or put its feet further apart`
end

-- The player's level and feats, as the server shows them.
local function readProgress(): ColorLocks.Progress
	local player = Players.LocalPlayer
	local function count(name: string): number
		local value = player:GetAttribute(name)
		return if typeof(value) == "number" then value else 0
	end
	local feats: { [string]: number } = {}
	for feat in Achievements.FEATS do
		feats[feat] = count(`Feat{feat}`)
	end
	local extras: { [string]: number } = {}
	for _, pack in Paint.packs do
		extras[`Palette{pack.id}`] = count(`Palette{pack.id}`)
	end
	for _, finish in Paint.FINISHES do
		extras[`Finish{finish}`] = count(`Finish{finish}`)
	end
	return { level = Levels.at(count("XP")), feats = feats, extras = extras }
end

-- Holding the right button takes off one part after another. The first pause is longer, so a click takes off only one.
-- In seconds.
local STRIKE_AFTER, STRIKE_EVERY = 0.35, 0.12

local function sameAim(a: BuildEdit.Aim?, b: BuildEdit.Aim?): boolean
	return a ~= nil and b ~= nil and a.face == b.face and MechLayout.cellKey(a.cell) == MechLayout.cellKey(b.cell)
end

-- `inHand` is the part it starts with, such as one that just came out of a crate. With `painting`, the paints are out.
-- With a `visit`, it comes back to how that one was left.
local function open(
	gui: ScreenGui,
	remotes: Remotes,
	closed: () -> (),
	inHand: string?,
	painting: boolean?,
	visit: Visit?
)
	local camera = workspace.CurrentCamera
	local ok, rawOwned, rawBuild, rawSchemes = pcall(function()
		return remotes.load:InvokeServer()
	end)
	local firstBuild = if ok then MechLayout.read(rawBuild) else nil
	if not camera or not firstBuild or type(rawOwned) ~= "table" then
		closed()
		return
	end
	Track.screen("Builder")
	local copied, note = Draft.take()
	local progress = readProgress()
	local owned: { [string]: number } = rawOwned
	local history = BuildHistory.new(firstBuild)
	if copied then
		BuildHistory.push(history, ColorLocks.strip(copied, progress))
	end
	local build = history.now
	local spots = MechLayout.place(build)
	-- The build the server has. Any other build has changes to save.
	local saved = firstBuild
	local saving = false
	-- The first thing that keeps the server from taking the build, loose parts left out.
	local lacks: string? = nil
	local isOpen = true

	local tool: BuilderUi.Tool = "Build"
	local picked: string? = nil
	local turn = 0
	local filter: Inventory.Filter = {}
	-- The kind of body block the part list shows.
	local block = Chassis.KINDS[1].name
	-- Where the mouse is, or where the last tap was. A phone has no pointer between taps.
	local byTouch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
	-- Like Robocraft's garage, building starts with the part list closed. A computer has the crosshair out then.
	local drawer: BuilderLayout.Drawer? = nil
	-- Whether the mouse steers the camera and the crosshair points, because the panels are put away.
	local looking = false
	-- Holding the button down while looking through the crosshair adds a part on every new side it sweeps over, as in
	-- Robocraft. `swept` is where the last ones went, so a part never grows off the one it just added.
	local holding = false
	local swept: { MechLayout.Vec } = {}
	-- When the held right button takes off the next part. Nothing while it is up.
	local nextStrike: number? = nil
	local message, isWarning = if copied then note or PartSources.copied(build, owned) else "", false
	-- Whether to show the tips for someone who has never saved a mech. A copied build has its own help.
	local isNew = not copied and not hasSkipped and Players.LocalPlayer:GetAttribute(FirstBuild.DONE) == nil
	-- The part that the tips mark until they pick one.
	local suggested: string? = nil
	if isNew then
		-- Free blocks would hide a part they just got, so the list opens on its kind.
		local fresh = FirstBuild.part(Inventory.entries(owned, build))
		tab = if fresh and fresh.left < math.huge then Parts.list[fresh.id].kind else nil
	end
	-- Where a new player's first part goes with a single click, wherever they point. Nothing once it is on or they
	-- did something else.
	local ready: BuildEdit.Aim? = nil
	if inHand and not copied then
		picked = inHand
		slots = Inventory.remember(slots, inHand)
		ready = if isNew then FirstBuild.spot(build, inHand, owned) else nil
	end
	-- Their mouse stays free for the whole visit, so they can click SAVE and EXIT right away.
	local isGuided = ready ~= nil

	local pointer: Vector2? = nil
	-- What the picked part would go on, and what adding it there would do.
	local target: BuildEdit.Aim? = nil
	-- What the crosshair or the pointer is on right after a click added a part. Another one hardly ever fits there, and a red
	-- copy would look as if the click had failed. So nothing shows until the player points elsewhere or clicks again.
	local justAdded, quiet = false, nil :: BuildEdit.Aim?
	local steps: { BuildEdit.Step } = {}
	-- Why nothing can go where the player points, when there is no spot to show it on.
	local noRoom: string? = nil
	-- Whether this hold of the right button already said a part stays.
	local toldStays = false
	-- On a phone, the first tap shows the part and the second one on the same spot adds it.
	local armed: BuildEdit.Aim? = nil
	-- The placed part under the pointer.
	local hovered: number? = nil

	-- Parts a player no longer owns can't stay in the quick slots.
	slots = Inventory.stillHad(slots, owned)

	-- The mech would hide a glowing spot on its left side from the usual view.
	local stage = BuilderStage.new(camera, ready ~= nil and ready.cell.x < 0)
	local connections: { RBXScriptConnection } = {}
	local screen: BuilderUi.Screen
	local painter: BuilderPaint.Painter
	local missing: MissingPanel.Panel
	local refresh: () -> ()

	local function defaultHint(): string
		if tool == "Paint" then
			local text = painter.hint()
			if KeyNames.onPad() then
				return (
					string.gsub(
						text,
						"^Click",
						if looking then KeyNames.pad(PAD.place) else "Close the paints, then point at"
					)
				)
			end
			return if byTouch then (string.gsub(text, "^Click", "Tap")) else text
		elseif tool == "Remove" then
			return if byTouch then "Tap a part to take it off." else "Click a part to take it off."
		elseif looking then
			-- The panel with the keys says the rest.
			if KeyNames.onPad() then
				return if picked
					then ""
					else `Press {KeyNames.pad(PAD.parts)} to pick a part, or {KeyNames.pad(PAD.pick)} on a part to pick up one like it.`
			end
			return if picked then "" else "Press Q to pick a part, or F on a part to pick up one like it."
		elseif KeyNames.onPad() then
			return `Press {KeyNames.pad(PAD.up)} on a part to see it. Press it again, or {KeyNames.pad(PAD.down)}, to build with it.`
		elseif drawer == "Parts" then
			return if byTouch
				then "Tap a part to see it. Tap it again to build with it."
				else "Click a part to see it. Click it again, or press Q, to build with it."
		elseif not picked then
			return if byTouch
				then "Pick a part under PARTS. Drag to look around, pinch to zoom."
				else "Press Q to pick a part. Drag to look around, scroll to zoom."
		elseif byTouch then
			return if armed
				then "Tap the same spot again to add it. ROTATE turns it first."
				else "Tap the mech where the part should go."
		end
		return "Click to add it, or hold and sweep to add a row. R turns it, M mirrors, [ and ] move the mirror."
	end

	local function firstTip(): FirstBuild.Tip?
		if not isNew or tool ~= "Build" then
			return nil
		end
		return FirstBuild.tip({
			input = if KeyNames.onPad() then "Gamepad" elseif byTouch then "Touch" else "Keys",
			hasPart = picked ~= nil,
			hasAdded = FirstBuild.hasAdded(saved, build),
			isListOpen = drawer == "Parts",
			isFlying = looking,
			isWaiting = armed ~= nil,
			isReady = ready ~= nil,
			pad = {
				parts = KeyNames.pad(PAD.parts),
				choose = KeyNames.pad(Enum.KeyCode.ButtonA),
				place = KeyNames.pad(PAD.place),
			},
		})
	end

	-- A blocked part says why. Otherwise the last message stays until the next change, and help fills the gaps.
	local function showHint()
		local first, second = steps[1], steps[2]
		local tip: FirstBuild.Tip? = nil
		if first and first.blocked then
			screen.hint(first.blocked, true)
		elseif second and second.blocked then
			screen.hint(BuildEdit.mirrorHint(second.blocked), true)
		elseif noRoom then
			screen.hint(noRoom, true)
		elseif message ~= "" then
			screen.hint(message, isWarning)
		else
			tip = firstTip()
			screen.hint(if tip then "" else defaultHint(), false)
		end
		screen.tip(tip, picked or suggested)
	end

	local function say(text: string, warning: boolean?)
		message, isWarning = text, warning == true
		showHint()
	end

	-- Shows the part about to be added, or outlines the part a click would change.
	local function showTarget()
		if justAdded then
			justAdded, quiet = false, target
		end
		local id = picked
		local held = if tool == "Build" and id then Parts.list[id] else nil
		local goesUnder = held and held.kind == "Movement" and not held.lifts
		stage.leaveRoom(if held and goesUnder then held.size[2] else 0)
		if tool == "Build" and id and target then
			steps = BuildEdit.plan(build, spots, id, target, turn, mirror and not ready, owned, mirrorLine)
			if sameAim(quiet, target) and steps[1] and steps[1].blocked then
				steps = {}
			end
			local ghosts: { BuilderStage.Ghost } = {}
			for _, step in steps do
				table.insert(ghosts, { spot = step.spot, ok = step.blocked == nil })
			end
			stage.ghosts(id, ghosts)
			stage.glow({}, Ui.colors.bone)
		else
			steps = {}
			stage.ghosts(nil, {})
			local outlined: { number } = {}
			if hovered and tool ~= "Build" then
				table.insert(outlined, hovered)
				local twin = if mirror then BuildEdit.twin(build, spots, hovered, mirrorLine) else nil
				if twin then
					table.insert(outlined, twin)
				end
			end
			stage.glow(outlined, if tool == "Remove" then Ui.colors.bad else Ui.colors.bone)
		end
		showHint()
	end

	local function isCovered(at: Vector2): boolean
		return screen.covers(at) or missing.covers(at)
	end

	local function hitAt(at: Vector2): BuilderStage.Hit?
		if isCovered(at) then
			return nil
		end
		-- Input positions leave out the top bar, and the camera's don't.
		return stage.cast(at + GuiService:GetGuiInset())
	end

	-- Works out what a place on the screen points at. Nothing clears it.
	local function point(at: Vector2?)
		pointer = at
		local hit = if at then hitAt(at) else nil
		target, noRoom = nil, nil
		if hit and tool == "Build" and picked and hit.index then
			-- Like a cube in Robocraft, the part goes in the cell next to the side that is pointed at.
			target, noRoom = BuildEdit.aimAt(build, picked, hit.index, hit.point, hit.normal)
		end
		if ready and not (at and isCovered(at)) then
			target, noRoom = ready, nil
		end
		hovered = if hit then hit.index else nil
		showTarget()
	end

	-- Where the crosshair is drawn, measured like input positions: the middle of the room below Roblox's top bar, which
	-- is lower than the middle of the whole screen.
	local function crosshair(): Vector2
		return gui.AbsolutePosition + gui.AbsoluteSize / 2
	end

	-- Looks again at whatever is under the mouse, after the mech or the camera moved.
	local function repoint()
		if looking then
			point(crosshair())
		elseif byTouch then
			-- A phone has no pointer, but a part waiting for its second tap stays where it is.
			pointer, hovered, target, noRoom = nil, nil, ready or armed, nil
			showTarget()
		else
			point(pointer)
		end
	end

	local function arrange()
		-- The builder's screen reaches up into the strip where Roblox's buttons are.
		local strip = TopStrip.height()
		local left, right = TopStrip.taken(gui)
		local layout = BuilderLayout.of(
			TvScale.size(gui).X,
			TvScale.size(gui).Y + strip,
			drawer,
			tool == "Paint",
			-- The kinds of body block come up once the player looks for blocks, and make way for a filter.
			tab == "Structure" and not (filter.search or filter.type or filter.grade),
			KeyNames.onPad(),
			left,
			right,
			UserInputService.PreferredInput == Enum.PreferredInput.Touch
		)
		if isGuided and not KeyNames.onPad() then
			layout.look = false
		end
		looking = layout.look
		-- The button may come up while the panels are out, where the crosshair doesn't see it, so a sweep ends as
		-- soon as they come out.
		if not looking then
			holding, swept, nextStrike = false, {}, nil
		end
		screen.arrange(layout)
		missing.arrange(layout)
		stage.look(looking)
		local corner, free, scale = gui.AbsolutePosition, layout.free, TvScale.now()
		-- The camera counts in screen pixels.
		stage.frame({
			x = corner.X + free.x * scale,
			y = corner.Y + (free.y - strip) * scale,
			w = free.w * scale,
			h = free.h * scale,
		})
	end

	-- How many parts nothing joins to the rest of the mech, in words. Nothing if every part is joined.
	local function looseText(): string?
		local count = 0
		for _ in BuildEdit.loose(build) do
			count += 1
		end
		if count == 0 then
			return nil
		end
		return if count == 1
			then "1 part isn't joined to the rest of the mech"
			else `{count} parts aren't joined to the rest of the mech`
	end

	function refresh()
		local loose = BuildEdit.loose(build)
		-- The mech without its loose parts, which is what it would drive and fight as.
		local whole = BuildEdit.joined(build)
		stage.show(build, spots, Archive.ghosts(build, owned), loose)
		stage.mirror(mirror, mirrorLine * MechLayout.CELL / 2)
		-- Every side of a frame takes a part, so no side needs a light.
		stage.mark({})

		local left: { [string]: number } = {}
		for _, entry in Inventory.entries(owned, build) do
			left[entry.id] = entry.left
		end
		local notes: { string } = {}
		missing.show(build, owned)
		local sources = PartSources.missing(build, owned)
		if #sources > 0 then
			table.insert(notes, "Where to get the gray parts:")
			table.move(sources, 1, #sources, #notes + 1, notes)
		end
		-- Such a mech may still fight, so this is only a note.
		-- The slow work on a big mech is done once here and handed on.
		local wholeSpots = if whole == build then spots else MechLayout.place(whole)
		local stats = MechStats.of(whole, nil, wholeSpots)
		local hangs = MechLayout.hanging(whole, wholeSpots)
		if hangs then
			table.insert(notes, `Uneven: a leg, wheel or track hangs {math.ceil(hangs)} studs above the ground`)
		end
		for _, line in { describeThrust(stats) or "", describeJump(stats) or "", describeBalance(stats) or "" } do
			if line ~= "" then
				table.insert(notes, line)
			end
		end
		for _, line in Passives.describe(whole) do
			table.insert(notes, line)
		end
		local entries = Inventory.entries(owned, build, tab, filter, block)
		local all: { string } = {}
		for _, entry in Inventory.entries(owned, build, tab, nil, block) do
			table.insert(all, entry.id)
		end
		local first = FirstBuild.part(entries)
		suggested = if first then first.id else nil
		local summary = BuildSummary.of(whole, owned, wholeSpots, stats)
		lacks = summary.problems[1]
		local alone: { string } = {}
		for index, placed in build do
			if loose[index] then
				table.insert(alone, placed.id)
			end
		end
		BuildSummary.loose(summary, alone)
		screen.render({
			tool = tool,
			mirror = mirror,
			canUndo = #history.past > 0,
			canRedo = #history.future > 0,
			unsaved = build ~= saved,
			saving = saving,
			picked = picked,
			kind = tab,
			block = block,
			entries = entries,
			choices = Inventory.choices(all, tab, filter),
			slots = slots,
			left = left,
			summary = summary,
			notes = notes,
		})
		repoint()
	end

	-- Every edit goes through here, so it can be undone.
	local function change(changed: BuildRules.Build)
		BuildHistory.push(history, changed)
		build = history.now
		spots = MechLayout.place(build)
		message, armed, ready = "", nil, nil
		refresh()
	end

	local function step(back: boolean)
		local moved = if back then BuildHistory.undo(history) else BuildHistory.redo(history)
		if not moved then
			say(if back then "Nothing to undo." else "Nothing to redo.")
			return
		end
		local before = #build
		build = history.now
		GameSounds.play(if #build > before then "Place" elseif #build < before then "Remove" else "Turn")
		spots = MechLayout.place(build)
		message, armed = "", nil
		refresh()
	end

	local function removeAt(index: number)
		local twin = if mirror then BuildEdit.twin(build, spots, index, mirrorLine) else nil
		local changed = BuildEdit.remove(build, index, twin)
		if changed == build then
			-- A held button keeps trying, and says it only once.
			if not (nextStrike and toldStays) then
				toldStays = true
				say("The last block stays, so there is something to build on.", true)
			end
			return
		end
		change(changed)
		GameSounds.play("Remove")
	end

	local function setTool(wanted: BuilderUi.Tool)
		tool = wanted
		message, armed, ready = "", nil, nil
		-- The paint panel takes the part list's place. Any other tool needs the mech in view.
		drawer = if tool == "Paint" then "Parts" else nil
		arrange()
		refresh()
	end

	local function pick(id: string)
		-- Picking the picked part again puts it down.
		picked = if picked == id and tool == "Build" then nil else id
		if picked then
			slots = Inventory.remember(slots, id)
			-- The list follows a block taken from the mech or the quick slots.
			block = Parts.block[id] or block
		end
		-- The paint panel closes, and the part list stays.
		if tool == "Paint" then
			drawer = nil
		end
		tool = "Build"
		message, armed, ready = "", nil, nil
		arrange()
		refresh()
	end

	local function rotate()
		if tool ~= "Build" or not picked then
			say("Pick a part first, then turn it.")
			return
		end
		turn = (turn + 1) % 4
		GameSounds.play("Turn")
		showTarget()
	end

	local function setMirror()
		mirror = not mirror
		if mirror then
			mirrorLine = BuildEdit.middle(build, spots)
		end
		GameSounds.play("Turn")
		message = ""
		refresh()
	end

	-- Moves the mirror half a cell left or right, and turns it on.
	local function moveMirror(by: number)
		local limit = 2 * BuildRules.MAX_CELL
		local middle = BuildEdit.middle(build, spots)
		mirrorLine = math.clamp((if mirror then mirrorLine else middle) + by, -limit, limit)
		mirror = true
		GameSounds.play("Turn")
		say(if mirrorLine == middle then "The mirror runs through the middle." else "The mirror moved.")
		refresh()
	end

	local function paintAt(index: number)
		if painter.wantsSample() then
			painter.sample(build[index].paint)
			return
		end
		local painted = painter.apply(build, index)
		local twin = if mirror then BuildEdit.twin(build, spots, index, mirrorLine) else nil
		change(if twin then painter.apply(painted, twin) else painted)
	end

	local function sweep()
		local id = picked
		if not (holding and looking and tool == "Build" and id and target and #steps > 0) then
			return
		end
		if hovered then
			for _, at in swept do
				local here = spots[hovered].position
				if here.x == at.x and here.y == at.y and here.z == at.z then
					return
				end
			end
		end
		for _, planned in steps do
			if planned.blocked then
				return
			end
		end
		if BuildEdit.crowded(build, spots, id, steps) then
			return
		end
		local placed: { MechLayout.Vec } = {}
		for _, planned in steps do
			table.insert(placed, planned.spot.position)
		end
		swept = placed
		justAdded = true
		change(BuildEdit.commit(build, id, steps))
		GameSounds.play("Place")
	end

	-- The main click or tap.
	local function act(at: Vector2, touch: boolean)
		byTouch = touch
		quiet = nil
		point(at)
		if tool == "Remove" then
			if hovered then
				removeAt(hovered)
			end
		elseif tool == "Paint" then
			if hovered then
				paintAt(hovered)
			end
		elseif not picked then
			message = ""
			showHint()
		elseif target then
			-- A finger never hits the same point twice, so the second tap puts the part exactly where the first one showed it.
			local isShowing = touch and not ready and not sameAim(armed, target)
			if touch and not ready and not isShowing then
				target = armed
				showTarget()
			end
			if isShowing then
				armed = target
				showHint()
				return
			end
			local changed = BuildEdit.commit(build, picked, steps)
			if changed ~= build then
				-- With their only one on the mech, a new player goes on to SAVE instead of reading that none is left.
				if isNew and Inventory.count(changed, picked) >= BuildRules.have(owned, picked) then
					picked = nil
				end
				justAdded = not touch
				change(changed)
				GameSounds.play("Place")
			end
		else
			-- A tap on nothing puts the waiting part away.
			armed = nil
			showHint()
		end
	end

	-- A right-click takes a part off, whatever is picked.
	local function strike(at: Vector2)
		local hit = hitAt(at)
		-- The light on a free snap belongs to the part it sits on.
		local index = hit and (hit.index or hit.parent)
		if tool == "Paint" then
			-- Robocraft's paint tool colored the whole robot with the other button.
			change(painter.applyAll(build))
		elseif index then
			removeAt(index)
		end
	end

	-- Goes on taking parts off under the crosshair while the right button is held.
	local function strikeOn()
		if not nextStrike or os.clock() < nextStrike or tool == "Paint" or screen.asking() then
			return
		end
		local hit = hitAt(crosshair())
		local index = hit and hit.index
		if index and #build > 1 then
			removeAt(index)
			nextStrike = os.clock() + STRIKE_EVERY
		end
	end

	-- A middle-click picks up the part under the pointer, turned the same way, or its colors while painting.
	local function sample(at: Vector2)
		local hit = hitAt(at)
		local index = hit and (hit.index or hit.parent)
		if not index then
			return
		end
		if tool == "Paint" then
			painter.sample(build[index].paint)
		else
			local placed = build[index]
			turn = BuildEdit.turnOn(placed.id, placed.face or 1, placed.turn or 0)
			picked = nil
			pick(build[index].id)
		end
	end

	-- Turns the part in hand by quarter turns.
	local function spin(by: number)
		if tool == "Build" and picked then
			turn = (turn + by) % 4
			GameSounds.play("Turn")
			showTarget()
		end
	end

	-- The mouse's left button or the right trigger goes down while the crosshair points.
	local function startPlacing()
		byTouch = false
		local center = crosshair()
		-- What the click adds counts as swept already.
		point(center)
		swept = {}
		for _, planned in steps do
			table.insert(swept, planned.spot.position)
		end
		holding = true
		act(center, false)
	end

	-- The mouse's right button or the left trigger goes down.
	local function startStrike()
		byTouch = false
		nextStrike, toldStays = nil, false
		strike(crosshair())
		-- Painting the whole mech happens once.
		nextStrike = if tool == "Paint" then nil else os.clock() + STRIKE_AFTER
	end

	local function leave()
		if not isOpen then
			return
		end
		isOpen = false
		leaveForOpen = nil
		Tablet.close()
		ContextActionService:UnbindAction("BuilderPointer")
		ContextActionService:UnbindAction("BuilderKeys")
		ContextActionService:UnbindAction("BuilderPad")
		RunService:UnbindFromRenderStep("BuilderFly")
		UserInputService.MouseBehavior = Enum.MouseBehavior.Default
		UserInputService.MouseIconEnabled = true
		for _, connection in connections do
			connection:Disconnect()
		end
		camera.CameraType = Enum.CameraType.Custom
		stage.destroy()
		setClock = nil
		screen.destroy()
		missing.destroy()
		GuiService.TouchControlsEnabled = true
		closed()
		-- The builder's camera looked any way, so back at the pilot it could face a wall instead of the mech they just
		-- built. At the desk the pilot faces the desk, and the mech stands beside them.
		task.spawn(StartView.clear, true)
	end

	-- Takes off the loose parts first. Returns whether the server took the build.
	local function save(): boolean
		if saving then
			return false
		end
		local whole = BuildEdit.joined(build)
		if whole ~= build then
			change(whole)
		end
		saving = true
		refresh()
		local sending = build
		local sent, answer = pcall(function()
			return remotes.save:InvokeServer(sending)
		end)
		saving = false
		if not isOpen then
			return false
		end
		local taken = sent and type(answer) == "table" and #answer == 0
		if taken then
			saved = sending
			isNew = false
			message, isWarning = "Saved. Your mech in the dock is rebuilt.", false
			if isGuided then
				message = "Saved. EXIT takes you back to your mech."
			end
		elseif sent and type(answer) == "table" then
			message, isWarning = "Not saved: " .. table.concat(answer, ". "), true
		else
			message, isWarning = "Couldn't reach the server. Try again.", true
		end
		refresh()
		return taken
	end

	-- Asks before loose parts come off, as Robocraft did before a robot went to a fight.
	local function askAndSave()
		local alone = looseText()
		if not alone then
			save()
			return
		end
		screen.confirm(`{alone}. Saving takes them off.`, {
			{
				text = "SAVE WITHOUT THEM",
				look = "Main",
				run = function()
					save()
				end,
			},
			{ text = "KEEP BUILDING", look = "Plain", run = function() end },
		})
	end

	local function exit()
		if build == saved then
			leave()
			return
		end
		local keep = { text = "KEEP BUILDING", look = "Plain", run = function() end }
		local lose = { text = "LEAVE WITHOUT SAVING", look = "Danger", run = leave }
		if lacks then
			keep.look = "Main"
			screen.confirm(
				`This mech can't be saved yet. {lacks}. If you leave now, the changes are lost.`,
				{ keep, lose }
			)
			return
		end
		local alone = looseText()
		local question = "Leave without saving? The changes to this mech will be lost."
		screen.confirm(if alone then `{question} {alone}, and saving takes them off.` else question, {
			{
				text = "SAVE AND LEAVE",
				look = "Main",
				run = function()
					if save() then
						leave()
					end
				end,
			},
			lose,
			keep,
		})
	end

	-- Saves and drives out. It waits for the server, so it gets a thread of its own.
	local function test()
		local run = testDrive
		if run and not screen.asking() then
			task.spawn(run)
		end
	end

	-- The server only takes a saved mech to the yard or into a match. Returns whether it has this one now, and says why not.
	local function hasSaved(): boolean
		if saving or screen.asking() then
			return false
		end
		local alone = looseText()
		if alone then
			say(`{alone}. Join them again or take them off first.`, true)
			return false
		end
		return build == saved or save()
	end

	-- FIGHT on the bar does what it does outside, with the mech as it is here. Whatever changes while they wait is saved
	-- when the match takes them along.
	local canFight, isAsking = false, false
	local function fight()
		if not canFight or isAsking or screen.asking() then
			return
		end
		isAsking = true
		task.spawn(function()
			local joins = Players.LocalPlayer:GetAttribute("Queued") ~= true
			if not joins or hasSaved() then
				local worked, why = FightQueue.ask(joins)
				if isOpen and worked then
					say(if joins then "You are queued. Keep building while you wait." else "You left the queue.")
				elseif isOpen and why then
					say(why, true)
				end
			end
			isAsking = false
		end)
	end

	leaveForOpen = function(go: () -> string?): Visit?
		if not hasSaved() then
			return nil
		end
		local left: Visit = {
			tool = tool,
			picked = picked,
			turn = turn,
			block = block,
			drawer = drawer,
			view = stage.save(),
		}
		local problem = go()
		if problem then
			say(problem, true)
			return nil
		end
		leave()
		return left
	end

	-- Brings out what a copied build still needs. The numbers come out too, which frees the mouse.
	local function showMissing()
		drawer = if byTouch then nil else "Stats"
		missing.open()
		arrange()
	end

	screen = BuilderUi.new(gui, {
		tool = setTool,
		mirror = setMirror,
		rotate = rotate,
		undo = function()
			step(true)
		end,
		redo = function()
			step(false)
		end,
		center = function()
			stage.center()
			repoint()
		end,
		archive = function()
			Tablet.browse(function(found)
				picked = nil
				change(ColorLocks.strip(found, progress))
				showMissing()
				stage.center()
				say(PartSources.copied(build, owned))
			end)
		end,
		save = askAndSave,
		exit = exit,
		test = test,
		fight = fight,
		skipTips = function()
			hasSkipped, isNew, ready = true, false, nil
			repoint()
		end,
		build = function()
			drawer = nil
			arrange()
			refresh()
		end,
		paintStart = function()
			return painter.first()
		end,
		pick = pick,
		tab = function(kind: Parts.Kind?)
			-- A type belongs to one kind.
			if tab ~= kind then
				screen.dropType()
			end
			tab = kind
			arrange()
			refresh()
		end,
		block = function(name: string)
			block = name
			-- The block in hand changes along, so its card stays in the list.
			local same = if picked then Parts.inKind(picked, name) else nil
			if same then
				picked = same
				slots = Inventory.remember(slots, same)
			end
			refresh()
		end,
		redraw = function()
			refresh()
		end,
		filter = function(wanted: Inventory.Filter)
			filter = wanted
			arrange()
			refresh()
		end,
		drawer = function(wanted: BuilderLayout.Drawer)
			if tool == "Paint" and wanted == "Parts" then
				tool, drawer = "Build", wanted
			else
				drawer = if drawer == wanted then nil else wanted
			end
			arrange()
			refresh()
		end,
	})
	setClock = function(text: string, now: HudText.BarFight?)
		canFight = now ~= nil
		screen.clock(text, now)
	end
	painter = BuilderPaint.new(screen.paint, progress, Paint.readSchemes(rawSchemes) or {}, remotes.saveSchemes, {
		redraw = function()
			message = ""
			showHint()
		end,
		all = function()
			change(painter.applyAll(build))
		end,
		resetAll = function()
			change(BuildEdit.resetAll(build))
			say("Every part has its own colors back. Undo brings the paint back.")
		end,
		say = say,
	})
	missing = MissingPanel.new(screen.root, function(id: string, count: number)
		owned[id] = count
		refresh()
	end, function(crate: string)
		-- The copied build is the goal, so it waits for the player to come back.
		Draft.set(build)
		leave()
		Track.from("Builder")
		HangarMenu.open("Crates", crate)
	end)
	table.insert(connections, gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(arrange))
	-- The bar stays clear of Roblox's own buttons as they come and go.
	TopStrip.follow(screen.root, arrange)
	-- The keys and the help name the buttons of what the player holds.
	table.insert(
		connections,
		UserInputService:GetPropertyChangedSignal("PreferredInput"):Connect(function()
			-- A phone shows the crosshair only with a controller in hand.
			arrange()
			refresh()
		end)
	)

	local press: Press? = nil
	local isPinching = false
	local pinchedFrom = 0
	local function onPinch(scale: number, state: Enum.UserInputState)
		if state == Enum.UserInputState.Begin then
			pinchedFrom = stage.reach()
		elseif state == Enum.UserInputState.Change then
			stage.setReach(pinchedFrom / math.max(scale, 0.05))
		end
		isPinching = state == Enum.UserInputState.Begin or state == Enum.UserInputState.Change
		if press and isPinching then
			press.isDrag = true
		end
	end
	table.insert(
		connections,
		UserInputService.TouchPinch:Connect(function(_, scale, _, state)
			onPinch(scale, state)
		end)
	)
	-- Roblox doesn't tell an action about a finger or a mouse button that lets go over a button of the screen. Such a press
	-- would never end, and nothing could be tapped any more. The action goes first, so a tap still counts.
	table.insert(
		connections,
		UserInputService.InputEnded:Connect(function(input)
			local ended = press
			if not ended or not isSame(ended, input) then
				return
			end
			task.defer(function()
				if press == ended then
					press = nil
				end
			end)
		end)
	)

	local function drag(at: Vector2, delta: Vector3)
		local pressed = press
		if not pressed then
			return
		end
		local moved = at - pressed.last
		-- A mouse that Roblox holds in place reports how far it moved instead of where it is.
		if moved == Vector2.zero then
			moved = Vector2.new(delta.X, delta.Y)
		end
		pressed.last = at
		pressed.travel += moved.Magnitude
		pressed.isDrag = pressed.isDrag or pressed.travel / TvScale.now() > TAP_SLOP
		if pressed.isDrag and not isPinching then
			stage.turn(moved.X, moved.Y)
		end
	end

	ContextActionService:BindActionAtPriority(
		"BuilderPointer",
		function(_, state, input)
			local kind = input.UserInputType
			local at = Vector2.new(input.Position.X, input.Position.Y)
			if looking and kind ~= Enum.UserInputType.Touch then
				-- Robocraft's garage: the mouse looks around, and the buttons act where the crosshair points at once.
				local center = crosshair()
				if kind == Enum.UserInputType.MouseMovement then
					stage.turn(input.Delta.X * LOOK_SPEED, input.Delta.Y * LOOK_SPEED)
					repoint()
					sweep()
				elseif kind == Enum.UserInputType.MouseWheel then
					spin(if input.Position.Z > 0 then 1 else 3)
				elseif state == Enum.UserInputState.Begin then
					if kind == Enum.UserInputType.MouseButton2 then
						startStrike()
					elseif kind == Enum.UserInputType.MouseButton3 then
						byTouch = false
						sample(center)
					else
						startPlacing()
					end
				elseif kind == Enum.UserInputType.MouseButton1 then
					holding = false
				elseif kind == Enum.UserInputType.MouseButton2 then
					nextStrike = nil
				end
				return Enum.ContextActionResult.Sink
			end
			if kind == Enum.UserInputType.MouseWheel then
				stage.zoom(input.Position.Z)
				repoint()
			elseif kind == Enum.UserInputType.MouseMovement then
				if press and press.kind ~= Enum.UserInputType.Touch then
					drag(at, input.Delta)
				else
					byTouch = false
					point(at)
				end
			elseif state == Enum.UserInputState.Begin then
				if not press then
					-- Nor does a pinch always say that it is over.
					isPinching = false
					press = { kind = kind, input = input, travel = 0, last = at, isDrag = false }
				end
			elseif press and isSame(press, input) then
				if state == Enum.UserInputState.Change then
					drag(at, input.Delta)
				else
					local wasDrag = press.isDrag
					press = nil
					if state == Enum.UserInputState.End and not wasDrag then
						if kind == Enum.UserInputType.MouseButton2 then
							strike(at)
						elseif kind == Enum.UserInputType.MouseButton3 then
							sample(at)
						else
							act(at, kind == Enum.UserInputType.Touch)
						end
					elseif not byTouch then
						repoint()
					end
				end
			end
			return Enum.ContextActionResult.Sink
		end,
		false,
		Enum.ContextActionPriority.High.Value,
		Enum.UserInputType.MouseButton1,
		Enum.UserInputType.MouseButton2,
		Enum.UserInputType.MouseButton3,
		Enum.UserInputType.MouseMovement,
		Enum.UserInputType.MouseWheel,
		Enum.UserInputType.Touch
	)

	-- The keys also keep the pilot from walking off while the player builds.
	local held: { [Enum.KeyCode]: boolean } = {}
	local function onKey(_: string, state: Enum.UserInputState, input: InputObject): Enum.ContextActionResult
		local key = input.KeyCode
		-- Typing in the search box is not flying.
		local isTyping = UserInputService:GetFocusedTextBox() ~= nil
		held[key] = state == Enum.UserInputState.Begin and not isTyping
		if isTyping then
			return Enum.ContextActionResult.Pass
		elseif state ~= Enum.UserInputState.Begin then
			return Enum.ContextActionResult.Sink
		end
		local slot = table.find(NUMBER_KEYS, key)
		if slot then
			local id = slots[slot]
			if id and not (id == picked and tool == "Build") then
				pick(id)
			end
		elseif key == Enum.KeyCode.R then
			rotate()
		elseif key == Enum.KeyCode.M then
			setMirror()
		elseif key == Enum.KeyCode.LeftBracket then
			moveMirror(-1)
		elseif key == Enum.KeyCode.RightBracket then
			moveMirror(1)
		elseif key == Enum.KeyCode.Z then
			-- With Shift it goes forward again.
			step(not UserInputService:IsKeyDown(Enum.KeyCode.LeftShift))
		elseif key == Enum.KeyCode.Y then
			step(false)
		elseif key == Enum.KeyCode.B then
			setTool("Build")
		elseif key == Enum.KeyCode.X then
			setTool(if tool == "Remove" then "Build" else "Remove")
		elseif key == Enum.KeyCode.P then
			-- Once more puts the paint tool away. While painting through the crosshair, the paints come out again.
			setTool(if tool == "Paint" and drawer == "Parts" then "Build" else "Paint")
		elseif key == Enum.KeyCode.F then
			-- Picks up the kind of part under the crosshair or the mouse, like the middle button.
			local at = if looking then crosshair() else pointer
			if at then
				sample(at)
			end
		elseif key == Enum.KeyCode.T then
			test()
		elseif key == Enum.KeyCode.Return or key == Enum.KeyCode.KeypadEnter then
			fight()
		elseif key == Enum.KeyCode.H then
			stage.center()
			repoint()
		elseif key == Enum.KeyCode.Q and not byTouch then
			-- Closes what is open to build or paint through the crosshair, or opens the part list.
			if not drawer and tool == "Paint" then
				tool = "Build"
			end
			drawer = if drawer then nil else "Parts"
			arrange()
			refresh()
		end
		return Enum.ContextActionResult.Sink
	end
	local keys = table.clone(TOOL_KEYS)
	table.move(FLY_KEYS, 1, #FLY_KEYS, #keys + 1, keys)
	table.move(NUMBER_KEYS, 1, #NUMBER_KEYS, #keys + 1, keys)
	ContextActionService:BindActionAtPriority(
		"BuilderKeys",
		onKey,
		false,
		Enum.ContextActionPriority.High.Value,
		table.unpack(keys)
	)

	-- A controller builds through the crosshair. With a list or a question out, Pad has its buttons instead.
	local flying, turning = Vector3.zero, Vector3.zero
	local padDown: { [Enum.KeyCode]: boolean } = {}
	-- How often the right stick was pushed down, so only the push that is still held starts a test drive.
	local centerPresses = 0
	local presses: { [Enum.KeyCode]: () -> () } = {
		[PAD.place] = startPlacing,
		[PAD.remove] = startStrike,
		[PAD.turn] = function()
			spin(1)
		end,
		[PAD.turnBack] = function()
			spin(3)
		end,
		[PAD.pick] = function()
			sample(crosshair())
		end,
		[PAD.parts] = function()
			drawer = "Parts"
			arrange()
			refresh()
		end,
		[PAD.paint] = function()
			-- The paints come out, and once more puts the paint tool away.
			setTool(if tool == "Paint" then "Build" else "Paint")
		end,
		[PAD.mirror] = function()
			local middle = BuildEdit.middle(build, spots)
			local isOn, line = PadBuild.nextMirror(mirror, mirrorLine - middle)
			mirror, mirrorLine = isOn, middle + line
			say(
				if not mirror
					then "The mirror is off."
					elseif line == 0 then "The mirror runs through the middle."
					else "The mirror runs half a cell to the right."
			)
			refresh()
		end,
		[PAD.undo] = function()
			step(true)
		end,
		-- A push centers the view. Held down, it also tests: every other button builds.
		[PAD.center] = function()
			stage.center()
			repoint()
			centerPresses += 1
			local this = centerPresses
			task.delay(PadBuild.TEST_HOLD, function()
				if isOpen and looking and padDown[PAD.center] and this == centerPresses then
					test()
				end
			end)
		end,
	}
	for button, by in { [PAD.slotBefore] = -1, [PAD.slotAfter] = 1 } do
		presses[button] = function()
			local at = table.find(slots, picked or "")
			local id = slots[if at then PadPick.step(at, by, #slots) else 1]
			if id and not (id == picked and tool == "Build") then
				pick(id)
			end
		end
	end
	local padKeys = { Enum.KeyCode.Thumbstick1, Enum.KeyCode.Thumbstick2, PAD.up, PAD.down }
	for button in presses do
		table.insert(padKeys, button)
	end
	ContextActionService:BindActionAtPriority("BuilderPad", function(_, state, input)
		local key = input.KeyCode
		local isUp = state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel
		if key == Enum.KeyCode.Thumbstick1 then
			flying = if isUp then Vector3.zero else input.Position
		elseif key == Enum.KeyCode.Thumbstick2 then
			turning = if isUp then Vector3.zero else input.Position
		elseif isUp then
			padDown[key] = nil
			if key == PAD.place then
				holding = false
			elseif key == PAD.remove then
				nextStrike = nil
			end
		elseif state == Enum.UserInputState.Begin and looking and not screen.asking() then
			padDown[key] = true
			local run = presses[key]
			if run then
				run()
			end
		end
		return Enum.ContextActionResult.Sink
	end, false, Enum.ContextActionPriority.High.Value, table.unpack(padKeys))

	RunService:BindToRenderStep("BuilderFly", Enum.RenderPriority.Camera.Value + 1, function(seconds: number)
		stage.hold()
		local function pull(...: Enum.KeyCode): number
			for _, key in { ... } do
				if held[key] then
					return 1
				end
			end
			return 0
		end
		local right = pull(Enum.KeyCode.D, Enum.KeyCode.Right) - pull(Enum.KeyCode.A, Enum.KeyCode.Left)
		local forward = pull(Enum.KeyCode.W, Enum.KeyCode.Up) - pull(Enum.KeyCode.S, Enum.KeyCode.Down)
		local up = pull(Enum.KeyCode.Space) - pull(Enum.KeyCode.LeftShift)
		if looking and not screen.asking() then
			local sideways, ahead = PadBuild.stick(flying.X, flying.Y)
			right += sideways
			forward += ahead
			up += (if padDown[PAD.up] then 1 else 0) - (if padDown[PAD.down] then 1 else 0)
			local lookX, lookY = PadBuild.stick(turning.X, turning.Y)
			if lookX ~= 0 or lookY ~= 0 then
				stage.turn(lookX * STICK_SPEED * seconds, -lookY * STICK_SPEED * seconds)
				repoint()
				sweep()
			end
		else
			-- A button let go behind a list never says so.
			table.clear(padDown)
		end
		-- The mouse stays in the middle while it steers. Roblox's own camera script can let it go, so this holds it.
		local free = not looking or screen.asking()
		UserInputService.MouseBehavior = if free then Enum.MouseBehavior.Default else Enum.MouseBehavior.LockCenter
		UserInputService.MouseIconEnabled = free
		if right ~= 0 or forward ~= 0 or up ~= 0 then
			stage.fly(right, up, forward, seconds)
			repoint()
			sweep()
		end
		strikeOn()
	end)

	stage.hold()
	-- Nobody walks while building, and the jump button would cover the panels.
	GuiService.TouchControlsEnabled = false
	-- A match is about to take them away, so the builder closes by itself and nothing they built is lost.
	local function muster()
		if Players.LocalPlayer:GetAttribute("Mustering") ~= true then
			return
		end
		while saving do
			task.wait()
		end
		if not isOpen then
			return
		end
		Builder.putAway(
			function()
				return build ~= saved
			end,
			looseText() ~= nil,
			function()
				save()
			end,
			function()
				Draft.set(build, KEPT)
			end
		)
		leave()
	end
	table.insert(connections, Players.LocalPlayer:GetAttributeChangedSignal("Mustering"):Connect(muster))

	arrange()
	refresh()
	if copied and not note then
		showMissing()
	elseif painting then
		setTool("Paint")
	end
	stage.center()
	if visit then
		tool, picked, turn, block, drawer = visit.tool, visit.picked, visit.turn, visit.block, visit.drawer
		arrange()
		refresh()
		stage.restore(visit.view)
		-- The player may have changed what they play with meanwhile.
		stage.look(looking)
	end
	-- The call may have come while the build was loading.
	task.spawn(muster)
end

-- Saves what can be saved just as it is, and keeps the rest for the next visit. Saving would take `isLoose` parts off, so
-- that waits for the player to say so.
function Builder.putAway(isUnsaved: () -> boolean, isLoose: boolean, save: () -> (), keep: () -> ())
	if isUnsaved() and not isLoose then
		save()
	end
	if isUnsaved() then
		keep()
	end
end

-- Saves the open build, asks `go` to take the player away and closes the builder. Returns what to come back to, or
-- nothing if it stays open: the builder isn't open, the build wasn't saved, or `go` returned why not.
function Builder.leaveFor(go: () -> string?): Visit?
	local run = leaveForOpen
	return if run then run(go) else nil
end

-- Why the builder can't open right now, or nothing. Only a mech in its dock can be changed, so nothing built from the
-- cockpit or in a match could be saved.
function Builder.refusal(): string?
	if Players.LocalPlayer:GetAttribute("Mustering") == true then
		return "Your match is starting"
	end
	local mechs = workspace:FindFirstChild("Mechs")
	local mech = mechs and mechs:FindFirstChild(tostring(Players.LocalPlayer.UserId))
	if mech and (mech:GetAttribute("Piloted") == true or mech:GetAttribute("InMatch") == true) then
		return "Your mech has to be in its dock"
	end
	return nil
end

-- Opens the builder without the prompt at the rig, such as from the shop. Does nothing before it has started.
-- `inHand` is the part to start with, and with `painting` the paints are out.
local openNow: ((inHand: string?, painting: boolean?, visit: Visit?) -> ())? = nil
function Builder.open(inHand: string?, painting: boolean?, visit: Visit?)
	local start = openNow
	if start then
		start(inHand, painting, visit)
	end
end

function Builder.start()
	local load = assert(ReplicatedStorage:WaitForChild("LoadBuild", math.huge))
	local save = assert(ReplicatedStorage:WaitForChild("SaveBuild", math.huge))
	local saveSchemes = assert(ReplicatedStorage:WaitForChild("SaveSchemes", math.huge))
	if not load:IsA("RemoteFunction") or not save:IsA("RemoteFunction") or not saveSchemes:IsA("RemoteFunction") then
		return
	end
	local remotes: Remotes = { load = load, save = save, saveSchemes = saveSchemes }
	local gui = Instance.new("ScreenGui")
	TvScale.fit(gui)
	gui.Name = "Builder"
	gui.ResetOnSpawn = false
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
	openNow = function(inHand: string?, painting: boolean?, visit: Visit?)
		-- Prompts are off while the builder is open, so it never opens twice.
		if not ProximityPromptService.Enabled or Builder.refusal() then
			return
		end
		-- Hides every prompt, so nobody plugs in with the builder open.
		ProximityPromptService.Enabled = false
		open(gui, remotes, function()
			ProximityPromptService.Enabled = true
		end, inHand, painting, visit)
	end
	ProximityPromptService.PromptTriggered:Connect(function(prompt)
		local start = openNow
		if prompt.Name ~= "BuildPrompt" or prompt:GetAttribute("Owner") ~= Players.LocalPlayer.UserId or not start then
			return
		end
		start()
	end)
end

return Builder
