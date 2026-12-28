# 999 Nonary Integrator

**[简体中文说明](README.zh-CN.md)** · [Download ZIP](https://github.com/UEOAdora/999-Nonary-Integrator/archive/refs/heads/main.zip) · [Compatibility & CLI](docs/reference.md) · [Copyright and risks](NOTICE.txt)

Add Japanese or English voice acting from your PC copy of *Nine Hours, Nine Persons, Nine Doors* to your Nintendo DS copy. Keep the DS dual-screen presentation and final puzzle, or add a bilingual flowchart for revisiting scenes.

**First playthrough? Choose Voice only.** The flowchart is experimental. AllTest is for development and exposes spoilers. Back up your saves before playing.

[v0.29 Bugfix notes](CHANGELOG.md) · Flowchart jumps now restore room exploration markers for decks A, B, C and E when the selected checkpoint has the corresponding map.

**Dialogue hard to hear?** [Adjust the volume in game](#adjust-the-volume-in-game) · Press **↓** during dialogue, then press **SELECT**.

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

## Transfer a save between the ACG base game, Voice only and Flowchart

On the ACG Chinese translation of the Japanese game, sharing a save directly can cause a black screen or skipped dialogue. Close the game and run `python save_converter.py` with Python 3 and Tk. Keep `save_pages.json` beside the script. The repository provides source code. If you already have the separately packaged `999-SaveConverter.exe`, you can use it instead.

1. Select an in-game `.sav` or `.dsv`, choose the **destination** build and click **备份并转换** (Back up and convert).
2. The tool writes a timestamped copy to `999_Save_Backups` beside the source and verifies every byte before creating the output. A failed backup stops conversion. Existing files are never overwritten.
3. Set aside the destination's existing save. Copy the output to the destination save folder under the expected name. Choose Continue and check the scene before saving. To switch back, convert the latest save again.

To return to the Japanese game with only the ACG Chinese translation applied, select **ACG 原版** (`--to original`). The converter keeps existing mixer settings. The base game has no mixer menu.

For command-line conversion, run `python save_converter.py game.sav --to chart`. The destination options are `original` (ACG base), `voice` and `chart`. Only the Japanese DS game with the ACG Chinese translation is supported. US and native 3DS saves are unsupported.

To restore, close the game and copy the backup to the source game's save folder under its original filename. The tool cannot convert emulator save states or reconstruct missing route history. If a position is unsupported, save again during regular dialogue in the source build.

## Adjust the volume in game

Both **Voice only** and **Flowchart** builds let you adjust each channel independently. **VOICE** (dialogue) ranges from **0 to 300** and defaults to **150**. **MUSIC** and **SFX** (sound effects) range from **0 to 100** and both default to **100**. Existing saves use the last levels you saved.

If VOICE stops at 150, back up your in-game save, rebuild the ROM with the current tool and load your save from the game's menu. Avoid loading emulator save states across versions.

| 1 · Open the story menu | 2 · Raise the voice level | 3 · Save your settings |
|:---:|:---:|:---:|
| ![The story menu shows SELECT AUDIO at the bottom right of the lower screen](docs/screenshots/en/audio-menu.png) | ![VOICE set to 300 on the upper screen, with MUSIC and SFX both at 100](docs/screenshots/en/audio-mixer.png) | ![The lower screen shows Finished saving](docs/screenshots/en/audio-saved.png) |

1. **Open the mixer.** During dialogue, press **↓** on the D-pad. When `SELECT AUDIO` appears at the bottom right of the lower screen, release the D-pad and press **SELECT**. The upper screen will show `999 AUDIO`.
2. **Raise the voice level.** Use **↑ / ↓** to select **VOICE** and **← / →** to adjust it in steps of 10. From the default of 150, press **→** five times to try 200. Listen to the next line before raising it further, up to 300. If the music still masks dialogue, try lowering **MUSIC** to 80.
3. **Apply and save.** Press **A** to apply or **B** to discard your changes. Voice and sound effects change on the next clip. To keep the settings after reloading, press **START** back in the story menu, confirm the overwrite and wait for “Finished saving.”

**SELECT does nothing?** Return to a dialogue scene and open the story menu first. On an emulator, check which controls are mapped to the DS **SELECT** (mixer) and **START** (save) buttons.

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
