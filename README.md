# ForgeKit 🛠️

**Tools that just work.** Three free, local, open-source desktop utilities that solve the searches people actually type into Google every day.

| Tool | What it does | What people search for |
|------|--------------|------------------------|
| [PDFForge](tools/pdfforge) | Merge, split, compress, convert, encrypt PDFs | "merge pdf", "compress pdf", "convert image to pdf", "pdf to jpg" |
| [TidyFold](tools/tidyfold) | Auto-organize, bulk-rename, dedupe, clean folders | "organize my downloads folder", "bulk rename files", "find duplicate files" |
| [PixSqueeze](tools/pixsqueeze) | Batch resize, compress, convert, watermark images | "compress images", "webp to png", "resize image batch", "remove exif" |

Every tool runs 100% **on your machine** — no uploads, no accounts, no tracking. Files never leave your disk.

---

## Quick start

```bash
# PDFForge — merge two PDFs
python tools/pdfforge/pdfforge.py merge a.pdf b.pdf -o combined.pdf

# TidyFold — sort a messy Downloads folder (dry-run first)
python tools/tidyfold/tidyfold.py organize ~/Downloads --dry-run

# PixSqueeze — shrink every photo in a folder to 1080px wide
python tools/pixsqueeze/pixsqueeze.py resize ./photos --width 1080
```

Each tool also has an interactive menu — just double-click the compiled `.exe`, or run it with no arguments.

---

## Install via pip

```bash
pip install forgekit-pdfforge forgekit-tidyfold forgekit-pixsqueeze
pdfforge merge a.pdf b.pdf -o combined.pdf
tidyfold organize ~/Downloads --dry-run
pixsqueeze resize ./photos --width 1080
```

See [docs/PUBLISH_PYPI.md](docs/PUBLISH_PYPI.md) to publish the packages
yourself. Landing page: `site/index.html` (single self-contained file — drop it
on GitHub Pages, Netlify, Vercel, or any static host).

## Windows .exe builds

Pre-built binaries are published in **Releases**. To build your own:

```bash
pip install pyinstaller
# see docs/BUILD_EXE.md for one-shot commands per tool
```

See [docs/BUILD_EXE.md](docs/BUILD_EXE.md).

---

## The products

### 1. PDFForge — `pdfforge`
- `merge` · `split` · `compress` · `img2pdf` · `pdf2img` · `encrypt` · `decrypt` · `rotate` · `text`
- Deps: `pypdf`, `Pillow`, `PyMuPDF`

### 2. TidyFold — `tidyfold`
- `organize` (by category / extension / date) · `rename` (patterns, sequences, find-replace) · `dedupe` (SHA-256) · `clean` (empty folders)
- Deps: **none** (pure Python standard library)

### 3. PixSqueeze — `pixsqueeze`
- `resize` · `compress` · `convert` (png/jpg/webp/avif/bmp/tiff) · `strip` (EXIF) · `watermark` · `sheet` (contact sheet)
- Deps: `Pillow`

---

## Repository layout

```
forgekit/
├─ tools/
│  ├─ pdfforge/     PDF toolbox
│  ├─ tidyfold/     file organizer
│  └─ pixsqueeze/   image batch processor
├─ branding/        SVG logos + favicon sources
├─ docs/            BUILD_EXE, MARKETING, BRAND
└─ LICENSE          MIT
```

## Branding & marketing

- [docs/BRAND.md](docs/BRAND.md) — name, voice, colors, logo rationale
- [docs/MARKETING.md](docs/MARKETING.md) — the full go-to-market plan
- [docs/BUILD_EXE.md](docs/BUILD_EXE.md) — PyInstaller packaging

## License

MIT — see [LICENSE](LICENSE).
