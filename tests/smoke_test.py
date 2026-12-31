"""End-to-end smoke test for all three ForgeKit tools.

Run from anywhere:
    python tests/smoke_test.py

Requires: pypdf, Pillow (PyMuPDF optional, pdf2img is skipped without it).
"""
import importlib.util
import os
import shutil
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    from PIL import Image
    tmp = tempfile.mkdtemp(prefix="forgekit_smoke_")

    # fixtures
    img_dir = os.path.join(tmp, "imgs")
    os.makedirs(img_dir)
    for i, color in enumerate([(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]):
        Image.new("RGB", (400, 300), color).save(os.path.join(img_dir, f"i{i}.png"))

    from pypdf import PdfWriter
    pdf1, pdf2 = os.path.join(tmp, "a.pdf"), os.path.join(tmp, "b.pdf")
    w = PdfWriter(); w.add_blank_page(612, 792); w.add_blank_page(612, 792)
    with open(pdf1, "wb") as f:
        w.write(f)
    w2 = PdfWriter(); w2.add_blank_page(612, 792)
    with open(pdf2, "wb") as f:
        w2.write(f)

    pf = load("pdfforge_mod", os.path.join(REPO, "tools", "pdfforge", "pdfforge.py"))
    pf.cmd_merge([pdf1, pdf2], os.path.join(tmp, "merged.pdf"))
    pf.cmd_split(os.path.join(tmp, "merged.pdf"), os.path.join(tmp, "split"), None)
    pf.cmd_compress(os.path.join(tmp, "merged.pdf"), os.path.join(tmp, "compressed.pdf"), 50)
    pf.cmd_img2pdf([os.path.join(img_dir, "i0.png")], os.path.join(tmp, "imgs.pdf"))
    pf.cmd_encrypt(os.path.join(tmp, "merged.pdf"), os.path.join(tmp, "enc.pdf"), "pw123")
    pf.cmd_decrypt(os.path.join(tmp, "enc.pdf"), os.path.join(tmp, "dec.pdf"), "pw123")
    pf.cmd_rotate(os.path.join(tmp, "merged.pdf"), os.path.join(tmp, "rot.pdf"), 90)
    pf.cmd_text(os.path.join(tmp, "merged.pdf"), os.path.join(tmp, "out.txt"))

    px = load("pixsqueeze_mod", os.path.join(REPO, "tools", "pixsqueeze", "pixsqueeze.py"))
    px.cmd_resize(img_dir, os.path.join(tmp, "resized"), 200, 0, 0, False)
    px.cmd_convert(img_dir, os.path.join(tmp, "conv"), "jpg", 85, False)
    px.cmd_compress(img_dir, os.path.join(tmp, "sqz"), 60, "jpg", False)
    px.cmd_strip(img_dir, os.path.join(tmp, "clean"), False)
    px.cmd_watermark(img_dir, os.path.join(tmp, "wm"), "ForgeKit", "", "bottomright", 60, False)
    px.cmd_sheet(img_dir, os.path.join(tmp, "sheet.png"), 2, 100, False)

    tf = load("tidyfold_mod", os.path.join(REPO, "tools", "tidyfold", "tidyfold.py"))
    messy = os.path.join(tmp, "messy")
    os.makedirs(messy)
    for fn in ["notes.txt", "photo.png", "song.mp3", "movie.mp4", "doc.pdf",
               "code.py", "app.exe", "archive.zip"]:
        open(os.path.join(messy, fn), "wb").write(os.urandom(10))
    data = os.urandom(50)
    open(os.path.join(messy, "dup1.bin"), "wb").write(data)
    open(os.path.join(messy, "dup2.bin"), "wb").write(data)
    tf.cmd_organize(messy, "category", False)
    tf.cmd_rename(messy, "test_", "", "", "", "lower", 0, True)
    tf.cmd_dedupe(messy, "report", False)
    tf.cmd_clean(messy, False)

    shutil.rmtree(tmp)
    print("\nALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
