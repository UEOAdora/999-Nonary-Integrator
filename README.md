# 999 Nonary Integrator

**[简体中文说明](README.zh-CN.md)** · [Download ZIP](https://github.com/UEOAdora/999-Nonary-Integrator/archive/refs/heads/main.zip) · [Compatibility & CLI](docs/reference.md) · [Copyright and risks](NOTICE.txt)

Add Japanese or English voice acting from your PC copy of *Nine Hours, Nine Persons, Nine Doors* to your Nintendo DS copy. Keep the DS dual-screen presentation and final puzzle, or add a bilingual flowchart for revisiting scenes.

**First playthrough? Choose Voice only.** The flowchart is experimental. AllTest is for development and exposes spoilers. Back up your saves before playing.

[v0.29 Bugfix notes](CHANGELOG.md) · Flowchart jumps now restore room exploration markers for decks A, B, C and E when the selected checkpoint has the corresponding map.

**In-game audio**　New saves default to 150 voice, 100 music and 100 SFX. In either mode, open the story menu with the D-pad and press SELECT. Use up/down to choose voice, music or SFX and left/right to adjust in steps of 10. Press A to apply or B to cancel. Save in-game to keep your settings. Voice goes up to 150, music and SFX to 100. Existing saves retain their levels. Voice gain is applied before encoding with soft limiting for loud peaks.

| Voice only · new save | Flowchart · new game | AllTest · unrestricted |
|:---:|:---:|:---:|
| ![Saving a new game with Voice only](docs/screenshots/en/voice-only.png) | ![Only the prologue is available on a new game](docs/screenshots/en/fresh-chart.png) | ![English chart with all nodes available](docs/screenshots/en/alltest-chart.png) |

## Pick a mode

| Mode | What changes | Save behavior |
|---|---|---|
| **Voice only** · default | Adds voices and keeps the original Start menu. | No extra flowchart tracking. |
| **+ Flow EN / + Flow ZH** · experimental | Adds voices and a 63-node English or Chinese flowchart, including story scenes between escape rooms. | The beginning and recorded visits are selectable. Other nodes stay locked. |
| **AllTest** · developer option | Tick this after choosing a flowchart language. All 63 nodes become selectable even on a fresh save. | Skips the visit check. It does not grant items or complete routes. **Use a separate save.** |

Audio, flowchart language and game text are independent. For example, an English DS game can use Japanese voices and a Chinese chart. The original dialogue stays in English.

**Voice acting during the final puzzle** · The PC and DS versions have different final puzzles. All modes keep the original DS Sudoku and dual-screen presentation. The Sudoku instructions are text-only by design. Dialogue shared by both versions before and after the puzzle still uses PC voices matched line by line.

## Build on Windows

1. Install **64-bit Python 3.12** with pip and Tcl/Tk. Download and extract the ZIP, then run **Run.cmd**. First launch needs internet access to install dependencies. Your game files are processed locally.
2. Select an unvoiced **US English ROM (BSKE)** or the supported **ACG Chinese translation of the Japanese ROM (BSKJ)**. [Check versions and file hashes](docs/reference.md).
3. Select your PC game folder. The tool searches subfolders for **ze1_data.bin** and checks the archive. The folder can have any name. If it finds multiple copies, choose a narrower folder.
4. Choose the audio language and mode. With a chart enabled, the default portraits use eight DS sprites and Junpei from PC. You can also choose all PC portraits or numbers.
5. Pick a **new** output filename and click **Build**. Start the resulting DS game in your emulator. Keep each build's saves separate and avoid loading save states from other builds.

![Windows builder with English audio and Flow EN selected](docs/screenshots/en/builder.png)

## Revisit a scene

In a flowchart build, choose **Start / New Game** at the title screen. **Continue** uses the game's normal load path. Use the **D-pad** to move, **A** to select, **A** again to jump, or **B** to cancel or go back. Save in game to keep new visits.

The chart remembers selected story flags. It cannot restore every inventory item, file or route condition. Old read markers and endings may appear without a selectable checkpoint. Saving after a jump can overwrite your previous progress.

### Standard flowchart

| New game | Confirm the prologue | After confirming |
|:---:|:---:|:---:|
| ![Only the prologue is selectable](docs/screenshots/en/fresh-chart.png) | ![Confirming the prologue with A](docs/screenshots/en/prologue-confirm.png) | ![The game saves at the prologue](docs/screenshots/en/prologue-save.png) |

These screenshots show a fresh US game. Select Start and press A twice to begin the prologue. The chart follows recorded visits, so unvisited parallel branches can stay hidden. The screenshots use eight DS portraits and Junpei from PC.

### AllTest · development only

| Select a scene | Confirm with A | Resume in game |
|:---:|:---:|:---:|
| ![Select Exit after the third-class cabin](docs/screenshots/en/alltest-chart.png) | ![AllTest confirmation screen](docs/screenshots/en/alltest-confirm.png) | ![Cutscene after leaving the cabin](docs/screenshots/en/alltest-exit.png) |

AllTest lets a fresh US game jump directly to an unvisited scene. Screens captured on desktop melonDS DS. Four ending sequences were checked with existing saves on the ACG Chinese build in DeSmuME. Full playthroughs of every route, Android builds and physical hardware remain unverified.

## Support and credits

When [reporting a bug](https://github.com/UEOAdora/999-Nonary-Integrator/issues), include the game ID, build options, emulator version, node and steps. Please leave out ROMs, saves and extracted assets.

Built on [samsungapore/nonary-voice-patcher](https://github.com/samsungapore/nonary-voice-patcher) by Kazuhiro. See [LICENSE](LICENSE) and [NOTICE.txt](NOTICE.txt). This is an unofficial fan project. Supply your own authorized copies. Screenshots document tests only. No game ROMs, recordings, portrait packs or translation patches are distributed here.
