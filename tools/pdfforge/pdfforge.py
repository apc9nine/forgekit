#!/usr/bin/env python3
"""
PDFForge — a fast, local PDF toolbox.

Subcommands:
    merge      Combine multiple PDFs into one
    split      Split a PDF into single pages or page ranges
    compress   Reduce file size by downsampling embedded images
    img2pdf    Convert images (png/jpg/webp/bmp/tiff) into a single PDF
    pdf2img    Render PDF pages to images (png/jpg/webp)
    encrypt    Password-protect a PDF
    decrypt    Remove the password from a PDF
    rotate     Rotate pages 90/180/270 degrees
    text       Extract text to a .txt file

Copyright (c) 2026 ForgeKit. MIT License.
"""
from __future__ import annotations

import argparse
import io
import os
import sys

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:  # pragma: no cover - handled at runtime
    PdfReader = PdfWriter = None

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

try:
    import pymupdf as fitz  # PyMuPDF (2.x+), used for true page rendering in pdf2img
except ImportError:  # pragma: no cover
    try:
        import fitz  # PyMuPDF 1.x
    except ImportError:
        fitz = None

APP_NAME = "PDFForge"
VERSION = "1.0.0"

PDF_IMAGE_FORMATS = ("png", "jpg", "jpeg", "webp", "bmp", "tiff", "gif")


# --------------------------------------------------------------------------- #
# Dependency guards
# --------------------------------------------------------------------------- #
def need_pypdf() -> None:
    if PdfReader is None:
        sys.exit("Missing dependency. Run: pip install pypdf")


def need_pillow() -> None:
    if Image is None:
        sys.exit("Missing dependency. Run: pip install Pillow")


def need_fitz() -> None:
    if fitz is None:
        sys.exit("pdf2img needs PyMuPDF. Run: pip install pymupdf")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def ensure_out_dir(path: str) -> None:
    d = os.path.dirname(os.path.abspath(path))
    if d:
        os.makedirs(d, exist_ok=True)


def parse_ranges(spec: str, total: int) -> list[int]:
    """Parse '1-3,5,7-9' (1-indexed) into a sorted list of page numbers."""
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            start = int(a) if a else 1
            end = int(b) if b else total
            pages.update(range(start, end + 1))
        else:
            pages.add(int(part))
    return sorted(p for p in pages if 1 <= p <= total)


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
def cmd_merge(paths: list[str], out: str) -> None:
    need_pypdf()
    writer = PdfWriter()
    total = 0
    for p in paths:
        if not os.path.isfile(p):
            print(f"  [skip] missing: {p}")
            continue
        reader = PdfReader(p)
        writer.append(reader)
        total += len(reader.pages)
        print(f"  + {p}  ({len(reader.pages)} pages)")
    if total == 0:
        sys.exit("No valid input files.")
    ensure_out_dir(out)
    with open(out, "wb") as f:
        writer.write(f)
    print(f"\nMerged {total} pages -> {out}")


def cmd_split(path: str, outdir: str, ranges: str | None) -> None:
    need_pypdf()
    reader = PdfReader(path)
    total = len(reader.pages)
    os.makedirs(outdir, exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]

    if ranges:
        wanted = parse_ranges(ranges, total)
    else:
        wanted = list(range(1, total + 1))

    for n in wanted:
        writer = PdfWriter()
        writer.add_page(reader.pages[n - 1])
        dest = os.path.join(outdir, f"{base}_p{n:04d}.pdf")
        with open(dest, "wb") as f:
            writer.write(f)
        print(f"  wrote {dest}")
    print(f"\nSplit {len(wanted)} page(s) from {path} -> {outdir}")


def cmd_compress(path: str, out: str, quality: int = 70, max_dim: int = 2000) -> None:
    need_pypdf()
    need_pillow()
    reader = PdfReader(path)
    writer = PdfWriter()
    writer.append(reader)

    replaced = 0
    for page in writer.pages:
        for img in page.images:
            try:
                pil = img.image.convert("RGB")
                if max(pil.size) > max_dim:
                    pil.thumbnail((max_dim, max_dim))
                img.replace(pil, quality=quality)
                replaced += 1
            except Exception:
                pass

    try:
        writer.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    except Exception:
        pass

    ensure_out_dir(out)
    with open(out, "wb") as f:
        writer.write(f)

    before = os.path.getsize(path)
    after = os.path.getsize(out)
    saved = before - after
    pct = (saved / before * 100) if before else 0
    print(f"Compressed {replaced} image(s).")
    print(f"{before/1024:,.0f} KB -> {after/1024:,.0f} KB  ({pct:.0f}% smaller)")


