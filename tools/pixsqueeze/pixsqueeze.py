#!/usr/bin/env python3
"""
PixSqueeze — batch image processor: resize, compress, convert, strip, watermark.

Subcommands:
    resize      Resize by width / height / percent (keeps aspect ratio)
    compress    Re-encode JPEGs (or any image to JPEG) at a target quality
    convert     Convert between png / jpg / webp / avif / bmp / tiff
    strip       Remove EXIF and other metadata
    watermark   Overlay text or an image watermark
    sheet       Build a contact sheet (grid) from a folder of images

Copyright (c) 2026 ForgeKit. MIT License.
"""
from __future__ import annotations

import argparse
import os
import sys

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:  # pragma: no cover
    Image = ImageDraw = ImageFont = ImageOps = None

APP_NAME = "PixSqueeze"
VERSION = "1.0.0"

FORMATS = ("png", "jpg", "jpeg", "webp", "avif", "bmp", "tiff")
RASTER_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".bmp", ".tiff", ".gif"}


def need_pillow() -> None:
    if Image is None:
        sys.exit("Missing dependency. Run: pip install Pillow")


def save_image(img: Image.Image, dest: str, fmt: str, quality: int) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    if fmt in ("jpg", "jpeg"):
        rgb = img.convert("RGB")
        rgb.save(dest, format="JPEG", quality=quality, optimize=True)
    elif fmt == "png":
        img.save(dest, format="PNG", optimize=True)
    elif fmt == "webp":
        img.convert("RGB").save(dest, format="WEBP", quality=quality)
    elif fmt == "avif":
        img.convert("RGB").save(dest, format="AVIF", quality=quality)
    elif fmt == "tiff":
        img.save(dest, format="TIFF")
    else:
        img.save(dest, format="BMP")


def iter_images(folder: str, recursive: bool) -> list[str]:
    out: list[str] = []
    if recursive:
        for root, _dirs, files in os.walk(folder):
            for f in files:
                if os.path.splitext(f)[1].lower() in RASTER_EXTS:
                    out.append(os.path.join(root, f))
    else:
        out = [
            os.path.join(folder, f)
            for f in sorted(os.listdir(folder))
            if os.path.splitext(f)[1].lower() in RASTER_EXTS
        ]
    return sorted(out)


def out_path(src: str, outdir: str, fmt: str, suffix: str = "") -> str:
    base = os.path.splitext(os.path.basename(src))[0]
    return os.path.join(outdir, f"{base}{suffix}.{fmt}")


# --------------------------------------------------------------------------- #
# resize
# --------------------------------------------------------------------------- #
def cmd_resize(folder: str, outdir: str, width: int, height: int,
               percent: float, recursive: bool) -> None:
    need_pillow()
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for p in iter_images(folder, recursive):
        try:
            img = Image.open(p)
            orig = img.size
            if percent:
                w, h = int(orig[0] * percent / 100), int(orig[1] * percent / 100)
            elif width and height:
                w, h = width, height
            elif width:
                h = int(orig[1] * width / orig[0])
                w = width
            elif height:
                w = int(orig[0] * height / orig[1])
                h = height
            else:
                print("Need --width, --height, or --percent")
                return

            img = img.resize((w, h), Image.LANCZOS)
            fmt = os.path.splitext(p)[1].lstrip(".").lower() or "png"
            dest = out_path(p, outdir, fmt, suffix="_resized")
            save_image(img, dest, fmt, 90)
            print(f"  {orig} -> {img.size}  {os.path.basename(dest)}")
            n += 1
        except Exception as e:
            print(f"  [error] {p}: {e}")
    print(f"\nResized {n} image(s).")


# --------------------------------------------------------------------------- #
# compress
# --------------------------------------------------------------------------- #
def cmd_compress(folder: str, outdir: str, quality: int, fmt: str,
                 recursive: bool) -> None:
    need_pillow()
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for p in iter_images(folder, recursive):
        try:
            img = Image.open(p)
            ext = os.path.splitext(p)[1].lstrip(".").lower()
            out_fmt = fmt or ("jpg" if ext in ("png", "bmp", "tiff", "webp", "avif") else ext)
            dest = out_path(p, outdir, out_fmt, suffix="_sqz")
            save_image(img, dest, out_fmt, quality)
            before, after = os.path.getsize(p), os.path.getsize(dest)
            pct = (1 - after / before) * 100 if before else 0
            print(f"  {os.path.basename(p)}: {before/1024:.0f}K -> {after/1024:.0f}K ({pct:.0f}% less)")
            n += 1
        except Exception as e:
            print(f"  [error] {p}: {e}")
    print(f"\nCompressed {n} image(s).")


