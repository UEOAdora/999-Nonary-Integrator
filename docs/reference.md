# Technical reference / 技术说明

[English](../README.md) · [简体中文](../README.zh-CN.md)

## Inputs / 输入范围

- **BSKE** — US English retail tested. Translations based on this release must preserve compatible script structure, loader and memory layout. The flowchart additionally checks ARM9 and global data. A text substitution was tested, no full US fan translation was available. No separate European ID has been verified. 美版英文原版已抽测。美版汉化需通过脚本和程序检查，测试过模拟文本替换，尚未拿到完整海外汉化版。未验证其他欧洲编号。
- **BSKJ** — ACG Chinese translation only. 仅支持指定的日版 ACG 汉化底本。SHA-256 `d23f172225418428be1addd01a27fda7ff27c8a0678fc8c9fb36d851e881a1cb`
- **PC ze1_data.bin** — 2,659,212,416 bytes. SHA-256 `3e9685e65956d4fa3e6f1832a3ca4e25df84d1e4ee16441df7eebb6b57e73691`
- **Optional audio input** — A compatible .nvpack v1/v2 or directory of 6,475 numbered .se files replaces PC audio. Only available via --voice on the command line. Match the language manually for raw banks. PC data is still needed for portraits. 仅命令行 --voice 可自备匹配语言的语音包或完整 .se 目录，使用头像时仍需 PC 文件。
- **Testing** — Selected scenes tested with desktop emulators. Full route, physical hardware and Android compatibility are unverified. 仅抽测桌面模拟器，未验证全路线、实机或安卓端。

## Command line / 命令行

From an environment with the requirements installed, or replace `python patcher.py` with `Run.cmd` on Windows. 在已安装依赖的环境中执行，Windows 也可将命令开头替换为 Run.cmd。

```text
python patcher.py --rom game.nds --pc "D:\Games" --lang jp --out voice.nds
python patcher.py --rom game.nds --pc "D:\Games" --lang en --chart en --mixed --out english.nds
python patcher.py --rom game.nds --voice my.nvpack --lang jp --chart zh --out chinese.nds
```

CLI portraits / 命令行头像选项 • --mixed (NDS + PC Junpei / 仅淳平用 PC), --faces (all PC / 全 PC), neither (numbers / 默认数字)。Use --chart off, en or zh. If needed use --font with a compatible local font file. Defaults are Consolas and SimSun on Windows. Windows 默认使用 Consolas 和宋体，缺少字体时可用 --font 指定合适字体。

| Initial level / 初始音量 | Range / 范围 | Default / 默认 |
|---|---:|---:|
| `--voice-level` | 0–100 | 38 |
| `--music-level` | 0–100 | 100 |
| `--sfx-level` | 0–100 | 100 |

Voice moves in steps of 1, music and effects in steps of 10. Hold left or right to repeat. 人声每格 1，配乐和音效每格 10，长按左右键可连续调整。 Saved levels override build defaults. Dialogue uses two playback channels sharing one mono sample. The numbers are mixer settings, not a measure of perceived loudness.

每次调整 10，读档时优先使用已保存的音量。人声由左右两个播放通道共用一份单声道采样。面板数字表示调音档位，不能直接换算成听感倍数。

The five .arm files contain compiled flowchart and mixer code and layout data. To rebuild them, put Zig 0.13.0 on PATH and run native/rebuild.ps1. The JSON files hold mapping data, IDs, hashes and menu text. Portrait keys identify textures in your own archive. No portrait pixels are included. See [NOTICE.txt](../NOTICE.txt) and [LICENSE](../LICENSE) for credits.

五个 .arm 文件为流程图、调音菜单程序及布局，可用 Zig 0.13.0 和 native/rebuild.ps1 重建。JSON 只保存映射、标识、校验值和界面文字。头像索引用于在玩家的 PC 资源中定位图片，不含头像图像。

For development only, add `--alltest` with `--chart en` or `--chart zh`. Use a fresh save. 全开测试请使用独立存档。
