#!/usr/bin/env python3
"""Write report/reference.docx, the Word template the conversion styles from.

Without --reference-doc, pandoc styles the report from its own built-in
template, which sets the body to 12 pt, leaves the page margins to whatever
the reader's Word or LibreOffice defaults to, and gives table text the same
size as the body. Readability is a graded item, so none of that is left to a
default (attempt_log.md row 102).

What this file fixes, and why each value:

  Normal            11 pt, line spacing 1.15   the body size the brief wants
  Compact           10 pt                      table cells and tight lists
  Caption           10 pt                      figure and table captions
  page size         A4, 21.0 x 29.7 cm         the standard here
  page margins      2.5 cm on all four sides

2.5 cm and not less. 2.3 cm was tried, because it took the written
cross-model report from 21 pages to 20, and it was reverted: readability
is a graded item and the pages were found elsewhere, in a table that was
not required content (attempt_log.md row 103).
  heading sizes     16 / 13 / 11.5 pt          a visible hierarchy at 11 pt

A4 and not Letter. pandoc's default template is Letter, 21.6 x 27.9 cm, and
the same report converted on the project owner's machine came to one page
less on A4: A4 is 1.8 cm taller, which is four or five lines of body text a
page (attempt_log.md row 108).

The starting point is pandoc's own default reference.docx, so every style
pandoc writes into the document exists with the name pandoc expects; this
script changes sizes, spacing and margins and nothing else.

reference.docx is committed, so converting the report needs pandoc alone.
Running this script again needs python-docx as well.

Usage: python3 report/build_reference_docx.py [--overwrite]
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "reference.docx")

BODY_PT = 11.0
SMALL_PT = 10.0
LINE_SPACING = 1.15
# A4, the submission standard here. pandoc's template is Letter.
PAGE_W_CM = 21.0
PAGE_H_CM = 29.7
MARGIN_CM = 2.5
HEADINGS = {"Heading1": 16.0, "Heading2": 13.0, "Heading3": 11.5}


def by_id(doc, style_id):
    """The style with this w:styleId.

    Looking a heading up by name raises KeyError against pandoc's template,
    because python-docx translates the built-in heading names and the two
    spellings no longer meet. The styleId is what pandoc writes into the
    document, so it is the stable key.
    """
    from docx.oxml.ns import qn
    for st in doc.styles:
        if st.element.get(qn("w:styleId")) == style_id:
            return st
    raise KeyError(f"no style with id {style_id} in pandoc's template")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()
    if os.path.exists(OUT) and not args.overwrite:
        print(f"{os.path.relpath(OUT)} exists; pass --overwrite to rebuild")
        return 1
    try:
        from docx import Document
        from docx.shared import Cm, Pt
    except ImportError:
        print("python-docx is needed to rebuild the template "
              "(pip install python-docx). The committed reference.docx is "
              "all the conversion itself needs.")
        return 1
    if not shutil.which("pandoc"):
        print("pandoc not found; its default reference.docx is the starting "
              "point for this file")
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        base = os.path.join(tmp, "default.docx")
        with open(base, "wb") as fh:
            subprocess.run(["pandoc", "--print-default-data-file",
                            "reference.docx"], stdout=fh, check=True)
        doc = Document(base)

        normal = doc.styles["Normal"]
        normal.font.size = Pt(BODY_PT)
        normal.paragraph_format.line_spacing = LINE_SPACING

        # Cell text and tight lists. pandoc puts every table cell paragraph in
        # Compact, so this is the one place table text can be set.
        for style_id in ("Compact", "Caption"):
            st = by_id(doc, style_id)
            st.font.size = Pt(SMALL_PT)
            st.paragraph_format.line_spacing = 1.0
        # ImageCaption and TableCaption are based on Caption and inherit the
        # size, but say it outright: a reader opening the template should not
        # have to follow a chain of basedOn to see what a caption is set to.
        for style_id in ("ImageCaption", "TableCaption"):
            by_id(doc, style_id).font.size = Pt(SMALL_PT)

        for style_id, size in HEADINGS.items():
            by_id(doc, style_id).font.size = Pt(size)

        for section in doc.sections:
            section.page_width = Cm(PAGE_W_CM)
            section.page_height = Cm(PAGE_H_CM)
            section.top_margin = Cm(MARGIN_CM)
            section.bottom_margin = Cm(MARGIN_CM)
            section.left_margin = Cm(MARGIN_CM)
            section.right_margin = Cm(MARGIN_CM)

        doc.save(OUT)

    print(f"wrote {os.path.relpath(OUT)}")
    print(f"  Normal {BODY_PT} pt, line spacing {LINE_SPACING}")
    print(f"  Compact (table cells) and captions {SMALL_PT} pt")
    print(f"  page {PAGE_W_CM} x {PAGE_H_CM} cm (A4)")
    print(f"  margins {MARGIN_CM} cm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