# --------------------------------------------------------------------------- #
# convert
# --------------------------------------------------------------------------- #
def cmd_convert(folder: str, outdir: str, fmt: str, quality: int,
                recursive: bool) -> None:
    need_pillow()
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for p in iter_images(folder, recursive):
        try:
            img = Image.open(p)
            dest = out_path(p, outdir, fmt)
            save_image(img, dest, fmt, quality)
            print(f"  {os.path.basename(p)} -> {os.path.basename(dest)}")
            n += 1
        except Exception as e:
            print(f"  [error] {p}: {e}")
    print(f"\nConverted {n} image(s) to .{fmt}.")


# --------------------------------------------------------------------------- #
# strip
# --------------------------------------------------------------------------- #
def cmd_strip(folder: str, outdir: str, recursive: bool) -> None:
    need_pillow()
    os.makedirs(outdir, exist_ok=True)
    n = 0
    for p in iter_images(folder, recursive):
        try:
            img = Image.open(p)
            fmt = os.path.splitext(p)[1].lstrip(".").lower() or "png"
            dest = out_path(p, outdir, fmt, suffix="_clean")
            data = list(img.getdata())
            clean = Image.new(img.mode, img.size)
            clean.putdata(data)  # fresh image object carries no metadata
            save_image(clean, dest, fmt, 92)
            print(f"  stripped {os.path.basename(p)}")
            n += 1
        except Exception as e:
            print(f"  [error] {p}: {e}")
    print(f"\nStripped metadata from {n} image(s).")


