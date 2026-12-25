--!nocheck
local fs, serde = require("@lune/fs"), require("@lune/serde")
local builds = serde.decode("json", fs.readFile("/tmp/duel-builds.json"))
local V = require("./variants")(builds, require("../../../src/shared/MechLayout"))
local a = require("@lune/process").args
require("./duel").run(V[a[1]] or builds[a[1]], builds[a[2]], { miss = 2, reaction = 0.4, holds = 1e9, chase = true, sinks = a[4] == "1", apart = tonumber(a[3]), trace = true }, tonumber(a[5]))