def cmd_img2pdf(paths: list[str], out: str) -> None:
    need_pillow()
    images = []
    for p in paths:
        if not os.path.isfile(p):
            print(f"  [skip] missing: {p}")
            continue
        images.append(Image.open(p).convert("RGB"))
        print(f"  + {p}")
    if not images:
        sys.exit("No valid images.")
    ensure_out_dir(out)
    images[0].save(out, "PDF", save_all=True, append_images=images[1:])
    print(f"\nCreated {out} from {len(images)} image(s).")


def cmd_pdf2img(path: str, outdir: str, fmt: str, dpi: int) -> None:
    need_fitz()
    need_pillow()
    fmt = fmt.lower().lstrip(".")
    os.makedirs(outdir, exist_ok=True)
    doc = fitz.open(path)
    base = os.path.splitext(os.path.basename(path))[0]
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=dpi)
        img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        dest = os.path.join(outdir, f"{base}_p{i + 1:04d}.{fmt}")
        if fmt in ("jpg", "jpeg"):
            img.save(dest, quality=92)
        else:
            img.save(dest, fmt.upper())
        print(f"  saved {dest}")
    print(f"\nRendered {len(doc)} page(s) -> {outdir}")


def _encrypt(writer: PdfWriter, password: str) -> None:
    try:
        writer.encrypt(user_password=password, owner_password=password)
    except TypeError:
        writer.encrypt(user_pwd=password, owner_pwd=password)


def cmd_encrypt(path: str, out: str, password: str) -> None:
    need_pypdf()
    writer = PdfWriter()
    writer.append(PdfReader(path))
    _encrypt(writer, password)
    ensure_out_dir(out)
    with open(out, "wb") as f:
        writer.write(f)
    print(f"Encrypted -> {out}")


def cmd_decrypt(path: str, out: str, password: str) -> None:
    need_pypdf()
    reader = PdfReader(path)
    if reader.is_encrypted:
        result = reader.decrypt(password)
        if result == 0:
            sys.exit("Wrong password.")
    writer = PdfWriter()
    writer.append(reader)
    ensure_out_dir(out)
    with open(out, "wb") as f:
        writer.write(f)
    print(f"Decrypted -> {out}")


def cmd_rotate(path: str, out: str, angle: int) -> None:
    need_pypdf()
    reader = PdfReader(path)
    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(angle)
        writer.add_page(page)
    ensure_out_dir(out)
    with open(out, "wb") as f:
        writer.write(f)
    print(f"Rotated {angle}deg -> {out}")


def cmd_text(path: str, out: str) -> None:
    need_pypdf()
    reader = PdfReader(path)
    chunks = []
    for i, page in enumerate(reader.pages):
        chunks.append(f"--- page {i + 1} ---\n{page.extract_text() or ''}\n")
    ensure_out_dir(out)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(chunks))
    print(f"Extracted text -> {out}")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="pdfforge",
        description=f"{APP_NAME} {VERSION} — local PDF toolbox.",
    )
    sub = p.add_subparsers(dest="cmd", required=False)

    m = sub.add_parser("merge", help="combine PDFs")
    m.add_argument("paths", nargs="+", help="input PDFs")
    m.add_argument("-o", "--out", required=True)

    s = sub.add_parser("split", help="split into pages or ranges")
    s.add_argument("path")
    s.add_argument("-o", "--out", default="out")
    s.add_argument("-r", "--ranges", help="e.g. 1-3,5,7-9 (1-indexed)")

    c = sub.add_parser("compress", help="shrink file size")
    c.add_argument("path")
    c.add_argument("-o", "--out", required=True)
    c.add_argument("-q", "--quality", type=int, default=70)
    c.add_argument("--max-dim", type=int, default=2000)

    i = sub.add_parser("img2pdf", help="images -> PDF")
    i.add_argument("paths", nargs="+")
    i.add_argument("-o", "--out", required=True)

    r = sub.add_parser("pdf2img", help="PDF pages -> images")
    r.add_argument("path")
    r.add_argument("-o", "--out", default="out")
    r.add_argument("-f", "--format", default="png", choices=PDF_IMAGE_FORMATS)
    r.add_argument("--dpi", type=int, default=150)

    e = sub.add_parser("encrypt", help="add a password")
    e.add_argument("path")
    e.add_argument("-o", "--out", required=True)
    e.add_argument("-p", "--password", required=True)

    d = sub.add_parser("decrypt", help="remove a password")
    d.add_argument("path")
    d.add_argument("-o", "--out", required=True)
    d.add_argument("-p", "--password", required=True)

    t = sub.add_parser("rotate", help="rotate pages")
    t.add_argument("path")
    t.add_argument("-o", "--out", required=True)
    t.add_argument("-a", "--angle", type=int, default=90, choices=[90, 180, 270])

    x = sub.add_parser("text", help="extract text")
    x.add_argument("path")
    x.add_argument("-o", "--out", required=True)

    return p


