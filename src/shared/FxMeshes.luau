--!strict
-- The Roblox ids of the meshes that effects are made of, by name. `models/fx/shield.py` builds them. A mesh has to be
-- uploaded and named here before anything can show it, and `tests/vfx.luau` fails until every one is.
-- `ShieldBall` is the smooth ball of a shield's bubble, with a radius of 1 stud. `ShieldTile` is one tile of its honeycomb,
-- with corners 1 stud from its middle.
local FxMeshes: { [string]: string } = {}

return FxMeshes
