# Stelle

[日本語](README.md)

**Stelle** is a small RPG written in Cerune. Play Chapter 1 in the terminal, on a Cerune map or in the browser preview. All three use [world.ceru](src/world.ceru) for movement and exploration. A battle demo is also available.

## Play Chapter 1 on the map

[![The player beside Lyuna in a forest village](docs/images/chapter1.png)](src/chapter1_map.ceru)

On Windows x64, extract the compiler and GUI from [Cerune v0.12.0](https://github.com/Cerune-Lang/Cerune/releases/tag/v0.12.0) and put both on PATH. From the Stelle root run

```powershell
cerune-gui --size 432x548 -- run src/chapter1_map.ceru
```

Tab to the map, then use the arrow keys to walk one tile at a time. Enter or Investigate searches your current tile. Start by speaking to Lyuna where you stand. After using a button, Tab back to the map. The [replay](scripts/chapter1_map.txt) follows the path across the bridge to the diary.

## Play in the browser (2D preview)

**Keyboard controls also work from Windows PowerShell.** The existing Cerune `world.ceru` continues to own movement, events and state transitions. JavaScript handles only 2D rendering and input. A localhost-only Python HTTP server launches Cerune over pipes; this is not yet a standalone packaged game or a WebAssembly build.

From the Stelle repository root, with Python 3 and Cerune installed:

```powershell
python browser/server.py --binary cerune --port 8765
```

Open <http://127.0.0.1:8765/>. The 2D map **fills the browser viewport**. Use the **Menu** at the top right for controls and options rather than a permanent sidebar. Hold **arrows / WASD** for continuous eight-direction movement, **E / Space** to interact, and **R** to restart after confirmation. Dialogue appears over the bottom of the map and can be dismissed. The menu provides fullscreen mode and optional on-screen movement buttons. Stop the server with Ctrl+C.

To talk to Lyuna, face her from the adjacent tile and interact. The hero starts facing right, so E works immediately at the starting position. Direction changes even when movement is blocked. Presentation text is localized for the browser, but the story and progression rules are unchanged in `src/world.ceru`. The server is **for local use only**, not public hosting.

```sh
python3 scripts/check_browser.py --binary cerune
python3 scripts/check_browser_http.py --binary cerune
```

Both maps draw the village before the hero. The bridge stays underfoot as you cross it, and the star shard disappears when you pick it up.

The [browser bridge](src/browser_bridge.ceru) normally emits `STELLE/3` with `@` marking the hero. The server requests `--terrain` for `STELLE/4`, which adds the symbol under the hero just before `END`. HTTP clients can read this symbol in `underfoot` alongside the existing `tiles`.

The first check covers the initial state, movement, restart and invalid input. It compares all 75 frames of the walk to the diary on IR, MIR, SSA and VM. The second check starts a temporary local server and verifies the responses before and after picking up the shard.

## Run

Build or install the latest [Cerune](https://github.com/Cerune-Lang/Cerune).

```sh
cerune check src/main.ceru
cerune run src/main.ceru
```

Choose `1` to attack, `2` to heal, or `3` to escape. Incorrect input does not consume a combat turn. The battle ends on victory, defeat, escape or EOF. The prompt is explicitly flushed before input.

**Connection limitations:** Cerune's `std:io::read_line` supports Linux terminals and Windows/Linux files and pipes. **Direct Windows PowerShell/console input is currently unsupported** by the Cerune stdin contract; use WSL/Linux or pipe input from a file. For example, from PowerShell:

```powershell
"1`n1`n1" | Set-Content -Encoding utf8 commands.txt
cmd /c "cerune run src/main.ceru < commands.txt"
```

For the original noninteractive demo:

```sh
cerune run src/demo.ceru
```

## Structure

| File | Responsibility |
| --- | --- |
| `src/battle.ceru` | RPG rules and pure `advance(state, action) -> Turn`, plus legacy presentation wrapper |
| `src/main.ceru` | Interactive stdin command loop |
| `src/demo.ceru` | Original scripted battle |
| `src/engine_checks.ceru` | State-transition checks |
| `scripts/check_engine.py` | Differential tests of battle transitions |
| `scripts/check_interactive.py` | Eight scripted input scenarios over four execution routes |

The engine remains a small game-specific foundation rather than a general-purpose framework. UI/input can change without rewriting damage, potion or enemy-turn rules.

## Checks

```sh
python3 scripts/check_engine.py --binary cerune
python3 scripts/check_interactive.py --binary cerune
```

The interactive checks feed exact bytes through pipes (not Windows console input), covering victory, escape, invalid actions, healing, potion depletion, defeat, CRLF, final lines without newline and EOF. CI installs Cerune v0.12.0 with [setup-cerune](https://github.com/Cerune-Lang/setup-cerune).

## Chapter 1: The Village Without a Bridge (preview)

A playable story vertical slice is available separately from the existing battle demo:

```sh
cerune run src/chapter1.ceru
```

Move with `w`/`a`/`s`/`d`, investigate the current tile with `e`, or quit with `q`. Press Enter after each command. The `@` symbol marks your position. Speak with Lyuna at the starting tile to receive the star lantern, find a star shard in the forest, reactivate the beacon, cross the restored bridge and read the diary in the house. There is no combat in this preview yet.

The world rules and tile view are in `src/world.ceru`; text presentation and terminal input are in `src/chapter1.ceru`. This separation is intended to allow a later 2D renderer to use the same world state without duplicating the puzzle rules.

```sh
python3 scripts/check_chapter1.py --binary cerune
```

As with the existing interactive battle, Linux or WSL with a Linux-native Cerune binary is needed for a real terminal session; native Windows consoles are not supported by the current Cerune stdin contract.
