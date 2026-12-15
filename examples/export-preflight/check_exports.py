"""Check geometry and sample labels in the repository's existing static exports."""

import argparse
from pathlib import Path
import struct
from xml.etree import ElementTree as ET

from pypdf import PdfReader
from pypdf.errors import PyPdfError

SAMPLE_DIR = Path(__file__).resolve().parents[2]
ARTBOARD = (0, 0, 1600, 1000)
LABELS = ("SYNTHETIC CAPABILITY SAMPLE - NO CLIENT WORK", "Verify exports", "Approved handoff")
SVG = "{http://www.w3.org/2000/svg}"


def check_svg(path):
    root = ET.parse(path).getroot()
    view_box = tuple(float(part) for part in root.get("viewBox", "").split())
    if root.tag != SVG + "svg" or view_box != ARTBOARD:
        raise ValueError("SVG viewBox must be 0 0 1600 1000 for this sample.")
    labels = {" ".join("".join(element.itertext()).split()) for element in root.iter(SVG + "text")}
    missing = [label for label in LABELS if label not in labels]
    if missing:
        raise ValueError(f"SVG is missing live text for: {', '.join(missing)}.")
    font_declarations = sum((style.text or "").count("data:font/ttf;base64,") for style in root.iter(SVG + "style"))
    if font_declarations != 2:
        raise ValueError("SVG styles must include the two inline TrueType font sources.")
    return "SVG: 1600 x 1000 viewBox; 3 expected live labels and 2 inline font sources"


def check_png(path):
    png_header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\x0dIHDR"
    with path.open("rb") as source:
        head = source.read(24)
    if len(head) != 24 or not head.startswith(png_header):
        raise ValueError("PNG signature or first IHDR chunk is missing.")
    if struct.unpack(">II", head[16:24]) != ARTBOARD[2:]:
        raise ValueError("PNG header must report 1600 x 1000 pixels for this sample.")
    return "PNG: 1600 x 1000 pixels in the IHDR header"


def check_pdf(path):
    pdf = PdfReader(path)
    if len(pdf.pages) != 1:
        raise ValueError("PDF must contain exactly one page for this sample.")
    page = pdf.pages[0]
    if tuple(page.mediabox) != ARTBOARD or tuple(page.cropbox) != ARTBOARD or page.rotation:
        raise ValueError("PDF must be unrotated with matching 1600 x 1000 pt media and crop boxes.")
    text = " ".join(page.extract_text().split())
    missing = [label for label in LABELS if label not in text]
    if missing:
        raise ValueError(f"PDF is missing extractable text for: {', '.join(missing)}.")
    return "PDF: one unrotated 1600 x 1000 pt page with matching crop/media boxes and 3 expected labels"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-dir", type=Path, default=SAMPLE_DIR, help="Directory containing the three sample exports.")
    args = parser.parse_args()
    try:
        for extension, check in (("svg", check_svg), ("png", check_png), ("pdf", check_pdf)):
            print(check(args.sample_dir / f"content-workflow.{extension}"))
    except (OSError, ET.ParseError, PyPdfError, ValueError) as error:
        parser.exit(1, f"Export check failed: {error}\n")


if __name__ == "__main__":
    main()
