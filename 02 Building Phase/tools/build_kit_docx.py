"""
Build the KIT-format DOCX from the v2 draft.

Format inherited from docs/PAPER_LUCONG_V1.1_KIT.docx:
  Letter 8.5x11, 1-inch margins, Times New Roman 12, 1.5 spacing,
  title 18 bold, headings 13.5 bold, table cells 9.5, captions 9 italic.
  Header and footer (with page fields) are kept from the template.

Run:  python tools/build_kit_docx.py
Writes: docs/PAPER_LUCONG_V2_KIT.docx
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "docs" / "PAPER_LUCONG_V1.1_KIT.docx"
SRC = ROOT / "docs" / "drafts" / "2026-11-29-paper-v2-draft.md"
OUT = ROOT / "docs" / "PAPER_LUCONG_V2_KIT.docx"
FIG = ROOT / "docs" / "figures"

FONT = "Times New Roman"

TITLE = (
    "Eighty Times the Limit: A One-Kilometre Protocol for Diagnosing "
    "and Reducing Fecal Loading in Philippine Rivers"
)

REFERENCES = [
    "Department of Environment and Natural Resources. (2016). *DAO 2016-08: "
    "Water quality guidelines and general effluent standards of 2016*. DENR.",
    "Environmental Management Bureau Region III. (2024). *Regional state of the "
    "brown environment report 2022*. "
    "https://r3.emb.gov.ph/wp-content/uploads/2024/01/RSOBER-2022.pdf",
    "Municipal Government of Concepcion. (2024). *Citizen's charter 2024*. "
    "https://concepciontarlac.org/wp-content/uploads/2025/03/LGU-Concepcion-Tarlac_CC_03272024.pdf",
    "Municipality of Bamban. (2026a). *Bamban comprehensive land use plan "
    "2022-2031, Volume 3: Sectoral studies*. "
    "https://elgu-bamban-tarlac-news.e.gov.ph/CLUP",
    "OpenStreetMap contributors. (2026). *OpenStreetMap* [Data set]. "
    "https://www.openstreetmap.org",
    "PhilAtlas. (2026). *Alfonso, Concepcion, Tarlac* and *Santiago, "
    "Concepcion, Tarlac*. "
    "https://www.philatlas.com/luzon/r03/tarlac/concepcion.html",
    "Presidential Decree No. 856. (1975). *Code on Sanitation of the "
    "Philippines*. Office of the President.",
    "Republic Act No. 7160. (1991). *Local Government Code of 1991*. Congress "
    "of the Philippines.",
    "Republic Act No. 9003. (2001). *Ecological Solid Waste Management Act of "
    "2001*. Congress of the Philippines.",
    "Republic Act No. 9275. (2004). *Philippine Clean Water Act of 2004*. "
    "Congress of the Philippines.",
    "Tarlac Weekender. (2017, September 3). *Prov'l vs town dads brewing in "
    "Tarlac over 'nuisance' piggery farm*. "
    "https://www.tarlacweekender.com/provl-vs-town-dads-brewing-in-tarlac-over-nuisance-piggery-farm/",
]

FIGURES = {
    "site": (
        FIG / "fig1_lucong_site_map_trim.png",
        "Figure 1. The monitored 1-km reach from Santiago Bridge, and the "
        "1.52-km bridge-to-bridge reach to Alfonso Bridge. Base map: "
        "OpenStreetMap contributors (ODbL); reach measured in Google Earth.",
        5.0,
    ),
    "share": (
        FIG / "fig3_source_share.png",
        "Figure 2. Station fecal coliform against the source's share of the "
        "load, at four capture rates. The DAO 2016-08 Class C limit lies below "
        "every curve: removing this source alone cannot reach compliance.",
        5.2,
    ),
}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def set_run_font(run, size: float | None = None, bold: bool | None = None,
                 italic: bool | None = None) -> None:
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_markup_runs(paragraph, text: str, size: float = 12.0,
                    base_bold: bool = False) -> None:
    """Add runs, honouring **bold** and *italic* spans; backticks are dropped."""
    text = text.replace("`", "")
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
    for token in tokens:
        if not token:
            continue
        if token.startswith("**") and token.endswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size, bold=True)
        elif token.startswith("*") and token.endswith("*"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size, bold=base_bold, italic=True)
        else:
            run = paragraph.add_run(token)
            set_run_font(run, size, bold=base_bold)


def para(doc, text: str = "", *, size: float = 12.0, bold: bool = False,
         italic: bool = False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before: float = 0, after: float = 6, keep_next: bool = False,
         line: float = 1.5):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep_next
    if text:
        text = text.replace("`", "")
        if "**" in text or "*" in text:
            add_markup_runs(p, text, size, bold)
        else:
            run = p.add_run(text)
            set_run_font(run, size, bold=bold, italic=italic)
    return p


def heading(doc, text: str, break_before: bool = False) -> None:
    p = para(doc, text, size=13.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
             before=14, after=6, keep_next=True)
    if break_before:
        p.paragraph_format.page_break_before = True


def caption(doc, text: str) -> None:
    para(doc, text, size=9.0, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER,
         before=2, after=10, line=1.0)


def equation(doc) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.5
    pieces = [("C", False), ("end", True), (" = ", False), ("C", False),
              ("0", True), (" (1 \u2212 ", False), ("s", False), ("\u00b7", False),
              ("c", False), (")", False)]
    for text, sub in pieces:
        run = p.add_run(text)
        set_run_font(run, 12.0)
        run.italic = True
        if sub:
            run.font.subscript = True


def add_table(doc, rows: list[list[str]]) -> None:
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for i, row in enumerate(rows):
        # keep every row on one page
        tr = table.rows[i]._tr
        trPr = tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for j, cell_text in enumerate(row):
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = i < len(rows) - 1
            run = p.add_run(cell_text.replace("**", "").replace("`", ""))
            set_run_font(run, 9.5, bold=(i == 0))
    # a little air after the table
    para(doc, "", after=2, line=1.0)


def add_figure(doc, key: str) -> None:
    path, cap, width = FIGURES[key]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(width))
    caption(doc, cap)


def page_break(doc) -> None:
    doc.add_page_break()


# --------------------------------------------------------------------------
# markdown parsing
# --------------------------------------------------------------------------

def read_blocks() -> list[tuple[str, object]]:
    text = SRC.read_text(encoding="utf-8")
    body = text.split("## Abstract", 1)[1]
    body = body.split("## Working notes", 1)[0]
    body = "## Abstract" + body

    lines = body.splitlines()
    blocks: list[tuple[str, object]] = []
    buf: list[str] = []
    table: list[list[str]] = []

    def flush_para() -> None:
        nonlocal buf
        if buf:
            joined = " ".join(s.strip() for s in buf).strip()
            if joined:
                blocks.append(("p", joined))
            buf = []

    def flush_table() -> None:
        nonlocal table
        if table:
            blocks.append(("table", table))
            table = []

    for raw in lines:
        line = raw.rstrip()
        stripped = line.strip()

        if stripped.startswith("|"):
            flush_para()
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                continue
            table.append(cells)
            continue
        flush_table()

        if not stripped:
            flush_para()
            continue
        if stripped.startswith("**Word count"):
            flush_para()
            continue
        if stripped == "---":
            flush_para()
            continue
        if stripped.startswith("## "):
            flush_para()
            blocks.append(("h", stripped[3:].strip()))
            continue
        if stripped.startswith("### "):
            flush_para()
            blocks.append(("h3", stripped[4:].strip()))
            continue
        if stripped.startswith("$$"):
            flush_para()
            blocks.append(("eq", None))
            continue
        if stripped.startswith("!["):
            flush_para()
            blocks.append(("fig", None))
            continue
        if re.match(r"^\*\*Table \d+\.\*\*", stripped):
            flush_para()
            blocks.append(("caption", stripped))
            continue
        if stripped.startswith(("1. ", "2. ", "3. ", "4. ", "5. ")):
            flush_para()
            blocks.append(("list", stripped))
            continue
        buf.append(stripped)

    flush_table()
    flush_para()
    return blocks


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------

def clear_body(doc) -> None:
    body = doc.element.body
    for child in list(body):
        if child.tag == qn("w:sectPr"):
            continue
        body.remove(child)


def main() -> None:
    doc = Document(str(TEMPLATE))
    clear_body(doc)
    doc.sections[0].different_first_page_header_footer = True

    # --- title page -------------------------------------------------------
    para(doc, TITLE, size=18, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
         before=0, after=18, line=1.5)
    for line in (
        "[School name], San Nicolas Poblacion, Concepcion, Tarlac",
        "Team [Team number]: [Names of participants]",
        "Date submitted: [__ December 2026]",
        "Corresponding author: [Name, contact]",
    ):
        para(doc, line, align=WD_ALIGN_PARAGRAPH.LEFT, after=4)
    para(doc, "", after=6)

    # --- body -------------------------------------------------------------
    for kind, value in read_blocks():
        if kind == "h":
            title = str(value)
            heading(doc, title, break_before=title.startswith("5. Implications"))
            if title.startswith("1. Introduction"):
                add_figure(doc, "site")
        elif kind == "h3":
            para(doc, str(value), bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                 before=8, after=4, keep_next=True)
        elif kind == "p":
            text = str(value)
            p = para(doc, text)
            plain = re.sub(r"[*_`]", "", text).strip().lower()
            if plain.startswith("what this decides."):
                add_figure(doc, "share")
        elif kind == "list":
            text = str(value)
            p = para(doc, text, after=4)
            p.paragraph_format.left_indent = Inches(0.25)
        elif kind == "caption":
            text = str(value)
            m = re.match(r"^\*\*(Table \d+\.)\*\*\s*(.*)$", text)
            if m:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.keep_with_next = True
                r1 = p.add_run(m.group(1) + " ")
                set_run_font(r1, 9.0, bold=True)
                add_markup_runs(p, m.group(2), size=9.0)
        elif kind == "table":
            add_table(doc, value)  # type: ignore[arg-type]
        elif kind == "eq":
            equation(doc)

    # --- references -------------------------------------------------------
    heading(doc, "References", break_before=True)
    for ref in REFERENCES:
        p = para(doc, ref, align=WD_ALIGN_PARAGRAPH.LEFT, after=6)
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)

    # --- declaration ------------------------------------------------------
    heading(doc, "Declaration Form for Using Artificial Intelligence",
            break_before=True)
    para(
        doc,
        "Draft for team confirmation. If the organizers prescribe their own "
        "form, replace this page with it.",
        size=9, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, after=10, line=1.0,
    )
    para(
        doc,
        "Our team used AI tools in this entry. Every factual claim traces to a "
        "named public record, to the model script, or to our own field "
        "observation, and we can supply that trail on request. No field data "
        "was produced by an AI tool.",
    )
    para(doc, "What AI was used for", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
         before=8, after=4)
    add_table(doc, [
        ["Task", "Tool", "Output", "Human check"],
        ["Locating public documents", "[tool]", "Candidate sources",
         "Team read each cited original"],
        ["Reading statutes", "[tool]", "Section numbers and quoted clauses",
         "Team re-read each clause"],
        ["Calculations", "[tool]", "Load balance; threshold tables",
         "Team re-ran the scripts"],
        ["Code", "[tool]", "sim/lucong_model.py; sim/source_share_curve.py",
         "Team reproduced the outputs"],
        ["Drafting and figures", "[tool]", "Section drafts; Figure 2",
         "Team revised, cut and checked axes"],
    ])
    para(doc, "What AI did not do", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
         before=8, after=4)
    para(
        doc,
        "It did not measure anything, choose the site or the budget, verify a "
        "source on our behalf, or sign this form. Responsibility for the entry "
        "is ours.",
    )
    para(doc, "Team confirmation", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
         before=8, after=4)
    add_table(doc, [
        ["Name", "Role", "Signature"],
        ["", "", ""],
        ["", "", ""],
        ["", "", ""],
    ])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
