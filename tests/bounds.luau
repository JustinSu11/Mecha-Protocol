--!strict
local Bounds = require("../src/server/Bounds")

local size = { 860, 210, 730 }
assert(Bounds.contains({ 0, 0, 0 }, size) and Bounds.contains({ 430, -105, 365 }, size), "The edge counts")
assert(not Bounds.contains({ 431, 0, 0 }, size))
assert(not Bounds.contains({ 0, 106, 0 }, size))
assert(not Bounds.contains({ 0, 0, -366 }, size))

local function near(a: number, b: number): boolean
	return math.abs(a - b) < 1e-9
end
assert(Bounds.shareInside({ 0, 0, 0 }, { 100, 50, -100 }, size) == 1, "A short shot stays inside")
assert(near(Bounds.shareInside({ 0, 0, 0 }, { 860, 0, 0 }, size), 0.5), "Stops at the wall it faces")
assert(near(Bounds.shareInside({ 0, 0, 0 }, { -1720, 0, 0 }, size), 0.25), "Both directions")
assert(near(Bounds.shareInside({ 330, 0, 0 }, { 1000, 0, 1000 }, size), 0.1), "The first wall in the way counts")
assert(Bounds.shareInside({ 430, 0, 0 }, { 10, 0, 0 }, size) == 0, "Nothing gets out from the edge")
assert(Bounds.shareInside({ 430, 0, 0 }, { -10, 0, 0 }, size) == 1, "Shooting inward from the edge works")
print("ok: points in and out of a box, and where shots leave it")
