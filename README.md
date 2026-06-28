**English** | [**简体中文**](README.zh-CN.md)

# Ender Lilies FMOD Bank Reverse Engineering Template

This is an FMOD bank reverse engineering template for *ENDER LILIES: Quietus of the Knights*.

The project is based on reverse analysis of the FMOD bank files exported from the game middleware. Some music assets have been filled with audio from the *ENDER LILIES* 5th Anniversary Concert. After building this FMOD project directly, the generated `Music-Pak-01.bank` and `Music-Pak-02.bank` can be used as a music replacement mod that replaces parts of the original OST with the 5th Anniversary Concert performances.

This project can also be used as a development template for future *ENDER LILIES* music replacement mods.

More generally, for any game that uses FMOD as its audio middleware, this project can be used as a reference for building audio replacement mods. The core idea is GUID alignment.

## Mod Content

This mod includes 21 of the 25 tracks from the *ENDER LILIES* 5th Anniversary Concert and uses them to replace the corresponding music in the original OST. Music that is not replaced is extracted from the game itself.

## Mod Installation

Download `ConcertMusicMod.zip` from Releases, then place it in the game's FMOD Desktop directory:

```text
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

Then double-click `install.bat` to install the mod, or double-click `uninstall.bat` to uninstall it.

### Audio Source

Audio source: https://tacticart.zaiko.io/e/ender-lilies

The source files are `.mp4`. Audio is extracted from them, then sliced into `.ogg` files.

### 21 Concert Track Segments

- Start: segment start time
- End: segment end time
- Name: output file name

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

## Core Principle

The reason a custom FMOD project and the banks built from it can work in the game is GUID alignment.

At runtime, the game does not look up audio objects only by resource name. The call chain between the game code, Unreal Engine assets, and the FMOD runtime usually records or passes GUIDs for higher-level FMOD objects such as events, buses, VCAs, parameters, and banks. To make the banks exported from a custom FMOD project correctly recognized by the game's existing logic, these object GUIDs must be forced to match the corresponding GUIDs from the original game project.

The original game GUIDs and more detailed information need to be extracted by parsing the original banks with FModBankParser, then analyzed and exported with the scripts in this project.

Important GUID alignment targets include:

- Buses
- VCAs
- Events
- Parameters
- Banks
- Other referenced FMOD metadata

In general, audio-file-level GUIDs do not need to be aligned. This is because the game files themselves, including `.exe`, `.dll`, `.pak`, `.utoc`, `.ucas`, and similar files, usually do not store FMOD audio asset GUIDs. A more common call chain is: Unreal Engine logic or assets trigger a music or sound event, and FMOD then resolves that event through relationships between events, buses, VCAs, parameters, banks, and other objects to reach the actual audio data. Therefore, `.pak`, `.utoc`, `.ucas`, and similar assets are more likely to contain event GUIDs and GUIDs above the event level, rather than low-level audio file GUIDs.

In other words, GUID alignment should focus on the FMOD object layers that the game directly references, searches for, or controls. As long as the low-level audio files are correctly assigned to the corresponding events inside the custom FMOD project and the banks are built correctly, they usually do not need to keep the same GUIDs as the original audio files.

## Technical Requirements for Creating a Template

If you want to create a similar template from scratch, you need:

- Basic Unreal Engine reverse engineering ability, or equivalent reverse engineering ability for the target game engine
- Basic binary reverse engineering ability
- [UE4SS](https://github.com/UE4SS-RE/RE-UE4SS), used to analyze how FMOD events are triggered in the game and what resource types key GUIDs belong to
- [FModBankParser](https://github.com/Masusder/FModBankParser), used to extract GUIDs and analyze structure from the game's original `.bank` files
- Basic FMOD forward development knowledge

## Technical Requirements for Using This Template

If you only want to create a pure BGM replacement mod, you usually only need basic FMOD forward development knowledge:

1. Replace the audio files in `Assets`.
2. Confirm events, loops, volume, and bank assignments in FMOD Studio.
3. Open the project and press F7 to build.
4. Use the generated banks under `Build/Desktop` for mod packaging or replacement testing.

If you want to replace non-BGM files, such as attack sound effects, ambient sound, or UI sounds, you need to understand the GUID alignment process and have basic Python knowledge. These assets are more likely to involve cross-references between multiple GUID types, such as events, parameters, banks, buses, and VCAs. In that case, use `replace_guid.py` to batch-correct GUIDs in `Metadata` based on the original master strings and the current build output.

## GUID Alignment Tools

### Generate Master Strings for the Current Project

By default, `replace_guid.py` checks and reads:

- `Build/Desktop/Master.strings.bank`

If this file is missing, the FMOD project has not generated `Master.strings.bank` yet. Open the FMOD project and press F7 to build it once first.

Default command:

```bash
python replace_guid.py
```

The script will:

1. Read `Build/Desktop/Master.strings.bank` and generate `master_strings.tsv`.
2. Read `origin_master_strings.tsv`.
3. Match the original GUIDs and current project GUIDs by FMOD path.
4. Batch-replace GUIDs inside XML file contents under `Metadata`.
5. Batch-rename files or directories under `Metadata` whose names contain GUIDs.

### Regenerate origin_master_strings.tsv

If you need to regenerate `origin_master_strings.tsv` from the original game bank, use:

```bash
python gen_origin_master_strings.py "C:\Path\To\Original\Master.strings.bank"
```

Internally, `gen_origin_master_strings.py` calls `MasterStringsAnalyzer/analyze_master_strings.py`. This module is pure method code. It only needs a `Master.strings.bank` file to generate a TSV file, and it can also be called directly from other scripts:

```python
from pathlib import Path
from MasterStringsAnalyzer.analyze_master_strings import generate_master_strings

out_path = generate_master_strings(
    master_strings_bank=Path("Build/Desktop/Master.strings.bank"),
    out_path=Path("master_strings.tsv"),
)
```

Input:

- `master_strings_bank`: path to the `Master.strings.bank` file.
- `out_path`: path of the TSV file to write.

Return value:

- Path to the generated TSV file.

## Notes

- This repository is a mod development template for learning and research only. It does not grant permission to redistribute commercial assets.
- When modifying non-BGM audio, first perform normal FMOD forward development, build once, run the GUID replacement script, and then build a second time.
