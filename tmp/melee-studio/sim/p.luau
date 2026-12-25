--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local b = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local ML = require("../../../src/shared/MechLayout")
local function t(label, ...) local n = table.clone(b.buzzsaw) for _, x in {...} do table.insert(n, x) end local ok, p = pcall(ML.problems, n) print(label, ok, type(p)=="table" and table.concat(p, " | ") or p) end
t("plain")
t("thr one", { id = "JunkThruster", parent = 11, cell = { x = -1, y = 0, z = 3 }, face = 6 })
t("thr", { id = "JunkThruster", parent = 11, cell = { x = -1, y = 0, z = 3 }, face = 6 }, { id = "JunkThruster", parent = 12, cell = { x = 0, y = 0, z = 3 }, face = 6 })
t("thr top", { id = "JunkThruster", parent = 9, cell = { x = -1, y = 1, z = 1 }, face = 1 })
print(b.buzzsawCloak[#b.buzzsawCloak].id) for _, p in b.buzzsawCloak do if p.id == "JunkCloak" then print(serde.encode("json", p)) end end
