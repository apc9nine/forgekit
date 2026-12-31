# TidyFold

**Organize, bulk-rename, deduplicate, and clean folders — with zero dependencies.**

Point it at a messy Downloads folder and get it sorted in one command. Nothing
leaves your disk.

```bash
pip install forgekit-tidyfold
```

Then the command is `tidyfold`:

```bash
# Sort every file into Images / Documents / Audio / Video / ... folders
tidyfold organize ~/Downloads

# Or sort by extension, or by last-modified month
tidyfold organize ~/Downloads --mode extension
tidyfold organize ~/Downloads --mode date

# Bulk rename: add a prefix and zero-padded sequence numbers
tidyfold rename ./photos --prefix vacation_ --seq 1

# Find & replace in filenames, change case
tidyfold rename ./docs --find "draft" --replace "final" --case lower

# Find duplicate files by content (SHA-256), and move them to one folder
tidyfold dedupe ./backup --action move

# Remove every empty folder in a tree
tidyfold clean ./projects
```

Add `--dry-run` to any command to see exactly what *would* change without
touching anything.

## Features

- **organize** — category / extension / date sorting
- **rename** — prefix, suffix, find-replace, lower/upper/title case, sequence numbers
- **dedupe** — content-hash duplicates (exact size pre-filter for speed), report / move / delete
- **clean** — remove empty directories
- **dry-run everywhere** — preview before you change anything

## Why TidyFold

- **No dependencies** — pure Python standard library, tiny and fast.
- **Safe** — dry-run mode, never overwrites (auto-renames on collision).
- **Private** — 100% local, no accounts, no telemetry.

## Links

- Source: https://github.com/apc9nine/forgekit
- Issues: https://github.com/apc9nine/forgekit/issues
