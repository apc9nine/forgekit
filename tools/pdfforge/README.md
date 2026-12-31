# PDFForge

**Merge, split, compress, encrypt, and convert PDFs — locally, from the command line.**

No uploads, no accounts, no watermarks. Your files never leave your machine.

```bash
pip install forgekit-pdfforge
```

Then the command is `pdfforge`:

```bash
# Merge several PDFs into one
pdfforge merge a.pdf b.pdf c.pdf -o combined.pdf

# Split a PDF into single pages
pdfforge split book.pdf -o pages/

# Split only pages 1-3 and 7
pdfforge split book.pdf -o pages/ -r 1-3,7

# Shrink a bloated PDF
pdfforge compress big.pdf -o small.pdf

# Turn images into a PDF
pdfforge img2pdf scan1.png scan2.jpg -o scans.pdf

# Render PDF pages back to images
pdfforge pdf2img book.pdf -o pages/ -f png --dpi 200

# Password-protect / unlock a PDF
pdfforge encrypt secret.pdf -o locked.pdf -p hunter2
pdfforge decrypt locked.pdf -o open.pdf -p hunter2

# Rotate pages 90 / 180 / 270 degrees
pdfforge rotate form.pdf -o rotated.pdf -a 90

# Extract all text to a .txt file
pdfforge text report.pdf -o report.txt
```

Run `pdfforge` with no arguments for an interactive menu.

## Features

- **merge** — combine any number of PDFs, in order
- **split** — one page per file, or exact page ranges
- **compress** — downsampled embedded images, smaller files
- **img2pdf** — png / jpg / webp / bmp / tiff → single PDF
- **pdf2img** — true page rendering via PyMuPDF
- **encrypt / decrypt** — AES password protection
- **rotate** — fix scanned pages
- **text** — dump text to a file

## Why PDFForge

- **Private by design** — everything runs offline. Nothing is sent to a server.
- **Batch-friendly** — script it, pipe it, drop it into a workflow.
- **Free & open source** — MIT license, no feature paywalls.

## Links

- Source: https://github.com/apc9nine/forgekit
- Issues: https://github.com/apc9nine/forgekit/issues
