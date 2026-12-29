# 未发布 · Unreleased

## 中文

- 新增日版 ACG 汉化存档转换器，可在原版、仅语音版与流程图版之间转换游戏内 `.sav` 或 `.dsv`。工具先备份并校验原档，再写入新文件，保留已保存的音量设置。
- 人声改用 **0–100**，默认 **38**。旧存档自动换算，原来的 150 约为 38，300 对应 75，100 的目标增益相当于原刻度 400。转码时按每句对白补偿增益并限制响峰。请备份存档，重新构建镜像后从游戏内读档。
- 剧情菜单按 **SELECT** 打开调音面板。点按左右键调整一格，长按连续调整，松开即停。人声每格 1，配乐和音效每格 10。
- 10 项自动测试通过，覆盖 ARM 调音器、存档和音频增益。抽测日英对白各 25 句，NDS 编解码后最大档相对旧最大档的均方根振幅提升中位数分别为 32.9% 和 33.3%。ACG 日语流程图版 6,475 条语音构建通过，回读核对调音器、按键入口、初始值和首中末三条采样。未进行实机试听。

## English

- Added a converter for in-game `.sav` and `.dsv` files from the ACG Chinese DS translation. Switch between the base, voice-only and flowchart builds with a verified backup and a new output file. Saved mixer settings are preserved.
- Voice now uses **0–100** with a default of **38**. Saved levels convert automatically. The old 150 maps to 38 and 300 to 75. The new maximum targets 400 on the old scale. Encoding adjusts gain per line and soft-limits peaks. Back up your save, rebuild the ROM and load your in-game save.
- Press **SELECT** in the story menu. Tap left or right for one step or hold to repeat. Voice moves by 1, music and effects by 10.
- All 10 automated tests passed, covering the ARM mixer, saves and audio gain. Across 25 lines per language, median RMS amplitude at maximum increased by 32.9% for Japanese and 33.3% for English after DS encoding and decoding. Built the ACG Japanese voice flowchart ROM with 6,475 lines and verified the mixer, key hook, defaults and three sample payloads from the ROM. Listening on hardware remains untested.

# v0.29 · Bugfix

## 中文

- 修复流程图回跳后已取得的地图仍在、房间探索标记却消失的问题。旧版回跳后再次保存，缺失的标记也会写入存档。
- 现在按目标节点记录的地图恢复 A、B、C、E 层共 15 项房间标记。回到取得地图之前的节点时，不会提前点亮后续区域。
- 存档格式不变。请先备份游戏存档，用 v0.29 重新构建流程图版镜像。已有存档可从流程图重新进入记录了对应地图的节点，再正常保存。直接选择「继续」不会补写标记。
- 在 DeSmuME 上用日版 ACG 汉化版测试，6 组地图场景各回跳 3 次均通过，6 次另存后重启读档均一致。另用已有测试档验证了 4 组结局顺序，包括重复达成结局和跨分支回跳。

## English

- Fixed missing room exploration markers after flowchart jumps. A deck map could remain available while its room markers disappeared. Saving after the jump preserved the missing markers.
- Jumps now restore up to 15 room markers across decks A, B, C and E from the maps recorded at the selected checkpoint. Earlier checkpoints keep later areas hidden.
- The save format is unchanged. Back up the in-game save and rebuild with the v0.29 flowchart option. To recover markers in an existing save, jump to a checkpoint that recorded the map and save again. Continue alone leaves the save unchanged.
- Tested the ACG Chinese translation of the Japanese game in DeSmuME. All 18 jumps across six map scenarios passed, as did six save and restart checks. Four ending sequences using existing test saves covered repeated endings and jumps across branches.

# v0.28 · Bugfix

## 中文

- 修复角色对白相对配乐偏轻、无法单独调节的问题。人声上限从 100 提至 150。编码前提高对白增益，并对响亮片段进行柔和限幅。
- 新存档默认人声 **150**、配乐 **100**、音效 **100**。配乐和音效保持游戏原有音量比例。已有存档中的音量设置优先。
- 仅语音和流程图模式都支持游戏内调音。剧情中按方向键打开菜单，再按 SELECT。上下选项目，左右调整，A 应用，B 取消。应用后正常存档才能保留设置。人声和音效从下一次播放开始生效。
- 升级前请备份存档，重新构建镜像。避免跨版本加载模拟器即时存档。
- 已在桌面版 melonDS 检查 ACG 汉化版日配的两种模式。NDS 实机与 R4 扬声器效果仍待确认。

## English

- Fixed quiet dialogue relative to the soundtrack and added independent volume controls. Voice now goes up to 150 instead of 100. Gain is applied before encoding with soft limiting on louder passages.
- Fresh saves default to **150 voice, 100 music, 100 SFX**. Music and effects retain their original levels. Previously saved mixer settings take precedence.
- In Voice only and Flowchart modes, open the story menu with the D-pad and press SELECT. Choose a channel with up/down, adjust with left/right, then press A to apply or B to cancel. Save in-game to retain changes. Voice and SFX changes apply to the next clip.
- Back up your save and rebuild the ROM. Avoid loading emulator save states from other builds.
- Checked both modes on desktop melonDS with the ACG Chinese translation and Japanese voices. Speaker output on DS hardware with an R4 remains unverified.
