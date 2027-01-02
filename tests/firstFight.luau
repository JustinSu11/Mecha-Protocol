-- Checks the steps of the first fight, and plays a whole one with the real server code. Everything around it is a
-- stand-in.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")
local FxImages = require("../src/shared/FxImages")
local Steps = require("../src/shared/FirstFight")
local StarterKit = require("../src/shared/StarterKit")
local Damage = require("../src/shared/Damage")
local Parts = require("../src/shared/Parts")
local Repair = require("../src/shared/Repair")
local FirstSteps = require("../src/shared/FirstSteps")
local FreeRustbox = require("../src/server/FreeRustbox")
local BotBuilds = require("../src/server/BotBuilds")
local Paint = require("../src/shared/Paint")

local CFrame, Vector3 = roblox.CFrame, roblox.Vector3

local XBOX = { open = "Y", fire = "RT" }

-- The arrows on the ground lead to the red mech, which a new player starts 320 studs in front of. The starter mech is 62
-- studs wide, so an arrow closer than 31 to its middle hides behind it.
local function check(distance: number, glide: number)
	local arrows = Steps.arrows(distance, distance, glide)
	assert(#arrows >= 3, `Only {#arrows} arrows lead to a mech {distance} studs away`)
	local last = -math.huge
	for index, arrow in arrows do
		local name = `Arrow {index} of {#arrows}, {distance} studs away`
		assert(arrow.tip.ahead > arrow.back.ahead and arrow.back.ahead > last, `{name} doesn't point at the red mech`)
		last = arrow.back.ahead
		local edge = math.min(arrow.back.left, arrow.tip.left) - arrow.wide / 2
		local isBeside = arrow.back.ahead < 31
		assert(not isBeside or edge > 31, `{name} lies under the player's mech`)
	end
	-- The last one points into the circle around the red mech, which is about 60 studs to each side.
	local final = arrows[#arrows]
	local slope = (final.tip.left - final.back.left) / (final.tip.ahead - final.back.ahead)
	local lands = final.tip.left + slope * (distance - final.tip.ahead)
	assert(math.abs(lands) < 60, `The last arrow points {lands} studs past the red mech`)
end
for _, distance in { 200, 320, 700 } do
	for _, glide in { 0, 0.5, 0.99 } do
		check(distance, glide)
	end
end
assert(#Steps.arrows(320, 100, 0) == 0, "Arrows lead to a mech the player stands in front of")
for _, name in { "MarkArrow", "MarkArrowCore", "MarkCircle", "MarkCircleCore", "MarkGround", "MarkGroundCore" } do
	assert(fs.isFile(`effects/{name}.png`), `effects/{name}.png is missing`)
	assert(FxImages[name] and not string.find(FxImages[name], "//0$"), `{name} isn't uploaded`)
end

-- The prompts: one short line for every step and every kind of controls.
local stages: { Steps.Stage } = { "Walk", "Aim", "Break", "Crate", "Airlock" }
local inputs: { Steps.Input } = { "Keys", "Touch", "Gamepad" }
for _, stage in stages do
	for _, input in inputs do
		for _, state in { { true, false }, { false, false }, { true, true } } do
			local isPiloting, isMatchOn = state[1], state[2]
			local view = {
				input = input,
				isPiloting = isPiloting,
				hasAimed = true,
				hasCrateFailed = true,
				isMatchOn = isMatchOn,
				pad = XBOX,
			}
			local text = Steps.prompt(stage, view)
			local most = if input == "Touch" then 31 else 52
			assert(#text > 0 and #text <= most and not string.find(text, "\n"), `Too long: {text}`)
		end
	end
end
local view: Steps.View = { input = "Keys", isPiloting = true, hasAimed = false, hasCrateFailed = false, pad = XBOX }
assert(Steps.prompt("Aim", view) == "Put your crosshair on the red mech")
view.hasAimed = true
assert(Steps.prompt("Aim", view) == "Hold the left mouse button to fire")
-- "Hold fire" means don't shoot, so a phone names the button.
view.input = "Touch"
assert(string.find(string.lower(Steps.prompt("Aim", view)), "fire button", 1, true), Steps.prompt("Aim", view))
view.input = "Keys"
-- One press opens the free Rustbox. Only if that fails they hear where to open it themselves.
assert(Steps.prompt("Crate", view) == "Press X to open your free Rustbox")
view.isPiloting = false
assert(not string.find(Steps.prompt("Crate", view), "Shop"), "They are sent to the shop while it opens by itself")
view.hasCrateFailed = true
assert(string.find(Steps.prompt("Crate", view), "Shop"), "Nobody tells them where the Rustbox is")
view.isPiloting = true
-- A match that runs takes nobody in, so the prompt says when the next one opens and doesn't send them to an airlock.
assert(string.find(Steps.prompt("Airlock", view), "Walk into an airlock", 1, true))
view.isMatchOn = true
local later = Steps.prompt("Airlock", view)
assert(string.find(later, "after this one", 1, true) and not string.find(later, "Walk into", 1, true), later)
assert(Steps.isMatchOn("Fight") and Steps.isMatchOn("Launch") and Steps.isMatchOn("End"))
assert(not Steps.isMatchOn("Break") and not Steps.isMatchOn("Countdown") and not Steps.isMatchOn(nil))

-- A hangar with a yard has no airlocks to walk into.
view.hasYard = true
assert(Steps.prompt("Airlock", view) == "Press FIGHT for a real match")
view.isPiloting = false
assert(Steps.prompt("Airlock", view) == "Press FIGHT for a real match", "FIGHT works on foot too")
view.input, view.isPiloting = "Touch", true
assert(Steps.prompt("Airlock", view) == "Tap FIGHT")
view.input, view.hasYard = "Keys", nil

-- The marker: on its spot, or at the edge on the side to turn to.
local function marker(x: number, y: number, depth: number): string
	local left, top = Steps.markerAt(x, y, depth, 1000, 600, {})
	return `{left} {top}`
end
assert(marker(300, 200, 50) == "300 200" and marker(-900, 200, 50) == "40 200" and marker(1400, 700, 50) == "960 560")
assert(marker(300, 200, -50) == "960 300" and marker(800, 200, -50) == "40 300", "Behind the camera it is mirrored")

-- A phone on its side: the marker keeps out from under the prompt and its button.
local covered = { left = 240, right = 460, top = 6, bottom = 77 }
local across, down = Steps.markerAt(350, -300, 50, 705, 280, { covered })
assert(across == 350 and down == 98, "The marker covers the prompt")
across, down = Steps.markerAt(600, -300, 50, 705, 280, { covered })
assert(across == 600 and down == 40)

-- The same phone with all a pilot sees there: the prompt, Leave mech, Shop, the crosshair, Fire, an
-- ability, Jump and the thumbstick.
local controls: { Steps.Box } = {
	covered,
	{ left = 10, right = 160, top = 118, bottom = 162 },
	{ left = 10, right = 160, top = 168, bottom = 212 },
	{ left = 335, right = 369, top = 94, bottom = 128 },
	{ left = 607, right = 655, top = 70, bottom = 118 },
	{ left = 519, right = 567, top = 198, bottom = 246 },
	{ left = 610, right = 680, top = 190, bottom = 260 },
	{ left = 29, right = 103, top = 187, bottom = 261 },
}
for x = -100, 800, 20 do
	for y = -100, 380, 20 do
		for _, depth in { 50, -50 } do
			across, down = Steps.markerAt(x, y, depth, 705, 280, controls)
			assert(across >= 40 and across <= 665 and down >= 40 and down <= 240, `Off the screen for {x} {y}`)
			for _, box in controls do
				local isBeside = across <= box.left - 21 or across >= box.right + 21
				assert(isBeside or down <= box.top - 21 or down >= box.bottom + 21, `Under a control for {x} {y}`)
			end
		end
	end
end
-- A target behind the player used to put it under Leave mech.
across, down = Steps.markerAt(500, 100, -50, 705, 280, controls)
assert(across == 40 and down == 97)
-- With no room anywhere it stays put.
across, down = Steps.markerAt(350, 100, 50, 705, 280, { { left = 0, right = 705, top = 0, bottom = 280 } })
assert(across == 350 and down == 100)

local function newThing(name: string, at: any): any
	local attributes: { [string]: any } = {}
	local thing: any = { Name = name, gone = false, at = at }
	function thing.GetAttribute(_, key)
		return attributes[key]
	end
	function thing.SetAttribute(_, key, value)
		attributes[key] = value
	end
	function thing.GetPivot()
		return CFrame.new(thing.at)
	end
	function thing.Destroy()
		thing.gone = true
	end
	return thing
end

local function holder(children: { [string]: any }): any
	return {
		FindFirstChild = function(_, name)
			return children[name]
		end,
		GetChildren = function()
			local list = {}
			for _, child in children do
				table.insert(list, child)
			end
			return list
		end,
	}
end

local function newAirlock(x: number): any
	local platform = { Position = Vector3.new(x, 0, 500), Size = Vector3.new(136, 4, 136) }
	function platform.IsA()
		return true
	end
	return holder({ Platform = platform, HangarDoor = {} })
end
local yard = holder({ HangarRing = holder({ Airlocks = holder({ near = newAirlock(100), far = newAirlock(900) }) }) })
function yard.GetPivot()
	return CFrame.identity
end
-- What the stand-in route says comes next.
local corner: any = Vector3.new(1, 2, 3)
local zone =
	{ CFrame = CFrame.new(0, 100, -600), Position = Vector3.new(0, 100, -600), Size = Vector3.new(800, 200, 700) }

type World = {
	player: any,
	mech: any,
	save: any,
	other: any,
	targets: { any },
	destroyTarget: () -> (),
	hit: boolean,
	-- The player's own mech and the target, with the real damage rules.
	state: Damage.State,
	targetState: Damage.State,
	docked: boolean,
	boards: number,
	skip: () -> (),
	-- Lets the server look once more. Returns false once the first fight is over.
	tick: () -> boolean,
	guide: () -> string?,
}

-- Starts a server with one player on it whose save is `save`. `hangar` is "Yard" for one with a yard in the middle, where
-- "Full yard" has something in the way of the mech.
local function play(save: any, isLoading: boolean?, hangar: string?): World
	local player, other = newThing("Player", Vector3.zero), newThing("Other", Vector3.zero)
	player.UserId, player.Parent, player.Character = 7, "Players", if isLoading then nil else "body 1"
	local world: any = {
		player = player,
		mech = newThing("7", Vector3.zero),
		save = save,
		other = nil,
		targets = {},
		hit = false,
		state = Damage.new(StarterKit.build),
		targetState = Damage.new(StarterKit.build),
		docked = true,
		boards = 0,
		-- The steps the tracking heard about, each once, in the order they first came.
		reported = {},
	}
	-- A block for every part that is still on the mech, as the real one has them.
	function world.mech.GetChildren()
		local blocks = {}
		for index, placed in world.state.build do
			if world.state.attached[index] then
				table.insert(blocks, {
					Name = placed.id,
					IsA = function()
						return true
					end,
					GetAttribute = function(_, key)
						return if key == "Index" then index else nil
					end,
				})
			end
		end
		return blocks
	end
	function world.mech.GetBoundingBox()
		return CFrame.new(world.mech.at), Vector3.new(71, 91, 60)
	end
	function world.mech.PivotTo(_, frame)
		world.mech.at, world.mech.facing = frame.Position, frame.LookVector
	end
	local function report(step: string)
		if not table.find(world.reported, step) then
			table.insert(world.reported, step)
		end
	end
	local function pilotedBy(who)
		if who == other then
			return world.other
		end
		return if world.docked then nil else world.mech
	end
	local thread: thread
	local blocked = 0
	local modules = {
		BotBrain = { EASIEST = "easiest" },
		BotBuilds = BotBuilds,
		Bots = {
			add = function(mech, skill, targets, stays)
				assert(skill == "easiest" and stays == true, "The target is too hard or walks away")
				mech.enemies = targets
			end,
		},
		ClearSpot = nil :: any,
		PracticeTarget = nil :: any,
		Collisions = { add = function() end },
		Funnels = {
			firstFight = function(_, stage, inMech)
				report(if stage then `{stage}{if inMech then "" else " on foot"}` else "Done")
			end,
			skippedFirstFight = function(_, stage)
				report(`Skipped at {stage}`)
			end,
		},
		Docks = {
			piloted = pilotedBy,
			isDocked = function()
				return world.docked and not world.isDead
			end,
			board = function()
				if not player.Character then
					return false
				end
				world.docked = false
				world.boards += 1
				return true
			end,
			homeOf = function()
				return Vector3.zero
			end,
			rigPosition = function()
				return Vector3.new(4, 5, 6)
			end,
			handOver = function(who, mech)
				assert(who == player and mech == world.mech)
				world.handedOver = mech.at
			end,
		},
		MechAssembly = {
			create = function(build, ground)
				assert(#build == #StarterKit.build)
				-- The prompt calls it the red mech. Until 2026-12-25 its blocks were the color of bone.
				for _, placed in build do
					local red, green, blue = table.unpack(Paint.palette[placed.paint[1]].rgb)
					assert(red > 2 * green and red > 2 * blue, "The target isn't red")
				end
				return newThing("", ground.Position)
			end,
		},
		MechHealth = {
			add = function(mech, _, exploded)
				table.insert(world.targets, mech)
				world.destroyTarget = exploded
			end,
			YARD = "Yard",
			hitSince = function()
				return world.hit
			end,
			powerLeft = function()
				return if world.isTargetGone then 0 else Damage.powerLeft(world.targetState)
			end,
			hitPart = function(mech, index, amount, attacker)
				assert(mech == world.targets[1] and attacker == world.mech)
				if Damage.hit(world.targetState, index, amount).exploded then
					world.isTargetGone = true
					world.destroyTarget()
				end
			end,
			repair = function(mech, health)
				assert(mech == world.mech)
				local _, given = Repair.mend(world.state, health or math.huge)
				return given
			end,
		},
		PlayerData = {
			get = function()
				return world.save
			end,
			wait = function()
				return world.save
			end,
			-- What the real one does: the Rustbox, then the first steps.
			finishFirstFight = function(_, won)
				FreeRustbox.finishFight(world.save, won)
				FirstSteps.claim(world.save, won)
			end,
		},
		Practice = {
			nearest = function()
				return zone, if hangar then "Yard" else "Practice02"
			end,
		},
		PracticeRoute = {
			next = function()
				return corner
			end,
		},
	}
	local shared = { StarterKit = StarterKit, FirstFight = Steps, Parts = Parts }
	local services = {
		ReplicatedStorage = {
			Shared = shared,
			FindFirstChild = function()
				return {
					GetAttribute = function()
						return world.phase
					end,
				}
			end,
		},
		Players = {
			PlayerAdded = { Connect = function() end },
			GetPlayers = function()
				return { player, other }
			end,
		},
	}
	local options = {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			workspace = {
				FindFirstChild = function()
					return "Mechs"
				end,
				Raycast = function(_, from)
					return { Position = Vector3.new(from.X, 0, from.Z) }
				end,
				-- Something stands in the middle.
				GetPartBoundsInBox = function()
					blocked += 1
					return if blocked == 1 or hangar == "Full yard" then { "scrap" } else {}
				end,
			},
			script = { Parent = modules },
			require = function(module)
				return module
			end,
			CFrame = CFrame,
			Vector3 = Vector3,
			RaycastParams = {
				new = function()
					return {}
				end,
			},
			OverlapParams = {
				new = function()
					return {}
				end,
			},
			Enum = { RaycastFilterType = { Exclude = 1 } },
			task = {
				spawn = function(run, map, who)
					-- The other player only has a mech.
					if who == player then
						thread = coroutine.create(run)
						assert(coroutine.resume(thread, map, who))
					end
				end,
				wait = coroutine.yield,
			},
		},
	}
	modules.ClearSpot = luau.load(fs.readFile("src/server/ClearSpot.luau"), options)()
	modules.PracticeTarget = luau.load(fs.readFile("src/server/PracticeTarget.luau"), options)()
	local FirstFight = luau.load(fs.readFile("src/server/FirstFight.luau"), options)()
	function world.tick()
		if coroutine.status(thread) == "dead" then
			return false
		end
		assert(coroutine.resume(thread))
		return coroutine.status(thread) ~= "dead"
	end
	function world.guide()
		return player:GetAttribute("Guide")
	end
	function world.skip()
		FirstFight.skip(player)
	end
	FirstFight.start(yard)
	return world
end

local rig = Vector3.new(4, 5, 6)
local function newSave(): any
	return {
		firstFightDone = false,
		crates = {},
		extras = {},
		feats = {},
		builds = { StarterKit.build },
		selected = 1,
		scrap = 0,
		xp = 0,
	}
end

-- Until the target explodes, no other button asks for attention, unless the player leaves their mech.
do
	local watched = play(newSave(), true)
	local function isQuiet(): boolean
		return watched.player:GetAttribute("InFirstFight") == true
	end
	assert(isQuiet(), "SHOP shows for a moment while the player still loads")
	watched.player.Character = "body 1"
	assert(watched.tick() and isQuiet())
	watched.docked = true
	assert(watched.tick() and not isQuiet(), "A player who left their mech gets no SHOP")
	watched = play(newSave())
	watched.destroyTarget()
	assert(isQuiet() and watched.tick() and not isQuiet(), "SHOP stays away after the explosion")
	watched = play(newSave())
	watched.skip()
	assert(not watched.tick() and not isQuiet(), "SHOP stays away after skipping")
	assert(play({ firstFightDone = true, crates = {} }).player:GetAttribute("InFirstFight") == nil)
end

-- A whole first fight.
local world = play(newSave())
assert(world.boards == 1 and world.guide() == "Walk", "A new player starts in their mech")
local target = world.targets[1]
assert(#world.targets == 1 and target.Name == "Target7" and target:GetAttribute("Armed") == true)
assert(target:GetAttribute("TargetOf") == 7, "Somebody else could hurt this target in the yard")
assert((target.at - zone.Position).Magnitude > 110, "The target stands in the scrap")
assert(#target.enemies() == 0, "The target shoots someone who isn't there yet")
assert(world.tick() and world.player:GetAttribute("GuideAt") == corner, "The marker doesn't lead around the walls")
corner = nil
assert(world.tick() and world.player:GetAttribute("GuideAt") == target.at)
corner = Vector3.new(1, 2, 3)
world.mech:SetAttribute("Practice", "Practice02")
assert(world.tick() and world.guide() == "Aim" and #target.enemies() == 1)
world.hit = true
assert(world.tick() and world.guide() == "Break")
-- Leaving the mech shows the way back, without putting them in again.
world.docked = true
assert(world.tick() and world.guide() == "Walk" and world.boards == 1 and world.docked)
assert(world.player:GetAttribute("GuideAt") == rig and world.player:GetAttribute("GuideOnFoot"), "No way back")
-- They stay out until they get in by themselves, also as a new clone.
world.player.Character = "body 2"
assert(world.tick() and world.boards == 1 and world.docked, "It puts a player back in who left their mech")

-- Being destroyed in the practice arena is different: they never left. Between the explosion and waking up there is nothing to do, so nothing tells them to get in.
world = play(newSave())
target = world.targets[1]
world.mech:SetAttribute("Practice", "Practice02")
assert(world.tick() and world.guide() == "Aim")
world.hit = true
assert(world.tick() and world.guide() == "Break")
world.mech:SetAttribute("Practice", nil)
world.docked, world.isDead = true, true
assert(world.tick() and world.guide() == nil, "It tells a dead pilot to get in their mech")
world.isDead = false
-- Waking up as a new clone does.
world.player.Character = "body 2"
assert(world.tick() and world.boards == 2 and world.guide() == "Walk")
assert(not world.player:GetAttribute("GuideOnFoot"))
-- Someone who walks past the target into an airlock isn't sent out of it again.
world.player:SetAttribute("Ready", true)
assert(world.tick() and world.guide() == nil, "The prompt leads a ready player out of the airlock")
assert(world.player:GetAttribute("GuideAt") == nil, "The marker leads a ready player out of the airlock")
world.player:SetAttribute("Ready", false)
assert(world.tick() and world.guide() == "Walk", "The prompt is gone after stepping out of the airlock")
assert(world.save.crates.Rustbox == nil and not world.save.firstFightDone)
-- The kill repairs their mech, so nothing is left to do before the Rustbox.
world.destroyTarget()
assert(world.tick() and world.guide() == "Crate")
assert(world.save.crates.Rustbox == 1 and world.save.firstFightDone)
-- Two more from matches. Opening any of the three will do.
world.save.crates.Rustbox = 3
assert(world.tick() and world.guide() == "Crate" and world.save.crates.Rustbox == 3, "The Rustbox came twice")
world.docked = true
assert(world.tick() and world.boards == 2, "The player was put back in before opening the Rustbox")
world.save.crates.Rustbox = 2
assert(world.tick() and world.guide() == "Airlock", "The prompt stays after opening a crate")
world.docked = false
assert(world.tick() and world.player:GetAttribute("GuideAt").X == 100)
-- While a match runs, no airlock takes them, so nothing marks one.
for _, phase in { "Launch", "Fight", "End" } do
	world.phase = phase
	assert(world.tick() and world.guide() == "Airlock")
	assert(world.player:GetAttribute("GuideAt") == nil, `It marks an airlock during {phase}`)
end
world.phase = "Break"
assert(world.tick() and world.player:GetAttribute("GuideAt").X == 100, "No way to an airlock after the match")
world.other = newThing("8", Vector3.new(110, 0, 500))
assert(world.tick() and world.player:GetAttribute("GuideAt").X == 900, "It leads to someone else's airlock")
world.player:SetAttribute("Ready", true)
assert(not world.tick() and world.guide() == nil and target.gone, "The first fight left something behind")
-- A real match ends it, and nothing puts them back in their mech afterwards.
local fought = play(newSave())
fought.mech:SetAttribute("InMatch", true)
assert(not fought.tick() and fought.guide() == nil and fought.targets[1].gone, "The guide goes on after a real match")
assert(fought.boards == 1)
-- The onboarding funnel hears every step in the order the design doc gives, and that the player was in their mech.
local inMech: { string } = {}
for _, step in world.reported do
	if not string.find(step, "on foot") then
		table.insert(inMech, step)
	end
end
local order = table.concat(inMech, ", ")
assert(order == "Walk, Aim, Break, Crate, Airlock, Done", `The tracking heard {order}`)

-- A player whose body is still loading isn't told to get in their mech.
world = play(newSave(), true)
assert(world.guide() == nil and not world.player:GetAttribute("GuideOnFoot"), "The rig prompt flashes while loading")
world.player.Character = "body 1"
assert(world.tick() and world.boards == 1 and world.guide() == "Walk")
assert(not world.player:GetAttribute("GuideOnFoot"))

-- Skipping ends it for good. The Rustbox comes after their first match, which tests/freeRustbox.luau checks.
world = play(newSave())
world.skip()
assert(not world.tick() and world.guide() == nil and world.targets[1].gone)
assert(table.find(world.reported, "Skipped at Walk"), "Skipping wasn't tracked")
assert(world.save.firstFightDone and (world.save.crates.Rustbox or 0) == 0)
-- Skipping once the target is beaten keeps what beating it gives, once: the Rustbox and the 300 Scrap of its first step.
world = play(newSave())
world.destroyTarget()
world.skip()
world.skip()
assert(not world.tick())
assert(world.save.crates.Rustbox == 1, "Skipping after the kill loses the Rustbox")
assert(world.save.scrap == 300, `Skipping after the kill paid {world.save.scrap} Scrap for the target`)
local again = play(world.save)
again.skip()
assert(#again.targets == 0 and world.save.crates.Rustbox == 1 and world.save.scrap == 300, "It paid twice")
-- Skipping before the target is beaten earns neither.
world = play(newSave())
world.skip()
assert(world.save.scrap == 0 and not world.save.crates.Rustbox)
-- Skipping at the end keeps the Rustbox.
world = play(newSave())
world.destroyTarget()
assert(world.tick() and world.guide() == "Crate")
world.skip()
assert(not world.tick() and world.save.crates.Rustbox == 1 and world.save.scrap == 300)
-- A player who leaves takes the target along, and can try again next time.
world = play(newSave())
world.player.Parent = nil
assert(not world.tick() and world.targets[1].gone and not world.save.firstFightDone)
-- Nobody gets a second one.
world = play({ firstFightDone = true, crates = {} })
assert(#world.targets == 0 and world.guide() == nil and world.boards == 0)
-- The target can shoot off what they need to beat it. A new player always gets it back, because a valid mech has a way
-- to move and a way to deal damage.
local function breakOff(damaged: World, id: string)
	for index, placed in damaged.state.build do
		if placed.id == id then
			Damage.hit(damaged.state, index, 1e4)
		end
	end
end
local function has(damaged: World, kind: string): boolean
	for index, placed in damaged.state.build do
		if damaged.state.attached[index] and Parts.list[placed.id].kind == kind then
			return true
		end
	end
	return false
end
for _, lost in { { "JunkCannon", "Weapon" }, { "JunkLeg", "Movement" } } do
	world = play(newSave())
	world.mech:SetAttribute("Practice", "Practice02")
	world.hit = true
	assert(world.tick() and world.tick() and world.guide() == "Break")
	breakOff(world, lost[1])
	assert(not has(world, lost[2]))
	assert(world.tick() and has(world, lost[2]), `Stuck without a {lost[2]} part`)
end
-- Losing one of the two legs still leaves a way to move, so the kill brings that back.
world = play(newSave())
world.mech:SetAttribute("Practice", "Practice02")
assert(world.tick())
Damage.hit(world.state, 7, 1e4)
assert(world.tick() and not world.state.attached[7], "The lesson repairs what doesn't keep them from finishing")

-- In a hangar with a yard, a new player starts face to face with the target. In a test of the first 10 seconds on
-- 2027-01-01, whoever started in the dock and couldn't read never learned what to do there.
world = play(newSave(), false, "Yard")
target = world.targets[1]
assert(world.boards == 1 and world.handedOver == world.mech.at, "The mech that the server moved isn't the player's")
local between = target.at - world.mech.at
local flatly = Vector3.new(between.X, 0, between.Z)
assert(math.abs(flatly.Magnitude - 320) < 1, `The target is {flatly.Magnitude} studs away`)
assert(world.mech.facing:Dot(flatly.Unit) > 0.999, "The player looks past the target")
assert(world.guide() == nil, `It says {world.guide()} before the weapons are on`)
-- `tests/firstView.luau` shoots from a crosshair at this height.
local above = world.mech:GetAttribute("LookAt") - target:GetPivot().Position
assert(above == Vector3.new(0, 5, 0), `The crosshair starts {above} from the middle of the target`)
world.mech:SetAttribute("Practice", "Yard")
assert(world.tick() and world.guide() == "Aim" and world.boards == 1)
-- With something in the way they start in their dock, and the marker leads them out.
world = play(newSave(), false, "Full yard")
assert(world.boards == 1 and world.mech.at == Vector3.zero and world.guide() == "Walk")
-- So do players in a hangar with practice arenas.
world = play(newSave())
assert(world.mech.at == Vector3.zero and world.guide() == "Walk")

-- Someone who only holds the trigger hits the front and then the middle. What is left of the target is its gun on the
-- ground, under their crosshair. It explodes then, as their kill.
world = play(newSave(), false, "Yard")
world.mech:SetAttribute("Practice", "Yard")
world.hit = true
Damage.hit(world.targetState, 5, 1e4)
assert(world.tick() and world.guide() == "Break", "The target exploded without its front")
Damage.hit(world.targetState, 1, 1e4)
assert(world.tick() and world.guide() == "Crate", "What is left of the target never explodes")
assert(world.save.crates.Rustbox == 1)
-- Shooting off its gun isn't enough.
world = play(newSave(), false, "Yard")
world.mech:SetAttribute("Practice", "Yard")
world.hit = true
Damage.hit(world.targetState, 9, 1e4)
assert(world.tick() and world.guide() == "Break", "The target exploded with its whole body")

-- The target belongs to one new player. Two of them can train in the same practice arena, and nobody else can take
-- that lesson from them: not by shooting their target, and their target can't hurt anyone else. Real damage code.
do
	local Damage = require("../src/shared/Damage")
	local standIns: { [string]: any } = {
		Achievements = require("../src/shared/Achievements"),
		BuildRules = require("../src/shared/BuildRules"),
		Damage = Damage,
		Energy = { refill = function() end },
		FirstFight = Steps,
		Fights = { record = function() end },
		MechAssembly = {
			partsOf = function(block)
				return { block:GetAttribute("Index") }
			end,
		},
		MechDrive = {},
		MechStats = {},
		Passives = require("../src/shared/Passives"),
		Recoil = require("../src/shared/Recoil"),
		Repair = require("../src/shared/Repair"),
		Shove = require("../src/shared/Shove"),
		WreckNotice = {},
	}
	local services = {
		Debris = {},
		Players = {
			GetPlayerByUserId = function()
				return nil
			end,
		},
		ReplicatedStorage = { Shared = standIns },
	}
	-- The mechs that a hit pushed.
	local pushed: { any } = {}
	standIns.MechDrive.tip = function(mech)
		table.insert(pushed, mech)
	end
	-- What the damage code does once a shot is through.
	local later: { any } = {}
	local health = luau.load(fs.readFile("src/server/MechHealth.luau"), {
		environment = {
			game = {
				GetService = function(_, name)
					return services[name]
				end,
			},
			script = { Parent = standIns },
			Vector3 = Vector3,
			require = function(module)
				return module
			end,
			Instance = {
				new = function()
					return {}
				end,
			},
			task = {
				spawn = function() end,
				defer = function(run, ...)
					table.insert(later, { run = run, with = { ... } })
				end,
			},
		},
	})()

	local function fighter(mech: any): any
		local blocks = {}
		for index, placed in StarterKit.build do
			local block: any = { Name = placed.id, Position = Vector3.new(0, 10, 0) }
			function block.IsA()
				return true
			end
			function block.GetAttribute(_, key)
				return if key == "Index" then index else nil
			end
			table.insert(blocks, block)
		end
		function mech.GetChildren()
			return blocks
		end
		mech.PrimaryPart = { Position = Vector3.new(0, 10, 100) }
		mech.Destroying = { Once = function() end }
		mech:SetAttribute("Armed", true)
		mech:SetAttribute("Practice", "Practice02")
		health.add(mech, StarterKit.build, function() end)
		return mech
	end
	world = play(newSave())
	local mine, theirs = fighter(world.targets[1]), fighter(newThing("8", Vector3.zero))
	local owner = fighter(newThing("7", Vector3.zero))
	local function deals(attacker: any, target: any): number
		return (health.hitPart(target, 1, 1, attacker, "Shot"))
	end
	assert(deals(owner, mine) == 1, "A new player can't hurt their own target")
	assert(deals(theirs, mine) == 0, "Someone else damaged a new player's target")
	assert(deals(mine, theirs) == 0, "A target damaged someone it doesn't belong to")
	assert(deals(mine, owner) == 1, "The target can't shoot back")
	assert(deals(owner, theirs) == 1 and deals(theirs, owner) == 1, "Players in a practice arena can't fight")
	-- On 2026-12-25 the target's first shots knocked a new player over, who then lay there for seconds. Everyone else still
	-- pushes what they hit.
	table.clear(pushed)
	deals(owner, mine)
	deals(theirs, owner)
	assert(pushed[1] == mine and pushed[2] == owner, "A hit doesn't push a mech anymore")
	table.clear(pushed)
	assert(deals(mine, owner) == 1 and #pushed == 0, "The target can knock a new player over")
	-- On 2026-12-25 a new player who read the prompt for eight seconds lost the whole mech to one shot and had to walk
	-- back from the dock. The design doc says they can always finish the lesson. The shot repairs their mech instead.
	assert(health.condition(owner) < 1, "Nothing to repair, so this shows nothing")
	assert(health.hitPart(owner, 1, 1e4, mine, "Shot", nil, nil, 100) == 0, "The target's shot hurt before the repair")
	for _, call in later do
		call.run(table.unpack(call.with))
	end
	assert(health.condition(owner) == 1, "The target destroyed a new player's mech in the lesson")
	-- Missiles, arms and abilities go by this, so they don't pick it either.
	assert(table.find(health.enemiesOf(owner), mine) and table.find(health.enemiesOf(mine), owner))
	assert(not table.find(health.enemiesOf(theirs), mine), "Their missiles home onto someone else's target")
	assert(not table.find(health.enemiesOf(mine), theirs), "The target's missiles home onto someone else")
end
print("ok: the prompts, the marker and every step of the first fight")
