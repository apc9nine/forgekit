# ForgeKit — Brand Guide

## 1. The name

**ForgeKit** — "forge" = we build/transform things; "kit" = a set of ready tools.
It positions the studio as a maker of *practical, single-purpose tools that get a
job done*, not bloated software suites.

Tagline: **"Tools that just work."**

The three products inherit the "verb + noun" naming so each one is instantly
self-describing and search-friendly:

| Product | Name logic | Logo color |
|---------|-----------|------------|
| PDFForge | forge your PDFs | Forge Orange `#FF5A1F` |
| TidyFold | tidy + fold(er) | Tidy Teal `#0EA5A5` |
| PixSqueeze | pixel + squeeze (compress) | Pix Violet `#7C3AED` |

## 2. Logo

- Master mark: `branding/forgekit-logo.svg` — dark slate rounded square, orange
  hexagon with an "F". The hexagon reads as a wrench-nut/bolt = hardware = tools.
- Each product has its own glyph in the same rounded-square family so the line
  looks like a *system*, not three random apps.
- Export PNGs at 512, 256, 128, 64, 32, and 16 px for favicons/OG images:
  ```bash
  # requires rsvg-convert or Inkscape, e.g.:
  rsvg-convert -w 512 -h 512 branding/forgekit-logo.svg -o branding/forgekit-logo.png
  ```
  (or open in Inkscape → Export PNG, or use an online SVG→PNG converter once.)

## 3. Color system

| Role | Hex | Use |
|------|-----|-----|
| Slate (base) | `#1E293B` | badge backgrounds, headings |
| Forge Orange | `#FF5A1F` → `#FF8A50` | primary brand, PDFForge |
| Tidy Teal | `#0EA5A5` → `#2DD4BF` | TidyFold |
| Pix Violet | `#7C3AED` → `#A78BFA` | PixSqueeze |
| Paper | `#F8FAFC` | page background, light text on dark |

## 4. Voice

- Plain, direct, no jargon. "Merge your PDFs in one command."
- Second person ("you"), active verbs ("drag in, get sorted files out").
- Never say "robust", "enterprise-grade", or "AI-powered" unless it is literally
  true. Trust is the brand: **local, private, no uploads, no accounts.**

## 5. Assets checklist

- [x] `forgekit-logo.svg` — master mark
- [x] `pdfforge-logo.svg`
- [x] `tidyfold-logo.svg`
- [x] `pixsqueeze-logo.svg`
- [ ] PNG exports (512/256/128/64/32/16) for GitHub, favicon, Open Graph
- [ ] GitHub social preview card (1280×640) using the master mark + tagline
