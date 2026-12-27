# 999 Nonary Integrator｜极限脱出 NDS 语音整合工具

[English](README.md) · [下载 ZIP](https://github.com/UEOAdora/999-Nonary-Integrator/archive/refs/heads/main.zip) · [版本校验与命令行](docs/reference.md) · [版权与免责声明](NOTICE.txt)

将玩家自备的 PC 版《极限脱出 9 小时 9 人 9 扇门》日语或英语配音加入 NDS 版，保留原有双屏演出和最终数独。还可以选装中英文流程图，回顾已走过的剧情分支。

**初次游玩建议选「仅语音」。** 流程图仍在测试，AllTest 会提前展示未玩过的分支。请先备份存档。

| 仅语音 · 新建存档 | 流程图 · 已到达三等船舱 | AllTest · 全开 |
|:---:|:---:|:---:|
| ![汉化版新建存档提示](docs/screenshots/zh/voice-only.png) | ![中文流程图的未到达节点显示问号](docs/screenshots/zh/cabin-chart.png) | ![中文全开测试流程图](docs/screenshots/zh/alltest-chart.png) |

## 怎么选模式

| 模式 | 功能 | 存档影响 |
|---|---|---|
| **仅语音**（默认） | 添加配音，保留原版开始流程。 | 不增加流程图记录。 |
| **英文测试版 / 中文测试版** | 添加配音及 63 个节点的流程图，密室之间的剧情也能回顾。 | 可选序章和已记录的节点。未到达的节点保持锁定。 |
| **AllTest 全开测试** | 先选流程图语言，再勾选 AllTest。空存档也能自由选择全部节点。 | 仅跳过到达检查，不补发道具，不自动达成结局。**仅建议开发使用，请使用独立存档。** |

配音、流程图和游戏正文的语言相互独立。例如，美版可以搭配日语配音和中文流程图，正文仍为英文。

## Windows 使用步骤

1. 安装带 pip 和 Tcl/Tk 的 **64 位 Python 3.12**。下载并完整解压 ZIP，双击 **Run.cmd**。首次运行联网安装依赖，游戏资源均在本机处理。
2. 选择未加入语音的 **美版英文原版（BSKE）** 或指定的 **日版 ACG 汉化镜像（BSKJ）**。详见[兼容范围与校验值](docs/reference.md)。
3. 选择 PC 游戏目录。程序会递归查找并校验 **ze1_data.bin**，无需改文件夹名或另选语音包。找到多个副本时请缩小目录范围。
4. 选择配音和模式。启用流程图后，默认从 NDS 读取八人立绘，仅淳平使用 PC 素材。也可选全 PC 头像或仅数字。
5. 指定一个**不存在的新文件名**，点击「开始构建」。完成后用模拟器打开生成的镜像。不同版本请使用独立存档，避免跨版本加载模拟器即时存档。

![整合工具选择日语配音和中文流程图](docs/screenshots/zh/builder.png)

## 如何打开和操作流程图

在标题画面选择「开始」或「从头开始」进入流程图。「继续游戏」仍走原有读档流程。用**方向键**移动，按 **A** 选择，再按 **A** 确认跳转。按 **B** 取消或返回。请在游戏内保存以保留新记录。

流程图只记录部分剧情标记。旧档即使显示已读或结局标记，也可能缺少可恢复的节点。跳转后道具、文件、收集进度和路线条件可能不完整，跳转后再次保存也可能覆盖原有进度。

### 普通流程图 · v0.26

| 新档仅开放序章 | 存档已到达三等船舱 | 确认后进入密室 |
|:---:|:---:|:---:|
| ![仅序章可选](docs/screenshots/zh/fresh-chart.png) | ![序章与三等船舱连续点亮](docs/screenshots/zh/cabin-confirm.png) | ![回到三等船舱](docs/screenshots/zh/cabin-game.png) |

三张图均来自日版 ACG 汉化镜像，左图为新档，中图和右图使用已到达三等船舱的存档。普通流程图按实际到达记录开放，未走过的平行分支可以保留问号。截图使用默认混合头像，八人来自 NDS，淳平来自 PC。

### AllTest 全开测试 · 仅建议开发使用

| 选择「离开」 | 再按 A 确认 | 进入逃出三等船舱后的剧情 |
|:---:|:---:|:---:|
| ![选择离开节点](docs/screenshots/zh/alltest-chart.png) | ![确认跳转](docs/screenshots/zh/alltest-confirm.png) | ![进入对应剧情](docs/screenshots/zh/alltest-exit.png) |

上图使用日版 ACG 汉化镜像和空存档，展示 AllTest 如何直接跳到未玩过的剧情。以上截图来自桌面版 melonDS DS 和 DeSmuME。全路线、各结局存档继承、安卓端及实机仍待验证。

## 反馈与致谢

[提交问题](https://github.com/UEOAdora/999-Nonary-Integrator/issues)时，请注明游戏编号、构建选项、模拟器版本、节点与复现步骤。请勿附带镜像、存档或提取出的素材。

感谢 Kazuhiro 的 [nonary-voice-patcher](https://github.com/samsungapore/nonary-voice-patcher) 提供配音整合代码和对齐数据。详见 [LICENSE](LICENSE) 和[版权与免责声明](NOTICE.txt)。本工具为非官方同人项目，玩家须自备有权使用的游戏文件。截图仅用于说明实测结果，仓库不提供游戏镜像、语音录音、头像包或汉化补丁。