# --------------------------------------------------------------------------- #
# watermark
# --------------------------------------------------------------------------- #
def cmd_watermark(folder: str, outdir: str, text: str, logo_path: str,
                  position: str, opacity: int, recursive: bool) -> None:
    need_pillow()
    if not text and not logo_path:
        sys.exit("Provide --text and/or --logo.")
    os.makedirs(outdir, exist_ok=True)

    logo = Image.open(logo_path).convert("RGBA") if logo_path else None
    n = 0
    for p in iter_images(folder, recursive):
        try:
            base = Image.open(p).convert("RGBA")
            layer = Image.new("RGBA", base.size, (0, 0, 0, 0))

            if logo:
                # scale logo to ~20% of the shorter side
                scale = min(base.size) * 0.2 / max(logo.size)
                lw, lh = int(logo.width * scale), int(logo.height * scale)
                l = logo.resize((lw, lh), Image.LANCZOS)
                l.putalpha(int(255 * opacity / 100))
                lx, ly = _position((lw, lh), base.size, position)
                layer.alpha_composite(l, (lx, ly))

            if text:
                draw = ImageDraw.Draw(layer)
                font = _load_font(max(18, min(base.size) // 12))
                tw, th = _text_size(draw, text, font)
                tx, ty = _position((tw, th), base.size, position, pad=20)
                fill = (255, 255, 255, int(255 * opacity / 100))
                draw.text((tx, ty), text, font=font, fill=fill)

            out = Image.alpha_composite(base, layer).convert("RGB")
            fmt = os.path.splitext(p)[1].lstrip(".").lower() or "png"
            dest = out_path(p, outdir, fmt, suffix="_wm")
            save_image(out, dest, fmt, 92)
            print(f"  watermarked {os.path.basename(p)}")
            n += 1
        except Exception as e:
            print(f"  [error] {p}: {e}")
    print(f"\nWatermarked {n} image(s).")


def _load_font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        try:
            return ImageFont.truetype("DejaVuSans.ttf", size)
        except OSError:
            return ImageFont.load_default()


def _text_size(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def _position(wh, canvas, position, pad=0):
    w, h = wh
    W, H = canvas
    if position == "topleft":
        return pad, pad
    if position == "topright":
        return W - w - pad, pad
    if position == "center":
        return (W - w) // 2, (H - h) // 2
    if position == "bottomleft":
        return pad, H - h - pad
    # bottomright default
    return W - w - pad, H - h - pad


# --------------------------------------------------------------------------- #
# sheet
# --------------------------------------------------------------------------- #
def cmd_sheet(folder: str, out: str, cols: int, thumb: int, recursive: bool) -> None:
    need_pillow()
    images = []
    for p in iter_images(folder, recursive):
        try:
            img = Image.open(p)
            img.thumbnail((thumb, thumb), Image.LANCZOS)
            images.append(img)
        except Exception as e:
            print(f"  [error] {p}: {e}")

    if not images:
        sys.exit("No images found.")

    cols = min(cols, len(images))
    rows = (len(images) + cols - 1) // cols
    pad = 8
    cell = thumb + pad
    sheet = Image.new("RGB", (cols * cell + pad, rows * cell + pad), "white")
    for i, img in enumerate(images):
        x = pad + (i % cols) * cell
        y = pad + (i // cols) * cell
        sheet.paste(img, (x, y))
    sheet.save(out)
    print(f"Contact sheet -> {out}  ({cols}x{rows})")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pixsqueeze",
        description=f"{APP_NAME} {VERSION} — batch image processor.",
    )
    p.add_argument("-r", "--recursive", action="store_true",
                   help="recurse into subfolders")
    sub = p.add_subparsers(dest="cmd", required=False)

    rs = sub.add_parser("resize")
    rs.add_argument("folder")
    rs.add_argument("-o", "--out", required=True)
    rs.add_argument("--width", type=int, default=0)
    rs.add_argument("--height", type=int, default=0)
    rs.add_argument("--percent", type=float, default=0)

    c = sub.add_parser("compress")
    c.add_argument("folder")
    c.add_argument("-o", "--out", required=True)
    c.add_argument("-q", "--quality", type=int, default=75)
    c.add_argument("-f", "--format", choices=FORMATS, default="")

    cv = sub.add_parser("convert")
    cv.add_argument("folder")
    cv.add_argument("-o", "--out", required=True)
    cv.add_argument("-f", "--format", required=True, choices=FORMATS)
    cv.add_argument("-q", "--quality", type=int, default=90)

    st = sub.add_parser("strip")
    st.add_argument("folder")
    st.add_argument("-o", "--out", required=True)

    w = sub.add_parser("watermark")
    w.add_argument("folder")
    w.add_argument("-o", "--out", required=True)
    w.add_argument("--text", default="")
    w.add_argument("--logo", default="")
    w.add_argument("--position", default="bottomright",
                   choices=["topleft", "topright", "bottomleft", "bottomright", "center"])
    w.add_argument("--opacity", type=int, default=60)

    sh = sub.add_parser("sheet")
    sh.add_argument("folder")
    sh.add_argument("-o", "--out", required=True)
    sh.add_argument("--cols", type=int, default=5)
    sh.add_argument("--thumb", type=int, default=200)

    return p


def interactive() -> None:
    print(f"\n=== {APP_NAME} {VERSION} ===\n")
    print("  1. Resize images")
    print("  2. Compress images")
    print("  3. Convert format")
    print("  4. Strip metadata")
    print("  5. Add watermark")
    print("  6. Make contact sheet")
    print("  0. Quit")
    try:
        choice = int(input("\nPick a number: "))
    except (EOFError, ValueError):
        return

    folder = input("Folder path: ").strip()
    if not folder:
        return
    out = input("Output folder/file: ").strip() or "out"

    if choice == 1:
        w = input("Width [0=auto]: ").strip() or "0"
        h = input("Height [0=auto]: ").strip() or "0"
        cmd_resize(folder, out, int(w), int(h), 0, False)
    elif choice == 2:
        q = input("Quality [75]: ").strip() or "75"
        cmd_compress(folder, out, int(q), "", False)
    elif choice == 3:
        fmt = input("Format [png/jpg/webp/avif/bmp/tiff]: ").strip() or "png"
        cmd_convert(folder, out, fmt, 90, False)
    elif choice == 4:
        cmd_strip(folder, out, False)
    elif choice == 5:
        text = input("Watermark text (optional): ").strip()
        cmd_watermark(folder, out, text, "", "bottomright", 60, False)
    elif choice == 6:
        cmd_sheet(folder, out, 5, 200, False)

    input("\nPress Enter to exit...")


def main() -> None:
    if len(sys.argv) == 1:
        interactive()
        return
    args = build_parser().parse_args()
    rec = args.recursive

    if args.cmd == "resize":
        cmd_resize(args.folder, args.out, args.width, args.height, args.percent, rec)
    elif args.cmd == "compress":
        cmd_compress(args.folder, args.out, args.quality, args.format, rec)
    elif args.cmd == "convert":
        cmd_convert(args.folder, args.out, args.format, args.quality, rec)
    elif args.cmd == "strip":
        cmd_strip(args.folder, args.out, rec)
    elif args.cmd == "watermark":
        cmd_watermark(args.folder, args.out, args.text, args.logo,
                      args.position, args.opacity, rec)
    elif args.cmd == "sheet":
        cmd_sheet(args.folder, args.out, args.cols, args.thumb, rec)
    else:
        build_parser().print_help()


if __name__ == "__main__":
    main()
