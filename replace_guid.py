from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

from MasterStringsAnalyzer.analyze_master_strings import generate_master_strings


GUID_RE = re.compile(r"\{?[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}?")
DEFAULT_BUILD_MASTER_STRINGS_BANK = Path("Build/Desktop/Master.strings.bank")
DEFAULT_MASTER_STRINGS = Path("master_strings.tsv")
DEFAULT_ORIGIN_MASTER_STRINGS = Path("origin_master_strings.tsv")
DEFAULT_TARGET = Path("Metadata")


def normalize_guid(value: str) -> str:
    value = value.strip().lower()
    if value.startswith("{") and value.endswith("}"):
        return value[1:-1]
    return value


def read_master_strings(master_file: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    lines = master_file.read_text(encoding="utf-8", errors="ignore").splitlines()
    for raw_line in lines[1:]:
        if not raw_line.strip():
            continue
        parts = raw_line.split("\t", 1)
        if len(parts) != 2:
            continue
        guid = normalize_guid(parts[0])
        path = parts[1].strip()
        mapping[path] = guid
    return mapping


def resolve_master_strings_bank(path: Path) -> Path:
    if path.is_file() and path.name == "Master.strings.bank":
        return path
    raise FileNotFoundError(f"Master.strings.bank not found: {path}")


def build_replacement_pairs(origin_paths: dict[str, str], master_paths: dict[str, str]) -> dict[str, str]:
    replacements: dict[str, str] = {}
    for path, old_guid in origin_paths.items():
        new_guid = master_paths.get(path)
        if new_guid and new_guid != old_guid:
            replacements[old_guid] = new_guid
    return replacements


def build_missing_paths(origin_paths: dict[str, str], master_paths: dict[str, str]) -> list[str]:
    return [path for path in origin_paths if path not in master_paths]


def replace_in_text(text: bytes, replacements: dict[str, str]) -> bytes:
    updated = text
    for old_guid, new_guid in replacements.items():
        updated = updated.replace(old_guid.encode("ascii"), new_guid.encode("ascii"))
        updated = updated.replace(f"{{{old_guid}}}".encode("ascii"), f"{{{new_guid}}}".encode("ascii"))
    return updated


def rename_path(path: Path, replacements: dict[str, str]) -> Path:
    new_name = path.name
    for old_guid, new_guid in replacements.items():
        new_name = new_name.replace(old_guid, new_guid)
        new_name = new_name.replace(f"{{{old_guid}}}", f"{{{new_guid}}}")
    if new_name == path.name:
        return path
    return path.with_name(new_name)


def process_target(target_root: Path, replacements: dict[str, str]) -> tuple[int, int, int, list[str], list[str]]:
    content_updates = 0
    renamed_files = 0
    renamed_dirs = 0
    content_hits: list[str] = []
    renamed_file_hits: list[str] = []

    for dirpath, dirnames, filenames in os.walk(target_root, topdown=False):
        current_dir = Path(dirpath)

        for filename in filenames:
            source = current_dir / filename
            data = source.read_bytes()
            updated = replace_in_text(data, replacements)
            dest = rename_path(source, replacements)
            if dest != source:
                if dest.exists():
                    dest.unlink()
                renamed_file_hits.append(f"{source} -> {dest}")
                source.rename(dest)
                source = dest
                renamed_files += 1
            if updated != data:
                source.write_bytes(updated)
                content_updates += 1
                content_hits.append(str(source))

        for dirname in dirnames:
            source_dir = current_dir / dirname
            dest_dir = rename_path(source_dir, replacements)
            if dest_dir != source_dir:
                if dest_dir.exists():
                    continue
                source_dir.rename(dest_dir)
                renamed_dirs += 1

    return content_updates, renamed_files, renamed_dirs, content_hits, renamed_file_hits


def main() -> int:
    parser = argparse.ArgumentParser(description="Replace Metadata GUIDs with GUIDs from generated bank strings.")
    parser.add_argument("--build-master-strings-bank", default=DEFAULT_BUILD_MASTER_STRINGS_BANK, type=Path)
    parser.add_argument("--master", default=DEFAULT_MASTER_STRINGS, type=Path)
    parser.add_argument("--origin-master", default=DEFAULT_ORIGIN_MASTER_STRINGS, type=Path)
    parser.add_argument("--target", default=DEFAULT_TARGET, type=Path, help="Target Metadata directory to scan.")
    args = parser.parse_args()

    generated_master = generate_master_strings(resolve_master_strings_bank(args.build_master_strings_bank), args.master)
    print(f"Wrote {generated_master}")

    origin_paths = read_master_strings(args.origin_master)
    master_paths = read_master_strings(args.master)
    replacements = build_replacement_pairs(origin_paths, master_paths)
    missing_paths = build_missing_paths(origin_paths, master_paths)

    if not replacements:
        print("No GUID replacements found.")
        return 0

    print(f"Loaded {len(replacements)} GUID replacement pairs.")
    if missing_paths:
        print(f"Skipped {len(missing_paths)} origin paths missing from {args.master}.")
        for path in missing_paths:
            print(f"  missing: {path}")

    if not args.target.exists():
        print(f"Target not found, skipped: {args.target}")
        return 0

    content_updates, renamed_files, renamed_dirs, content_hits, renamed_file_hits = process_target(args.target, replacements)

    print(f"Content updated: {content_updates} files.")
    print(f"Files renamed: {renamed_files}.")
    print(f"Directories renamed: {renamed_dirs}.")
    if content_hits:
        print("Content hits:")
        for path in content_hits:
            print(f"  {path}")
    if renamed_file_hits:
        print("Rename hits:")
        for path in renamed_file_hits:
            print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
