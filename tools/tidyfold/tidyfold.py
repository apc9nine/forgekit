#!/usr/bin/env python3
"""
TidyFold — organize, rename, dedupe, and clean your folders.

Subcommands:
    organize   Sort files into category folders (images/docs/audio/...)
               or by extension or by last-modified date
    rename     Bulk rename with patterns: prefix, suffix, sequence,
               find-replace, lower/upper/title case
    dedupe     Find duplicate files by content hash (SHA-256), with
               optional move-to-folder or delete
    clean      Remove empty folders

Everything is pure Python standard library — no dependencies, which makes
it a tiny, fast .exe.

Copyright (c) 2026 ForgeKit. MIT License.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sys
from collections import defaultdict
from datetime import datetime

APP_NAME = "TidyFold"
VERSION = "1.0.0"

# Extension -> category. Extensions are lowercased, without the dot.
CATEGORIES: dict[str, set[str]] = {
    "images": {"jpg", "jpeg", "png", "gif", "webp", "bmp", "svg", "tiff", "tif",
               "heic", "ico", "raw", "cr2", "nef"},
    "documents": {"pdf", "doc", "docx", "txt", "md", "rtf", "odt", "xls", "xlsx",
                  "csv", "ppt", "pptx", "odp", "pages", "key", "numbers", "epub"},
    "audio": {"mp3", "wav", "flac", "aac", "ogg", "m4a", "wma", "aiff", "opus"},
    "video": {"mp4", "mkv", "avi", "mov", "wmv", "flv", "webm", "m4v", "mpg",
              "mpeg", "3gp"},
    "archives": {"zip", "rar", "7z", "tar", "gz", "bz2", "xz", "iso", "dmg"},
    "code": {"py", "js", "ts", "tsx", "jsx", "html", "css", "scss", "json",
             "xml", "yaml", "yml", "sh", "bat", "ps1", "c", "cpp", "h", "hpp",
             "cs", "java", "go", "rs", "rb", "php", "sql", "toml", "ini", "lock"},
    "installers": {"exe", "msi", "apk", "deb", "rpm", "pkg", "appimage"},
    "fonts": {"ttf", "otf", "woff", "woff2", "eot"},
}


def category_for(name: str) -> str:
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    for cat, exts in CATEGORIES.items():
        if ext in exts:
            return cat
    return "other"


def unique_dest(dest: str) -> str:
    """If dest exists, append (1), (2), ... before the extension."""
    if not os.path.exists(dest):
        return dest
    root, ext = os.path.splitext(dest)
    i = 1
    while os.path.exists(f"{root} ({i}){ext}"):
        i += 1
    return f"{root} ({i}){ext}"


def file_mtime_date(path: str) -> str:
    return datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m")


# --------------------------------------------------------------------------- #
# organize
# --------------------------------------------------------------------------- #
def cmd_organize(folder: str, mode: str, dry_run: bool) -> None:
    folder = os.path.abspath(folder)
    if not os.path.isdir(folder):
        sys.exit(f"Not a folder: {folder}")

    moved = 0
    for entry in sorted(os.listdir(folder)):
        full = os.path.join(folder, entry)
        if not os.path.isfile(full):
            continue

        if mode == "category":
            target = category_for(entry)
        elif mode == "extension":
            target = entry.rsplit(".", 1)[-1].lower() if "." in entry else "noext"
        elif mode == "date":
            target = file_mtime_date(full)
        else:
            sys.exit(f"Unknown mode: {mode}")

        dest_dir = os.path.join(folder, target)
        dest = unique_dest(os.path.join(dest_dir, entry))

        print(f"  {entry}  ->  {os.path.join(target, os.path.basename(dest))}")
        if not dry_run:
            os.makedirs(dest_dir, exist_ok=True)
            shutil.move(full, dest)
        moved += 1

    verb = "Would move" if dry_run else "Moved"
    print(f"\n{verb} {moved} file(s).")


# --------------------------------------------------------------------------- #
# rename
# --------------------------------------------------------------------------- #
def _apply_case(name: str, case: str) -> str:
    if case == "lower":
        return name.lower()
    if case == "upper":
        return name.upper()
    if case == "title":
        return name.title()
    return name


def cmd_rename(folder: str, prefix: str, suffix: str, find: str, replace: str,
               case: str, seq: int, dry_run: bool) -> None:
    folder = os.path.abspath(folder)
    files = sorted(
        f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))
    )
    n = seq
    renamed = 0

    for entry in files:
        root, ext = os.path.splitext(entry)
        new_root = root
        if find:
            new_root = new_root.replace(find, replace)
        if case:
            new_root = _apply_case(new_root, case)
        if prefix:
            new_root = prefix + new_root
        if suffix:
            new_root = new_root + suffix
        if seq > 0:
            new_root = f"{new_root}_{n:04d}"
            n += 1

        new_name = new_root + ext
        if new_name == entry:
            continue

        dest = unique_dest(os.path.join(folder, new_name))
        print(f"  {entry}  ->  {os.path.basename(dest)}")
        if not dry_run:
            os.rename(os.path.join(folder, entry), dest)
        renamed += 1

    verb = "Would rename" if dry_run else "Renamed"
    print(f"\n{verb} {renamed} file(s).")


# --------------------------------------------------------------------------- #
# dedupe
# --------------------------------------------------------------------------- #
def sha256(path: str, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def cmd_dedupe(folder: str, action: str, dry_run: bool) -> None:
    folder = os.path.abspath(folder)

    # Pass 1: group by exact size (fast reject).
    by_size: dict[int, list[str]] = defaultdict(list)
    for root, _dirs, files in os.walk(folder):
        for f in files:
            p = os.path.join(root, f)
            try:
                by_size[os.path.getsize(p)].append(p)
            except OSError:
                continue

    # Pass 2: hash only groups with >1 file of the same size.
    seen: dict[str, str] = {}
    dups: list[str] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        for p in paths:
            try:
                digest = sha256(p)
            except OSError:
                continue
            if digest in seen:
                dups.append(p)
            else:
                seen[digest] = p

    if not dups:
        print("No duplicates found.")
        return

    dup_dir = os.path.join(folder, "_duplicates")
    for p in dups:
        rel = os.path.relpath(p, folder)
        print(f"  dup: {rel}")
        if dry_run:
            continue
        if action == "delete":
            os.remove(p)
        elif action == "move":
            os.makedirs(dup_dir, exist_ok=True)
            dest = unique_dest(os.path.join(dup_dir, os.path.basename(p)))
            shutil.move(p, dest)

    verb = "Would remove" if dry_run else ("Deleted" if action == "delete" else "Moved")
    print(f"\n{verb} {len(dups)} duplicate(s).")


# --------------------------------------------------------------------------- #
# clean
# --------------------------------------------------------------------------- #
def cmd_clean(folder: str, dry_run: bool) -> None:
    folder = os.path.abspath(folder)
    removed = 0
    for root, dirs, _files in os.walk(folder, topdown=False):
        for d in dirs:
            p = os.path.join(root, d)
            try:
                if not os.listdir(p):
                    print(f"  empty: {os.path.relpath(p, folder)}")
                    if not dry_run:
                        os.rmdir(p)
                    removed += 1
            except OSError:
                continue
    verb = "Would remove" if dry_run else "Removed"
    print(f"\n{verb} {removed} empty folder(s).")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tidyfold",
        description=f"{APP_NAME} {VERSION} — organize, rename, dedupe, clean.",
    )
    p.add_argument("--dry-run", action="store_true", help="show what would change")
    sub = p.add_subparsers(dest="cmd", required=False)

    o = sub.add_parser("organize", help="sort files into folders")
    o.add_argument("folder")
    o.add_argument("-m", "--mode", default="category",
                   choices=["category", "extension", "date"])

    r = sub.add_parser("rename", help="bulk rename")
    r.add_argument("folder")
    r.add_argument("--prefix", default="")
    r.add_argument("--suffix", default="")
    r.add_argument("--find", default="")
    r.add_argument("--replace", default="")
    r.add_argument("--case", choices=["lower", "upper", "title"], default="")
    r.add_argument("--seq", type=int, default=0,
                   help="append zero-padded sequence number (e.g. 1)")

    d = sub.add_parser("dedupe", help="find/remove duplicate files")
    d.add_argument("folder")
    d.add_argument("-a", "--action", choices=["report", "move", "delete"],
                   default="report")

    c = sub.add_parser("clean", help="remove empty folders")
    c.add_argument("folder")

    return p


def interactive() -> None:
    print(f"\n=== {APP_NAME} {VERSION} ===\n")
    print("  1. Organize a folder")
    print("  2. Bulk rename files")
    print("  3. Find & remove duplicates")
    print("  4. Clean empty folders")
    print("  0. Quit")
    try:
        choice = int(input("\nPick a number: "))
    except (EOFError, ValueError):
        return

    folder = input("Folder path: ").strip() if choice in (1, 2, 3, 4) else ""
    dry = input("Dry-run first? [y/N]: ").strip().lower() == "y"

    if choice == 1 and folder:
        mode = input("Mode [category/extension/date]: ").strip() or "category"
        cmd_organize(folder, mode, dry)
    elif choice == 2 and folder:
        prefix = input("Prefix (optional): ").strip()
        suffix = input("Suffix (optional): ").strip()
        find = input("Find text (optional): ").strip()
        replace = input("Replace with (optional): ").strip()
        case = input("Case [lower/upper/title, blank=none]: ").strip()
        seq = input("Sequence number width [0=none]: ").strip() or "0"
        cmd_rename(folder, prefix, suffix, find, replace, case, int(seq), dry)
    elif choice == 3 and folder:
        action = input("Action [report/move/delete]: ").strip() or "report"
        cmd_dedupe(folder, action, dry)
    elif choice == 4 and folder:
        cmd_clean(folder, dry)

    input("\nPress Enter to exit...")


def main() -> None:
    if len(sys.argv) == 1:
        interactive()
        return
    args = build_parser().parse_args()
    dry = args.dry_run

    if args.cmd == "organize":
        cmd_organize(args.folder, args.mode, dry)
    elif args.cmd == "rename":
        cmd_rename(args.folder, args.prefix, args.suffix, args.find, args.replace,
                   args.case, args.seq, dry)
    elif args.cmd == "dedupe":
        cmd_dedupe(args.folder, args.action, dry)
    elif args.cmd == "clean":
        cmd_clean(args.folder, dry)
    else:
        build_parser().print_help()


if __name__ == "__main__":
    main()
