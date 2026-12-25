--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local all, some = require("../builds"), {}
for _, name in { "buzzsaw", "buzzsawCloak", "gorilla", "gorillaCloak", "gunCar", "gunWalker", "full", "guns", "starter" } do some[name] = all[name] end
fs.writeFile("/tmp/duel-builds.json", serde.encode("json", some))
