# Building Windows .exe releases with PyInstaller

Build on **Windows** so the binary is native. One command per tool.

## 0. One-time setup

```powershell
# from the repo root
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip pyinstaller
pip install -r tools\pdfforge\requirements.txt
pip install -r tools\pixsqueeze\requirements.txt   # tidyfold has no deps
```

## 1. PDFForge (bundles pypdf + Pillow + PyMuPDF)

```powershell
pyinstaller --onefile --name pdfforge --console `
  --collect-all pypdf --collect-all PIL --collect-all fitz `
  tools\pdfforge\pdfforge.py
# binary: dist\pdfforge.exe
```

PyMuPDF (`fitz`) ships native DLLs — `--collect-all fitz` pulls them in so the
exe is self-contained.

## 2. TidyFold (no dependencies — tiny, fast exe)

```powershell
pyinstaller --onefile --name tidyfold --console tools\tidyfold\tidyfold.py
# binary: dist\tidyfold.exe
```

## 3. PixSqueeze (bundles Pillow)

```powershell
pyinstaller --onefile --name pixsqueeze --console `
  --collect-all PIL tools\pixsqueeze\pixsqueeze.py
# binary: dist\pixsqueeze.exe
```

## 4. Icon

Generate `branding\*.png` from the SVGs first (see BRAND.md), then add an icon:

```powershell
pyinstaller --onefile --name pdfforge --console --icon branding\pdfforge-logo.ico `
  --collect-all pypdf --collect-all PIL --collect-all fitz tools\pdfforge\pdfforge.py
```

Convert PNG → ICO (256,128,64,48,32,16) with ImageMagick or an online converter.

## 5. Notes

- `--onefile` = a single exe (easy to distribute, slower first launch).
- `--onedir` = a folder (faster launch, better for AV false-positive reduction).
- Windows SmartScreen may warn on unsigned exes — sign with a code-signing
  cert when you want a clean install experience.
- Add `--noconsole` only if you build a GUI version; the interactive menu needs
  the console window.

## 6. GitHub Release checklist

1. Build all three exes.
2. Create tag: `git tag v1.0.0 && git push --tags`.
3. New release → attach `pdfforge.exe`, `tidyfold.exe`, `pixsqueeze.exe`.
4. Put the query phrase in the release title: "PDFForge v1.0.0 — merge, split,
   and compress PDFs locally (free)".
