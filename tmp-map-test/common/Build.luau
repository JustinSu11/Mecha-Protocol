--!nocheck
-- For the test copy only. Puts the map together in Edit, in two steps: first Build.ground(), then save the file, then
-- Build.wrecks(). Both print what they did.
local Box = script.Parent
local yard = workspace.SoloYard

local Build = {}

function Build.ground()
	local Look, Ground = require(Box.Look), require(Box.Ground)
	local began = os.clock()
	workspace.Terrain:Clear()
	Ground.write(yard)
	Look.hideLifts(yard, false)
	Ground.marks(yard)
	Look.hideLifts(yard, true)
	Ground.pools(yard)
	Ground.compare(yard, 5000)
	print(`MAPTEST the ground of {Box:GetAttribute("MapName")} is done after {math.round(os.clock() - began)} s`)
end

function Build.wrecks()
	local Look = require(Box.Look)
	local began = os.clock()
	local wrecks = require(Box.Make)()
	print("MAPTEST modules", wrecks.kit(), "small things", wrecks.small(), "fixed", wrecks.landmarks(yard))
	Look.roll(yard)
	Look.count(yard)
	Look.light()
	print(`MAPTEST {Box:GetAttribute("MapName")} stands after {math.round(os.clock() - began)} s`)
end

return Build
