# Mecha Protocol

A Roblox arena game where you build, paint and fight your own mech.

Code lives here and syncs into Studio with [Rojo](https://rojo.space). The map, models and UI live in Studio through Team Create.

The full game design is in [docs/DESIGN.md](docs/DESIGN.md).

## Set up (once)

1. Install [Git](https://git-scm.com), [Roblox Studio](https://create.roblox.com) and [Rokit](https://github.com/rojo-rbx/rokit#installation). Restart your terminal afterwards.
2. Get the code and its tools:

   ```
   git clone https://github.com/JustinSu11/Mecha-Protocol.git
   cd Mecha-Protocol
   rokit install
   rojo plugin install
   ```

3. Run `lune run check`. It should end with "All checks passed."

In VS Code, the Luau Language Server, StyLua and Selene extensions show the same problems as you type.

## Every time you work

1. `git switch dev`, `git pull`, then `git switch -c feat/your-change`.
2. Open the shared Team Create place in Studio.
3. Run `rojo serve`, then click **Connect** in Studio's Rojo plugin.
4. Edit files in `src/`, not scripts in Studio.
5. Run `lune run check`, push your branch and open a pull request into `dev`. It merges itself when CI passes. Open it as a draft if it should wait.

Team Create is shared live, so only one person should have Rojo connected to the shared place at a time. To test a branch on your own, run `rojo build -o build/test.rbxl` and open that file. It has the code but not the map.

## Branches

| Branch | What it is | How code gets in |
|---|---|---|
| `feat/...`, `fix/...` | One task | You or your agent push to it |
| `dev` | Finished work, ready to playtest | Automatically, when a PR's CI passes |
| `main` | Production | A release PR from `dev`, merged by hand after a playtest |

To release, playtest `dev` in Studio, then tell your agent "release dev to main". Publish to Roblox only from `main`.

## Rules for AI agents

Both of our agents follow [AGENTS.md](AGENTS.md). `CLAUDE.md` imports it, so edit only `AGENTS.md`.
