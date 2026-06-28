[**English**](README.md) | **简体中文**

# Ender Lilies FMOD Bank Reverse Engineering Template

这是一个面向《ENDER LILIES: Quietus of the Knights》的 FMOD bank 逆向工程模板。

项目基于游戏使用的 FMOD 中间件导出的 bank 文件进行逆向分析，并使用《ENDER LILIES》五周年音乐会音源填充了一部分音乐资源。直接编译本 FMOD 工程后，生成的 `Music-Pak-01.bank` 和 `Music-Pak-02.bank` 可以作为一个“用五周年音乐会曲目替换原 OST”的音乐替换 Mod 使用。

本项目也可以作为后续《ENDER LILIES》音乐替换 Mod 的开发模板。

其次，所有以 FMOD 作为音频中间件的游戏，如果想制作音频替换 Mod，都可以参考本项目的模板构建思路；核心是 GUID 对齐。

## Mod 内容

该 Mod 将《ENDER LILIES》五周年音乐会 25 首曲目中的 21 首收录进游戏，用来取代原有 OST 中的对应音乐，未被替换的音乐则从游戏本身解包得来。

## Mod 安装

从 Release 下载 ConcertMusicMod.zip 后，放入游戏对应目录：

```
...\Steam\steamapps\common\ENDER LILIES\EnderLilies\Content\FMOD\Desktop\
├── ConcertMusicMod\ # Mod
│   ├── install.bat
│   ├── Music-Pak-01.bank
│   ├── Music-Pak-01.bank.origin
│   ├── Music-Pak-02.bank
│   ├── Music-Pak-02.bank.origin
│   └── uninstall.bat
├── -------- Original Files Below --------
├── Ambience.bank
├── Master.bank
├── Master.strings.bank
├── Music-Pak-01.bank
├── Music-Pak-02.bank
└── SE.bank
```

然后双击 `install.bat` 可安装 Mod，双击 `uninstall.bat` 可卸载 Mod

### 音频来源

音频来源：https://tacticart.zaiko.io/e/ender-lilies

源文件格式为 `.mp4`，从中提取音频再切片后的音频格式为 `.ogg`。

### 21首音乐会音乐信息

- Start: 起始时间
- End: 结束时间
- Name: 输出文件名

| Start | End | Name |
| --- | --- | --- |
| 00:20:28.000 | 00:25:19.000 | 002_BGM_Opening_01_Main Theme |
| 00:26:09.000 | 00:30:10.000 | 026_BGM_Church_02_Awakening |
| 00:30:36.000 | 00:32:38.000 | 016_BGM_Church_Boss_01_Rosary_Intro |
| 00:32:40.000 | 00:37:17.000 | 016_BGM_Church_Boss_01_Rosary_Outro |
| 00:37:36.000 | 00:39:42.000 | 003_BGM_Church_01_Holy Land |
| 00:39:49.000 | 00:42:23.000 | 004_BGM_Village_01_Harmonious |
| 00:42:45.000 | 00:46:01.000 | 005_BGM_Forest_01_The Witch's Breath |
| 00:46:19.000 | 00:50:32.000 | 006_BGM_Cave_01_The Grudge |
| 00:50:51.000 | 00:54:50.000 | 019_BGM_Cave_Boss_01_Bible_intro_Master |
| 00:54:52.000 | 00:57:55.000 | 019_BGM_Cave_Boss_01_Bible_Outro_Master |
| 01:23:52.700 | 01:28:48.000 | 010_BGM_Fort_01_North |
| 01:29:10.000 | 01:32:35.000 | 022_BGM_Fort_Boss_01_Bloom_Intro |
| 01:32:51.000 | 01:37:30.000 | 022_BGM_Fort_Boss_01_Bloom_Outro |
| 01:38:13.200 | 01:42:51.000 | 021_BGM_Castle_Boss_01_Accolade_Intro |
| 01:42:51.500 | 01:47:19.000 | 021_BGM_Castle_Boss_01_Accolade_Outro |
| 01:47:36.000 | 01:49:40.000 | 007_BGM_Swamp_01_Compounding |
| 01:49:54.000 | 01:52:19.000 | 023_BGM_Swamp_Boss_01_Evil_intro |
| 01:52:20.000 | 01:55:30.000 | 023_BGM_Swamp_Boss_01_Evil_Outro |
| 01:56:12.000 | 02:00:38.000 | 024_BGM_LastBoss_01_Mother_Intro |
| 02:01:21.000 | 02:08:38.000 | 024_BGM_LastBoss_01_Mother_Outro |
| 02:09:08.000 | 02:12:46.000 | 001_BGM_Title_01_Lilie |

## 核心原理

自己构建的 FMOD 工程以及 Build 出来的 bank 能够在游戏中生效，关键原因是 GUID 对齐。

