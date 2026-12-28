--!strict
-- A film that can't be built has to leave nothing behind. The hangar's light stands still for good while the folder CrateFilm is
-- in the world, and the camera and the yard would stay as the film left them.
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

-- What the film is made of, in the order of its file.
local PARTS = {
	"KingpinCrate",
	"KingpinGround",
	"KingpinGun",
	"FilmLayers",
	"FilmNameCard",
	"FilmLight",
	"FilmSparks",
	"FilmSky",
	"FilmHaze",
	"FilmClearing",
	"FilmWide",
}
local function named(): any
	return {
		WaitForChild = function(_, name: string): string
			return name
		end,
	}
end

-- Builds the film with stand-ins that each change the world once. `torn` breaks right after it did. Returns how many changes are
-- left, whether the film's folder is, and the error.
local function try(torn: string?): (number, boolean, any)
	local changes = 0
	local world: any = { CurrentCamera = {} }
	local isThere = false
	local modules: { [string]: any } = {
		FilmTracks = {
			openAll = function()
				return {}
			end,
		},
		KingpinLamps = {},
		TvScale = {},
		FilmKit = {
			trickle = function()
				return function() end
			end,
		},
		KingpinShots = { OUT = 0, CLEAR = {}, SHOTS = {}, LASTS = 0 },
	}
	for _, name in PARTS do
		modules[name] = {
			new = function(stage: any): any
				changes += 1
				table.insert(stage.undo, function()
					changes -= 1
				end)
				assert(name ~= torn, `{name} is missing`)
				return {}
			end,
		}
	end
	local KingpinFilm = luau.load(fs.readFile("src/client/KingpinFilm.luau"), {
		environment = {
			game = {
				GetService = function()
					return {
						WaitForChild = named,
					}
				end,
			},
			script = { Parent = named() },
			require = function(name: string): any
				return assert(modules[name], name)
			end,
			workspace = world,
			CFrame = roblox.CFrame,
			Vector3 = roblox.Vector3,
			Instance = {
				new = function(): any
					return setmetatable({
						Destroy = function()
							isThere = false
						end,
					}, {
						__newindex = function(_, key: string, value: any)
							if key == "Parent" then
								isThere = value == world
							end
						end,
					})
				end,
			},
		},
	})()
	local worked, made = pcall(KingpinFilm.new, { frame = roblox.CFrame.new(), tracks = {}, heads = {} })
	if worked then
		assert(not torn and isThere and changes == #PARTS, "the stand-in of the film doesn't work")
		made.clear()
	end
	return changes, isThere, if worked then nil else made
end

local left, isThere = try(nil)
assert(left == 0 and not isThere, "a film that is over leaves something behind")
for _, name in PARTS do
	local problem
	left, isThere, problem = try(name)
	assert(not isThere, `without {name} the film's folder stays, and the hangar's light with it`)
	assert(left == 0, `without {name} the film leaves {left} changes behind`)
	assert(string.find(tostring(problem), name), `nobody hears that {name} is missing`)
end
print("ok: a crate's film that can't be built puts everything back")
