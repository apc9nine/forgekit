# PixSqueeze

**Batch resize, compress, convert, watermark, and strip metadata from images — locally.**

Process a whole folder of photos in one command. Nothing is uploaded.

```bash
pip install forgekit-pixsqueeze
```

Then the command is `pixsqueeze`:

```bash
# Resize every image to 1080px wide (aspect ratio kept)
pixsqueeze resize ./photos -o ./web --width 1080

# Compress images (re-encode, target quality)
pixsqueeze compress ./photos -o ./small -q 70

# Convert a folder from PNG to JPG
pixsqueeze convert ./photos -o ./jpg -f jpg

# Convert to WebP / AVIF / BMP / TIFF the same way
pixsqueeze convert ./photos -o ./webp -f webp

# Remove EXIF/GPS metadata from every photo
pixsqueeze strip ./photos -o ./clean

# Add a text or logo watermark in the corner
pixsqueeze watermark ./photos -o ./marked --text "© Me" --position bottomright

# Build a contact sheet (grid) of a folder
pixsqueeze sheet ./photos -o sheet.png --cols 5
```

Add `-r` to recurse into subfolders.

## Features

- **resize** — by width, height, or percent (keeps aspect ratio)
- **compress** — re-encode JPEGs (or anything → JPEG) at a target quality
- **convert** — png / jpg / webp / avif / bmp / tiff
- **strip** — remove EXIF, GPS, and other metadata
- **watermark** — text or image overlay, adjustable position & opacity
- **sheet** — contact-sheet grids from a folder

## Why PixSqueeze

- **Private** — runs entirely on your machine. Metadata stays deleted, photos stay local.
- **Batch-first** — one command handles thousands of files.
- **Free & open source** — MIT license.

## Links

- Source: https://github.com/apc9nine/forgekit
- Issues: https://github.com/apc9nine/forgekit/issues