游戏运行时并不是只依赖资源名称查找音频对象。游戏代码、UE 资产和 FMOD 运行时之间的调用链路，通常会记录或传递 event、bus、VCA、parameter、bank 等较高层级对象的 GUID。要让自制 FMOD 工程导出的 bank 被游戏原有逻辑正确识别，需要通过一些手段把这些对象的 GUID 强制设置成与游戏原本对应对象的 GUID 一致。

游戏原本的 GUID 以及更细节的信息，需要通过 FModBankParser 解析原版 bank，再结合项目脚本进行分析和导出。

关键 GUID 对齐对象包括：

- Buses
- VCAs
- Events
- Parameters
- Banks
- Other referenced FMOD metadata

一般不需要对齐 audio file 这一级资源的 GUID。原因是游戏本体文件，包括 `.exe`、`.dll`、`.pak`、`.utoc`、`.ucas` 等，通常不会存储 FMOD 音频 asset 的 GUID。游戏侧更常见的调用链路是：UE 逻辑或资源触发某个音乐/音效事件，FMOD 再通过 event、bus、VCA、parameter、bank 等对象关系解析到实际音频数据。因此 `.pak`、`.utoc`、`.ucas` 等资源中更可能出现 events 以及 events 以上层级的 GUID，而不是底层 audio file 的 GUID。

换句话说，GUID 对齐的重点是游戏会直接引用、查找或控制的 FMOD 对象层级。底层 audio file 只要在自制 FMOD 工程内部被正确挂到对应 event，并随 bank 正确 build 出来，通常不需要与原版 audio file GUID 保持一致。

## 制作模板的技术需求

如果要从零制作类似本项目的模板，需要：

- 基础 Unreal Engine 逆向或者其余游戏引擎逆向能力
- 基础二进制逆向能力
- [UE4SS](https://github.com/UE4SS-RE/RE-UE4SS)，用于分析游戏中 FMod Event 的触发机制，以及关键的 GUID 的资源类型是什么
- [FModBankParser](https://github.com/Masusder/FModBankParser)，用于游戏自身 .bank 文件的 GUID 提取和结构分析。
- FMOD 正向开发基础

## 使用模板的技术需求

如果只是制作纯 BGM 替换 Mod，通常只需要 FMOD 中间件正向开发基础：

1. 替换 `Assets` 中的音频文件。
2. 在 FMOD Studio 中确认事件、循环、音量和 bank 分配。
3. 打开工程并按 F7 build。
4. 使用生成的 `Build/Desktop` bank 进行 Mod 打包或替换测试。

如果要替换非 BGM 文件，例如攻击音效、环境音、UI 音效等，需要额外理解 GUID 对齐流程，并具备简单 Python 基础。原因是这类资源更容易涉及 event、parameter、bank、bus、VCA 等多类 GUID 的交叉关系，需要使用 `replace_guid.py` 根据原版 master strings 和当前 build 结果批量修正 `Metadata` 中的 GUID。

## GUID 对齐工具

### 生成当前工程 master strings

`replace_guid.py` 默认只检查并读取：

- `Build/Desktop/Master.strings.bank`

如果缺少这个文件，说明 FMOD 工程还没有生成 `master.strings.bank`，需要先打开 FMOD 工程并按 F7 编译一次。

默认执行：

```bash
python replace_guid.py
```

脚本会：

1. 读取 `Build/Desktop/Master.strings.bank` 生成 `master_strings.tsv`。
2. 读取 `origin_master_strings.tsv`。
3. 按 FMOD path 匹配原版 GUID 和当前工程 GUID。
4. 批量替换 `Metadata` 目录下 XML 文件内容中的 GUID。
5. 批量重命名 `Metadata` 目录下文件名或目录名中的 GUID。

### 重新生成 origin_master_strings.tsv

如果需要从原版游戏 bank 重新生成 `origin_master_strings.tsv`，使用：

```bash
python gen_origin_master_strings.py "C:\Path\To\Original\Master.strings.bank"
```

`gen_origin_master_strings.py` 内部调用 `MasterStringsAnalyzer/analyze_master_strings.py`。这个模块是纯方法文件，只需要一个 `Master.strings.bank` 文件即可生成 TSV，也可以在其他脚本中直接调用：

```python
from pathlib import Path
from MasterStringsAnalyzer.analyze_master_strings import generate_master_strings

out_path = generate_master_strings(
    master_strings_bank=Path("Build/Desktop/Master.strings.bank"),
    out_path=Path("master_strings.tsv"),
)
```

输入：

- `master_strings_bank`: `Master.strings.bank` 文件路径。
- `out_path`: 要写出的 TSV 文件路径。

返回：

- 生成的 TSV 文件路径。

## 注意事项

- 本仓库是 Mod 开发模板，仅用于学习和研究，不包含对商业资源的再分发授权。
- 修改非 BGM 音频时，需要先进行正常的 FMod 正向开发，然后编译一次，再运行 GUID 替换脚本，然后再编译第二次。