def interactive() -> None:
    print(f"\n=== {APP_NAME} {VERSION} ===\n")
    menu = [
        ("Merge PDFs", "merge"),
        ("Split PDF", "split"),
        ("Compress PDF", "compress"),
        ("Images -> PDF", "img2pdf"),
        ("PDF -> Images", "pdf2img"),
        ("Encrypt PDF", "encrypt"),
        ("Decrypt PDF", "decrypt"),
        ("Rotate PDF", "rotate"),
        ("Extract text", "text"),
    ]
    for i, (label, _) in enumerate(menu, 1):
        print(f"  {i}. {label}")
    print("  0. Quit")

    try:
        choice = int(input("\nPick a number: "))
    except (EOFError, ValueError):
        return
    if choice == 0:
        return
    if not 1 <= choice <= len(menu):
        print("Invalid choice.")
        return

    _, cmd = menu[choice - 1]

    if cmd == "merge":
        paths = [s.strip() for s in input("PDF paths (space separated): ").split() if s.strip()]
        out = input("Output file: ").strip()
        if paths and out:
            cmd_merge(paths, out)
    elif cmd == "split":
        path = input("Input PDF: ").strip()
        out = input("Output folder: ").strip() or "out"
        ranges = input("Ranges (optional, e.g. 1-3,5): ").strip() or None
        if path:
            cmd_split(path, out, ranges)
    elif cmd == "compress":
        path = input("Input PDF: ").strip()
        out = input("Output file: ").strip()
        if path and out:
            cmd_compress(path, out)
    elif cmd == "img2pdf":
        paths = [s.strip() for s in input("Image paths (space separated): ").split() if s.strip()]
        out = input("Output file: ").strip()
        if paths and out:
            cmd_img2pdf(paths, out)
    elif cmd == "pdf2img":
        path = input("Input PDF: ").strip()
        out = input("Output folder: ").strip() or "out"
        fmt = input("Format [png]: ").strip() or "png"
        if path:
            cmd_pdf2img(path, out, fmt, 150)
    elif cmd == "encrypt":
        path = input("Input PDF: ").strip()
        out = input("Output file: ").strip()
        pw = input("Password: ").strip()
        if path and out and pw:
            cmd_encrypt(path, out, pw)
    elif cmd == "decrypt":
        path = input("Input PDF: ").strip()
        out = input("Output file: ").strip()
        pw = input("Password: ").strip()
        if path and out:
            cmd_decrypt(path, out, pw)
    elif cmd == "rotate":
        path = input("Input PDF: ").strip()
        out = input("Output file: ").strip()
        angle = input("Angle [90/180/270]: ").strip() or "90"
        if path and out:
            cmd_rotate(path, out, int(angle))
    elif cmd == "text":
        path = input("Input PDF: ").strip()
        out = input("Output txt: ").strip()
        if path and out:
            cmd_text(path, out)

    input("\nPress Enter to exit...")


def main() -> None:
    if len(sys.argv) == 1:
        interactive()
        return
    args = build_parser().parse_args()
    if args.cmd == "merge":
        cmd_merge(args.paths, args.out)
    elif args.cmd == "split":
        cmd_split(args.path, args.out, args.ranges)
    elif args.cmd == "compress":
        cmd_compress(args.path, args.out, args.quality, args.max_dim)
    elif args.cmd == "img2pdf":
        cmd_img2pdf(args.paths, args.out)
    elif args.cmd == "pdf2img":
        cmd_pdf2img(args.path, args.out, args.format, args.dpi)
    elif args.cmd == "encrypt":
        cmd_encrypt(args.path, args.out, args.password)
    elif args.cmd == "decrypt":
        cmd_decrypt(args.path, args.out, args.password)
    elif args.cmd == "rotate":
        cmd_rotate(args.path, args.out, args.angle)
    elif args.cmd == "text":
        cmd_text(args.path, args.out)
    else:
        build_parser().print_help()


if __name__ == "__main__":
    main()
