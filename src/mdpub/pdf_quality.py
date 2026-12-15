
"""Check structural and text properties of a rendered document PDF."""

from __future__ import annotations

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError
from pypdf.generic import TextStringObject

from .engine import executable, run

NS = {"h": "http://www.w3.org/1999/xhtml"}


def inspect(path: Path) -> dict:
    reader = PdfReader(path)
    if not reader.pages:
        raise ValueError("PDF 没有页面。")
    xml = ET.fromstring(run([executable("pdftotext"), "-enc", "UTF-8", "-bbox-layout", str(path), "-"]))
    pages = xml.findall(".//h:page", NS)
    if len(pages) != len(reader.pages):
        raise ValueError("文本提取与 PDF 的页数不同。")
    fonts = run([executable("pdffonts"), str(path)]).splitlines()[2:]
    for font in fonts:
        if font.split()[-5] != "yes" or font.split()[-3] != "yes":
            raise ValueError(f"字体缺少嵌入或 Unicode 映射。\n{font}")
    facts = {"pages": len(pages), "fonts": sorted({f.split()[0].rsplit("+", 1)[-1] for f in fonts}),
             "text_free_pages": [], "internal_links": [], "external_links": [],
             "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    named_destinations = reader.named_destinations
    names_by_bytes = {}
    for name, destination in named_destinations.items():
        if isinstance(name, TextStringObject):
            # The PDF name tree and the annotation may decode identical bytes differently.
            names_by_bytes[name.original_bytes] = destination
        elif isinstance(name, bytes):
            names_by_bytes[name] = destination
    for index, (page, bbox) in enumerate(zip(reader.pages, pages), 1):
        width, height = (float(bbox.attrib[key]) for key in ("width", "height"))
        words = bbox.findall(".//h:word", NS)
        if not words:
            facts["text_free_pages"].append(index)
        for word in words:
            x0, y0, x1, y1 = (float(word.attrib[key]) for key in ("xMin", "yMin", "xMax", "yMax"))
            if x0 < -1 or y0 < -1 or x1 > width + 1 or y1 > height + 1:
                raise ValueError(f"第 {index} 页文字越出页面。\n{word.text}")
            if "\ufffd" in (word.text or ""):
                raise ValueError(f"第 {index} 页出现替换字符。")
        for ref in page.get("/Annots", []):
            annotation = ref.get_object()
            if annotation.get("/Subtype") != "/Link":
                continue
            rect = [float(value) for value in annotation["/Rect"]]
            if (min(rect[::2]) < float(page.mediabox.left) - 1
                    or max(rect[::2]) > float(page.mediabox.right) + 1
                    or min(rect[1::2]) < float(page.mediabox.bottom) - 1
                    or max(rect[1::2]) > float(page.mediabox.top) + 1):
                raise ValueError(f"第 {index} 页链接区域越出页面。")
            action = annotation.get("/A", {})
            target = annotation.get("/Dest", action.get("/D"))
            if target is not None:
                if isinstance(target, (str, bytes)):
                    if isinstance(target, bytes):
                        named = names_by_bytes.get(bytes(target))
                        if named is None:
                            named = named_destinations.get(target.decode("utf-8", errors="replace"))
                    else:
                        named = named_destinations.get(target)
                    destination = reader.get_destination_page_number(named) if named is not None else -1
                elif not target:
                    destination = -1
                elif isinstance(target[0], int):
                    destination = int(target[0])
                else:
                    destination = reader.get_page_number(target[0].get_object())
                if not 0 <= destination < len(pages):
                    raise ValueError(f"第 {index} 页内部链接目标无效。")
                facts["internal_links"].append({"from_page": index, "to_page": destination + 1})
            elif action.get("/S") == "/URI":
                facts["external_links"].append(str(action["/URI"]))
    facts["external_links"] = sorted(set(facts["external_links"]))
    return facts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.pdf), ensure_ascii=False, indent=2))
    except (OSError, ValueError, PdfReadError, ET.ParseError) as error:
        parser.exit(1, f"pdf-quality: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
