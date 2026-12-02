#!/usr/bin/env python3
"""Render the v5 Bio Card from card.svg and its prepared photographic layers."""

import argparse
import ctypes as c
import os
import shutil
import subprocess
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

try:
    from PIL import Image, PngImagePlugin
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import (
        ArrayObject, DecodedStreamObject, DictionaryObject, NameObject,
        NumberObject, RectangleObject,
    )
except ImportError as exc:
    raise SystemExit(f"{exc}. Install python3-pil and python3-pypdf.") from exc


ROOT = Path(__file__).resolve().parent
SVG = ROOT / "card.svg"
PROFILE = Path("/usr/share/color/icc/ghostscript/srgb.icc")
STEM = "lwpie-enlightened-woodgrain-v5"
TITLE = "lwpie | Ingress Enlightened | Woodgrain V"
DESCRIPTION = "Agent lwpie, Call Sign BD1FID, Since 2018. Enlightened Bio Card."

# The artwork uses 400 design units per inch. The trim is 2.5 × 3.5 inches.
POINTS_PER_UNIT = 72 / 400
BLEED = 3 * 400 / 25.4
WIDTH = 1000 + 2 * BLEED
HEIGHT = 1400 + 2 * BLEED


def check_inputs():
    for program, package in (("fc-match", "fontconfig"), ("pdftoppm", "poppler-utils")):
        if not shutil.which(program):
            raise SystemExit(f"Missing {program}. Install {package}.")
    if not PROFILE.is_file():
        raise SystemExit(f"Missing {PROFILE}. Install libgs-common.")
    document = ElementTree.parse(SVG)
    for image in document.findall(".//{http://www.w3.org/2000/svg}image"):
        path = ROOT / image.attrib["{http://www.w3.org/1999/xlink}href"]
        if not path.is_file():
            raise SystemExit(f"Missing artwork layer: {path}")
    for family, weight in (("Inter Display", "bold"), ("Roboto Condensed", "medium"),
                           ("PT Mono", "regular"), ("PT Mono", "bold")):
        result = subprocess.check_output(
            ["fc-match", "-f", "%{family}\t%{style}", f"{family}:weight={weight}"],
            text=True,
        )
        families, styles = result.strip().split("\t")
        if family not in families.split(",") or weight not in styles.lower().split(","):
            raise SystemExit(f"Install {family} ({weight}) before rendering.")


def render_svg(path):
    """Draw directly at print scale so the text and marks stay vector in the PDF."""
    try:
        cairo = c.CDLL("libcairo.so.2")
        rsvg = c.CDLL("librsvg-2.so.2")
        gobject = c.CDLL("libgobject-2.0.so.0")
    except OSError as exc:
        raise SystemExit(f"{exc}. Install libcairo2 and librsvg2-2.") from exc

    def bind(library, name, result, *args):
        function = getattr(library, name)
        function.restype, function.argtypes = result, args
        return function

    ptr, string, real = c.c_void_p, c.c_char_p, c.c_double
    viewport = real * 4
    load_svg = bind(rsvg, "rsvg_handle_new_from_file", ptr, string, ptr)
    draw = bind(rsvg, "rsvg_handle_render_document", c.c_int, ptr, ptr, c.POINTER(viewport), ptr)
    make_pdf = bind(cairo, "cairo_pdf_surface_create", ptr, string, real, real)
    with ExitStack() as cleanup:
        svg = load_svg(os.fsencode(SVG), None)
        if not svg:
            raise SystemExit(f"librsvg could not read {SVG}")
        cleanup.callback(bind(gobject, "g_object_unref", None, ptr), svg)
        surface = make_pdf(os.fsencode(path), WIDTH * POINTS_PER_UNIT, HEIGHT * POINTS_PER_UNIT)
        cleanup.callback(bind(cairo, "cairo_surface_destroy", None, ptr), surface)
        context = bind(cairo, "cairo_create", ptr, ptr)(surface)
        cleanup.callback(bind(cairo, "cairo_destroy", None, ptr), context)
        bind(cairo, "cairo_scale", None, ptr, real, real)(context, POINTS_PER_UNIT, POINTS_PER_UNIT)
        if not draw(svg, context, c.byref(viewport(0, 0, WIDTH, HEIGHT)), None):
            raise RuntimeError("librsvg failed to render the card")
        bind(cairo, "cairo_show_page", None, ptr)(context)
        bind(cairo, "cairo_surface_finish", None, ptr)(surface)
        if bind(cairo, "cairo_surface_status", c.c_int, ptr)(surface):
            raise RuntimeError(f"Cairo failed to write {path}")


def export(work, output):
    raw = work / "render.pdf"
    render_svg(raw)
    profile = PROFILE.read_bytes()
    source = PdfReader(raw)
    writer = PdfWriter()
    writer.pdf_header = source.pdf_header
    page = writer.add_page(source.pages[0])
    page.trimbox = RectangleObject([
        BLEED * POINTS_PER_UNIT, BLEED * POINTS_PER_UNIT,
        (1000 + BLEED) * POINTS_PER_UNIT, (1400 + BLEED) * POINTS_PER_UNIT,
    ])
    page.bleedbox = page.mediabox

    # Rasterize the trim in the design's sRGB values before tagging both exports.
    preview = PdfWriter()
    preview.add_page(page).cropbox = page.trimbox
    preview.write(work / "trim.pdf")
    subprocess.run(["pdftoppm", "-cropbox", "-r", "600", "-singlefile", "-png",
                    str(work / "trim.pdf"), str(work / "trim")], check=True)
    info = PngImagePlugin.PngInfo()
    info.add_text("Title", TITLE)
    info.add_text("Description", DESCRIPTION)
    with Image.open(work / "trim.png") as image:
        if image.size != (1500, 2100):
            raise RuntimeError(f"Unexpected trim raster size: {image.size}")
        image.save(work / f"{STEM}.png", dpi=(600, 600), icc_profile=profile,
                   pnginfo=info, optimize=True)

    icc = DecodedStreamObject()
    icc.set_data(profile)
    icc[NameObject("/N")] = NumberObject(3)
    icc[NameObject("/Alternate")] = NameObject("/DeviceRGB")
    colors = page["/Resources"].setdefault(NameObject("/ColorSpace"), DictionaryObject())
    colors.get_object()[NameObject("/DefaultRGB")] = ArrayObject(
        [NameObject("/ICCBased"), writer._add_object(icc)]
    )
    writer.add_metadata({"/Title": TITLE, "/Subject": DESCRIPTION})
    writer.write(work / f"{STEM}-print.pdf")
    for name in (f"{STEM}.png", f"{STEM}-print.pdf"):
        (work / name).replace(output / name)
        print(output / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "output",
                        help="destination directory (default: output beside card.svg)")
    output = parser.parse_args().output_dir.resolve()
    check_inputs()
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temporary:
        export(Path(temporary), output)


if __name__ == "__main__":
    main()
