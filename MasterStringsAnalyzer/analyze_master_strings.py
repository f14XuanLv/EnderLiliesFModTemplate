import csv
from pathlib import Path

from pythonnet import load  # pip install -U pythonnet


SCRIPT_DIR = Path(__file__).resolve().parent
LIB_DIR = SCRIPT_DIR / "lib"
RUNTIME_CONFIG = LIB_DIR / "FModBankParser.runtimeconfig.json"


def load_fmod_parser():
    """Load FModBankParser.dll directly with pythonnet."""
    if not RUNTIME_CONFIG.exists():
        raise FileNotFoundError(RUNTIME_CONFIG)

    load("coreclr", runtime_config=str(RUNTIME_CONFIG.resolve()))

    import clr
    from System import Array, Byte, Type
    from System.IO import FileInfo

    for dll_name in [
        "Fmod5Sharp.dll",
        "SubstreamSharp.dll",
        "IndexRange.dll",
        "NAudio.Core.dll",
        "OggVorbisEncoder.dll",
        "FModBankParser.dll",
    ]:
        dll_path = LIB_DIR / dll_name
        if dll_path.exists():
            clr.AddReference(str(dll_path.resolve()))

    parser_type = Type.GetType("FModBankParser.FModBankParser, FModBankParser", True)
    load_sound_bank = parser_type.GetMethod("LoadSoundBank", [FileInfo, Array[Byte]])
    return FileInfo, load_sound_bank


def load_bank(load_sound_bank, file_info_type, bank_path: Path):
    return load_sound_bank.Invoke(None, [file_info_type(str(bank_path)), None])


def try_get_string_by_index(tree, index: int) -> str:
    try:
        ok, path = tree.TryGetStringByIndex(index)
        return path if ok else ""
    except TypeError:
        return ""


def export_master_strings(strings_reader, out_path: Path):
    if strings_reader.StringTable is None or strings_reader.StringTable.RadixTree is None:
        raise RuntimeError("Master.strings.bank does not contain a string table")

    tree = strings_reader.StringTable.RadixTree
    with out_path.open("w", newline="", encoding="utf-8-sig") as fp:
        writer = csv.writer(fp, delimiter="\t")
        writer.writerow(["Guid", "Path"])
        for index, guid in enumerate(tree.Guids):
            writer.writerow([str(guid), try_get_string_by_index(tree, index)])


def generate_master_strings(
    master_strings_bank: Path | str,
    out_path: Path | str = "master_strings.tsv",
) -> Path:
    """Generate a TSV from Master.strings.bank.

    Args:
        master_strings_bank: Path to Master.strings.bank.
        out_path: TSV file to write. Parent directories are created when needed.

    Returns:
        The generated TSV path.
    """
    master_strings_bank = Path(master_strings_bank)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not master_strings_bank.exists():
        raise FileNotFoundError(master_strings_bank)
    if master_strings_bank.name != "Master.strings.bank":
        raise ValueError(f"Expected Master.strings.bank, got: {master_strings_bank}")

    file_info_type, load_sound_bank = load_fmod_parser()
    strings_reader = load_bank(load_sound_bank, file_info_type, master_strings_bank)

    export_master_strings(strings_reader, out_path)
    return out_path
