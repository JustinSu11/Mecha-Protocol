# Studio job 6: what a phone gets from the remade parts

A LOCAL copy only. Reading and measuring, no changes to the game. Run it after the two legs of job 4, before the other twelve parts. The result decides whether a fix has to be merged before 9 PM.

The same 32-mech scene as job 3 (`speed-measure.luau`), a fresh playtest for each run, with a phone picked in Studio's device emulator **before** play starts:

- **P-A:** phone, today's parts
- **P-B:** phone, remade parts
- **C-A, C-B:** only if quick: the memory numbers of the same scene without the emulator

Read for each run, after 12 seconds:

1. `UserInputService.PreferredInput` and `TouchEnabled`. On the phone it has to say Touch.
2. How many `Weld`s named `Cover` are below the mechs in Workspace, and how many models named `FullSkin`. By the code a phone gets **0 covers**: the detailed meshes are only laid over parts on a computer. Name the parts if it isn't 0.
3. Triangles and draw calls (as in job 3).
4. Memory from the client: `Stats:GetMemoryUsageMbForTag` for `GraphicsMeshParts`, `GraphicsTexture`, `Instances` and `GetTotalMemoryUsageMb()`.
   Read the same numbers once more for the hangar with no mech in it, so the share of the mechs is clear.
5. `RenderFidelity` of ten meshes of a remade model in PartModels, five plain and five of a `Full` one. Expected: Automatic.
6. If Studio lets you set the graphics level for the playtest: triangles of P-B at the lowest level too. Write down the old setting first and put it back afterward.

`upload/results/6/results-6.md`: one table, then one line: does a phone show any detailed model, yes or no. Say that this is Studio on a PC and not a real phone. Push, tell me, go on with job 4.
