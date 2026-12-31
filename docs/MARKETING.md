# ForgeKit — Marketing & Go-To-Market Plan

## 1. Strategy in one sentence

Ship three small, free, local tools that each map to a **high-volume, high-intent
search query**, and let each tool's GitHub README + release binary capture that
search traffic forever.

Why this works: utility apps win on **search intent**, not ads. People don't
"discover" a PDF merger — they type "merge pdf files" and click the first thing
that looks fast, free, and safe. That is exactly what these three tools are.

## 2. The three search bets (what people are actually typing)

| Product | Target queries (evergreen, high volume) |
|---------|------------------------------------------|
| PDFForge | "merge pdf", "compress pdf", "pdf to jpg", "convert image to pdf", "password protect pdf", "split pdf" |
| TidyFold | "organize my downloads folder", "bulk rename files", "find duplicate files", "clean up my desktop" |
| PixSqueeze | "compress images", "resize image", "webp to png", "remove exif data", "batch resize images", "watermark photos" |

These are "do the thing right now" searches — ideal for a downloadable tool,
because the person is already holding files they want to transform.

## 3. Channels (in order of ROI)

### A. GitHub (the hub) — do first
1. One repo `forgekit/forgekit` (or three repos + an umbrella org). Recommend:
   - Org: `ForgeKit`
   - Repo: `ForgeKit/forgekit` with this README + the three tools.
2. Put the **target search phrase** in the repo title line and first H1.
   e.g. `PDFForge — merge, split, and compress PDFs locally (free)`.
3. Add `topics`: `pdf`, `pdf-tools`, `file-organizer`, `image-processing`,
   `utility`, `cli`, `python`, `windows`, `productivity`.
4. Release pre-built `.exe` binaries (see BUILD_EXE.md) and link them in a
   "Downloads" section — most search traffic wants the binary, not the code.

### B. Search / SEO
- GitHub READMEs rank in Google for these queries already. Include an exact
  "how to" line per command: `pdfforge merge a.pdf b.pdf -o merged.pdf`.
- Add a `<summary>`-style FAQ block: "How do I merge PDFs on Windows?" →
  answer with the command. Long-tail SEO gold.
- Create a 1-page landing site later (`forgekit.dev`) with the same
  query-phrase headings. Static HTML is enough.

### C. Communities
- **r/software, r/Python, r/Windows11, r/productivity** — post a "I made X, free,
  no uploads" thread. Frame as *showing work*, not advertising.
- **Hacker News "Show HN"** — one post per tool, spaced a week apart.
- **YouTube shorts / TikTok**: 30-second "organize 10,000 files in one command"
  demos convert extremely well for utility tools.

### D. App stores / package managers
- **Scoop / winget / Chocolatey** for Windows: `scoop install pdfforge`.
  This is where "download pdf merger" searchers end up on Windows.
- **PyPI**: publish each as `pip install pdfforge` etc. — gives you the CLI
  audience and more SEO.

## 4. 30-day launch calendar

| Day | Action |
|-----|--------|
| 1 | Push code, READMEs, logos; tag v1.0.0 |
| 2 | Build & publish `.exe` releases + `winget`/`scoop` manifests |
| 3 | Show HN #1 (PDFForge) |
| 7 | Reddit posts (r/Python, r/software) |
| 10 | Show HN #2 (TidyFold) |
| 14 | YouTube short demo #1 |
| 17 | Show HN #3 (PixSqueeze) |
| 21 | Landing page live, blog post "10 file tasks you can automate in seconds" |
| 28 | Review search console / GitHub traffic, iterate on the highest-traffic tool |

## 5. Growth loop

1. Someone searches "compress pdf" → lands on GitHub README / release.
2. Tool works in 5 seconds, no signup, files stay local.
3. They star the repo, share it, or install the sibling tools.
4. Stars + downloads + backlinks → higher search rank → more of step 1.

The key discipline: **never gate the core action behind an account, a wall, or
watermarks.** The free local utility IS the growth engine. Monetize later with
a "Pro" (batch folders, watch-mode, GUI) if you want, not before traffic exists.

## 6. Metrics that matter

- GitHub: stars, clones/week, release downloads/week
- Search: impressions/clicks for "merge pdf", "compress pdf", "organize downloads"
- Community: posts that clear 20+ upvotes/comments
- Conversion: release download → (later) newsletter signup
