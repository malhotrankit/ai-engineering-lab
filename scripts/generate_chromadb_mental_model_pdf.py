#!/usr/bin/env python3
"""Generate the Course 3 ChromaDB mental-model PDF from its Markdown source."""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    Flowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    XPreformatted,
)


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "coursera_notes/course_3_chromadb_crystal_clear_mental_model.md"
DEFAULT_OUTPUT = ROOT / "output/pdf/course_3_chromadb_crystal_clear_mental_model.pdf"

NAVY = colors.HexColor("#102A43")
INK = colors.HexColor("#243B53")
MUTED = colors.HexColor("#627D98")
TEAL = colors.HexColor("#0E9384")
TEAL_LIGHT = colors.HexColor("#E6FFFA")
BLUE = colors.HexColor("#2F80ED")
BLUE_LIGHT = colors.HexColor("#EAF2FF")
CORAL = colors.HexColor("#E85D5D")
CORAL_LIGHT = colors.HexColor("#FFF0F0")
GOLD = colors.HexColor("#E6A700")
GOLD_LIGHT = colors.HexColor("#FFF8DB")
GREEN = colors.HexColor("#2F855A")
GREEN_LIGHT = colors.HexColor("#E8F8EF")
LINE = colors.HexColor("#D9E2EC")
PAPER = colors.HexColor("#F8FAFC")
WHITE = colors.white

PAGE_WIDTH, PAGE_HEIGHT = A4
LEFT = 18 * mm
RIGHT = 18 * mm
TOP = 19 * mm
BOTTOM = 17 * mm
CONTENT_WIDTH = PAGE_WIDTH - LEFT - RIGHT


def _inline(text: str) -> str:
    """Convert the small Markdown subset used here to ReportLab markup."""
    token_re = re.compile(r"(`[^`]+`|\*\*[^*]+\*\*|\[[^]]+\]\([^)]+\))")
    parts: list[str] = []
    cursor = 0
    for match in token_re.finditer(text):
        parts.append(html.escape(text[cursor : match.start()]))
        token = match.group(0)
        if token.startswith("`"):
            parts.append(
                f'<font name="Courier" color="{NAVY.hexval()}">{html.escape(token[1:-1])}</font>'
            )
        elif token.startswith("**"):
            parts.append(f"<b>{html.escape(token[2:-2])}</b>")
        else:
            label, url = re.match(r"\[([^]]+)\]\(([^)]+)\)", token).groups()
            parts.append(
                f'<link href="{html.escape(url)}" color="{BLUE.hexval()}">{html.escape(label)}</link>'
            )
        cursor = match.end()
    parts.append(html.escape(text[cursor:]))
    return "".join(parts)


def _wrap_lines(text: str, max_width: float, font: str, size: float) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and stringWidth(candidate, font, size) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines or [""]


class Diagram(Flowable):
    HEIGHTS = {
        "PIPELINE": 73 * mm,
        "COLLECTION": 68 * mm,
        "INGESTION": 70 * mm,
        "QUERY_FUNNEL": 68 * mm,
        "FILTERS": 58 * mm,
        "DISTANCE_MAP": 65 * mm,
        "HNSW": 76 * mm,
        "LIFECYCLE": 58 * mm,
        "DIAGNOSIS": 80 * mm,
        "RAG": 62 * mm,
    }

    def __init__(self, kind: str):
        super().__init__()
        self.kind = kind
        self.height = self.HEIGHTS[kind]

    def wrap(self, avail_width: float, avail_height: float) -> tuple[float, float]:
        self.width = avail_width
        return avail_width, self.height

    def _diagram_frame(self, title: str) -> None:
        c = self.canv
        c.setFillColor(PAPER)
        c.setStrokeColor(LINE)
        c.roundRect(0, 0, self.width, self.height, 10, fill=1, stroke=1)
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(10, self.height - 17, title)

    def _box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        label: str,
        fill: colors.Color = WHITE,
        stroke: colors.Color = LINE,
        text_color: colors.Color = INK,
        size: float = 7.5,
        bold: bool = True,
    ) -> None:
        c = self.canv
        c.setFillColor(fill)
        c.setStrokeColor(stroke)
        c.setLineWidth(1)
        c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
        font = "Helvetica-Bold" if bold else "Helvetica"
        c.setFont(font, size)
        c.setFillColor(text_color)
        lines = _wrap_lines(label, w - 10, font, size)
        leading = size + 2
        total = len(lines) * leading
        text_y = y + (h + total) / 2 - leading + 1
        for line in lines:
            c.drawCentredString(x + w / 2, text_y, line)
            text_y -= leading

    def _arrow(self, x1: float, y1: float, x2: float, y2: float, color=TEAL) -> None:
        c = self.canv
        c.setStrokeColor(color)
        c.setFillColor(color)
        c.setLineWidth(1.5)
        c.line(x1, y1, x2, y2)
        import math

        angle = math.atan2(y2 - y1, x2 - x1)
        length = 5
        for offset in (2.55, -2.55):
            c.line(
                x2,
                y2,
                x2 + length * math.cos(angle + offset),
                y2 + length * math.sin(angle + offset),
            )

    def draw(self) -> None:
        getattr(self, f"_draw_{self.kind.lower()}")()

    def _draw_pipeline(self) -> None:
        self._diagram_frame("The end-to-end Chroma mental model")
        w = self.width
        box_w = (w - 70) / 5
        y1 = self.height - 78
        labels = [
            "Raw content",
            "Chunks + metadata",
            "Embedding model",
            "Chroma collection",
            "Vector index",
        ]
        fills = [BLUE_LIGHT, BLUE_LIGHT, GOLD_LIGHT, TEAL_LIGHT, TEAL_LIGHT]
        for i, (label, fill) in enumerate(zip(labels, fills)):
            x = 10 + i * (box_w + 12)
            self._box(x, y1, box_w, 39, label, fill=fill)
            if i < len(labels) - 1:
                self._arrow(x + box_w, y1 + 19.5, x + box_w + 12, y1 + 19.5)
        self.canv.setFillColor(MUTED)
        self.canv.setFont("Helvetica-Bold", 7)
        self.canv.drawString(12, y1 + 47, "INGESTION: build the searchable map")

        query_w = (w - 58) / 4
        y2 = 38
        labels2 = [
            "User query",
            "Trusted filters",
            "Nearest candidates",
            "RAG application",
        ]
        fills2 = [CORAL_LIGHT, GOLD_LIGHT, TEAL_LIGHT, BLUE_LIGHT]
        for i, (label, fill) in enumerate(zip(labels2, fills2)):
            x = 10 + i * (query_w + 12)
            self._box(x, y2, query_w, 39, label, fill=fill)
            if i < len(labels2) - 1:
                self._arrow(x + query_w, y2 + 19.5, x + query_w + 12, y2 + 19.5)
        self.canv.setFillColor(MUTED)
        self.canv.setFont("Helvetica-Bold", 7)
        self.canv.drawString(
            12, y2 + 47, "RETRIEVAL: search the map and return candidates"
        )

    def _draw_collection(self) -> None:
        self._diagram_frame("A collection is storage + configuration + search index")
        c = self.canv
        outer_x, outer_y = 14, 18
        outer_w, outer_h = self.width - 28, self.height - 48
        c.setFillColor(WHITE)
        c.setStrokeColor(TEAL)
        c.setLineWidth(2)
        c.roundRect(outer_x, outer_y, outer_w, outer_h, 9, fill=1, stroke=1)
        c.setFillColor(TEAL)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(outer_x + 10, outer_y + outer_h - 16, "COLLECTION: reports")

        left_x = outer_x + 10
        card_w = outer_w * 0.54
        card_h = (outer_h - 48) / 2
        for idx, (rid, fill) in enumerate(
            (("report-2026-q2-p4", BLUE_LIGHT), ("report-2026-q2-p5", CORAL_LIGHT))
        ):
            y = outer_y + 12 + idx * (card_h + 8)
            self._box(
                left_x,
                y,
                card_w,
                card_h,
                f"ID: {rid}\nDocument + metadata + embedding",
                fill=fill,
                size=7.2,
            )

        right_x = left_x + card_w + 14
        right_w = outer_w - card_w - 34
        labels = [
            ("Embedding function\ntext -> vector", GOLD_LIGHT),
            ("Metric\ncosine / L2 / IP", GREEN_LIGHT),
            ("Index\nHNSW (single node)", TEAL_LIGHT),
        ]
        box_h = (outer_h - 48) / 3
        for idx, (label, fill) in enumerate(labels):
            y = outer_y + 12 + idx * (box_h + 4)
            self._box(
                right_x,
                y,
                right_w,
                box_h,
                label.replace("\n", " "),
                fill=fill,
                size=7.1,
            )

    def _draw_ingestion(self) -> None:
        self._diagram_frame("Two ingestion lanes reach the same collection")
        w = self.width
        lane_y = [self.height - 91, 38]
        titles = ["LANE A - Chroma embeds", "LANE B - Application embeds"]
        labels = [
            ["Document", "Collection embedding function", "Embedding", "Store + index"],
            ["Document", "Application embedding model", "Embedding", "Store + index"],
        ]
        fills = [
            [BLUE_LIGHT, GOLD_LIGHT, TEAL_LIGHT, GREEN_LIGHT],
            [BLUE_LIGHT, CORAL_LIGHT, TEAL_LIGHT, GREEN_LIGHT],
        ]
        for row, y in enumerate(lane_y):
            self.canv.setFillColor(MUTED)
            self.canv.setFont("Helvetica-Bold", 7)
            self.canv.drawString(12, y + 45, titles[row])
            box_w = (w - 64) / 4
            for i, label in enumerate(labels[row]):
                x = 10 + i * (box_w + 14)
                self._box(x, y, box_w, 34, label, fill=fills[row][i], size=7)
                if i < 3:
                    self._arrow(x + box_w, y + 17, x + box_w + 14, y + 17)

    def _draw_query_funnel(self) -> None:
        self._diagram_frame("Four inputs narrow and rank the answer space")
        w = self.width
        input_w = w * 0.33
        x = 12
        items = [
            ("Meaning: query_texts", BLUE_LIGHT),
            ("Facts: where", GOLD_LIGHT),
            ("Words: where_document", CORAL_LIGHT),
            ("Quantity: n_results", GREEN_LIGHT),
        ]
        y_positions = [
            self.height - 72,
            self.height - 113,
            self.height - 154,
            self.height - 195,
        ]
        for (label, fill), y in zip(items, y_positions):
            self._box(x, y, input_w, 30, label, fill=fill, size=7.3)
            self._arrow(x + input_w, y + 15, w * 0.50, self.height / 2 - 4)
        self._box(
            w * 0.50,
            self.height / 2 - 37,
            w * 0.20,
            66,
            "Eligible vector candidates",
            fill=TEAL_LIGHT,
            stroke=TEAL,
        )
        self._arrow(w * 0.70, self.height / 2 - 4, w * 0.75, self.height / 2 - 4)
        self._box(
            w * 0.75,
            self.height / 2 - 50,
            w * 0.22,
            92,
            "Ranked results\n1. nearest\n2. next\n3. next",
            fill=WHITE,
            stroke=BLUE,
            size=8,
        )

    def _draw_filters(self) -> None:
        self._diagram_frame("Filters decide eligibility; similarity ranks survivors")
        w = self.width
        y = self.height / 2 - 18
        self._box(12, y, w * 0.20, 55, "All records\n12 candidates", fill=BLUE_LIGHT)
        self._arrow(12 + w * 0.20, y + 28, w * 0.28, y + 28)
        self._box(
            w * 0.28,
            y,
            w * 0.20,
            55,
            "where\ncompany = Acme\n7 remain",
            fill=GOLD_LIGHT,
        )
        self._arrow(w * 0.48, y + 28, w * 0.56, y + 28)
        self._box(
            w * 0.56,
            y,
            w * 0.20,
            55,
            "where_document\ncontains guidance\n3 remain",
            fill=CORAL_LIGHT,
        )
        self._arrow(w * 0.76, y + 28, w * 0.82, y + 28)
        self._box(
            w * 0.82,
            y,
            w * 0.16,
            55,
            "Vector rank\nTop 2",
            fill=TEAL_LIGHT,
            stroke=TEAL,
        )
        self.canv.setFillColor(MUTED)
        self.canv.setFont("Helvetica", 7)
        self.canv.drawCentredString(
            w / 2,
            20,
            "Filters may reduce the search space, but they do not create semantic similarity.",
        )

    def _draw_distance_map(self) -> None:
        self._diagram_frame(
            "Embedding space: nearby points represent model-learned similarity"
        )
        c = self.canv
        w, h = self.width, self.height
        c.setStrokeColor(LINE)
        c.setLineWidth(0.6)
        for frac in (0.2, 0.4, 0.6, 0.8):
            c.line(w * frac, 24, w * frac, h - 30)
        for frac in (0.25, 0.5, 0.75):
            c.line(20, h * frac, w - 20, h * frac)
        points = [
            (w * 0.30, h * 0.56, "Query: liquidity risk", CORAL, 7),
            (w * 0.38, h * 0.64, "cash pressure", TEAL, 5),
            (w * 0.24, h * 0.43, "debt concern", TEAL, 5),
            (w * 0.68, h * 0.70, "new product launch", BLUE, 5),
            (w * 0.75, h * 0.35, "panda habitat", GOLD, 5),
        ]
        for x, y, label, color, radius in points:
            c.setFillColor(color)
            c.circle(x, y, radius, fill=1, stroke=0)
            c.setFillColor(INK)
            c.setFont("Helvetica", 7)
            c.drawString(x + radius + 3, y - 2, label)
        c.setStrokeColor(CORAL)
        c.setDash(3, 2)
        c.circle(w * 0.30, h * 0.56, 55, fill=0, stroke=1)
        c.setDash()
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 7)
        c.drawString(
            20,
            16,
            "The model draws this map. The metric supplies the ruler. Distance is not confidence.",
        )

    def _draw_hnsw(self) -> None:
        self._diagram_frame("HNSW: highways above, local streets below")
        c = self.canv
        w, h = self.width, self.height
        layers = [
            (h - 68, [0.18, 0.52, 0.84], "Layer 2 - sparse highways", CORAL),
            (h - 128, [0.11, 0.29, 0.52, 0.70, 0.90], "Layer 1 - regional roads", GOLD),
            (
                h - 194,
                [0.07, 0.17, 0.28, 0.39, 0.52, 0.63, 0.75, 0.86, 0.95],
                "Layer 0 - all vectors",
                TEAL,
            ),
        ]
        for y, xs, label, color in layers:
            c.setFillColor(MUTED)
            c.setFont("Helvetica-Bold", 7)
            c.drawString(12, y + 17, label)
            coords = []
            for frac in xs:
                x = w * frac
                coords.append((x, y))
            c.setStrokeColor(
                colors.Color(color.red, color.green, color.blue, alpha=0.65)
            )
            c.setLineWidth(1.2)
            for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
                c.line(x1, y1, x2, y2)
            for x, yy in coords:
                c.setFillColor(color)
                c.circle(x, yy, 5, fill=1, stroke=0)
        c.setStrokeColor(BLUE)
        c.setLineWidth(2.2)
        c.setDash(4, 2)
        path = [(w * 0.84, h - 68), (w * 0.70, h - 128), (w * 0.63, h - 194)]
        for start, end in zip(path, path[1:]):
            self._arrow(*start, *end, color=BLUE)
        c.setDash()

    def _draw_lifecycle(self) -> None:
        self._diagram_frame(
            "Index lifecycle: construction is occasional; search is repeated"
        )
        w, h = self.width, self.height
        y = h / 2 - 8
        stages = [
            ("Choose model\n+ metric", BLUE_LIGHT),
            ("Build graph\nef_construction\nmax_neighbors", GOLD_LIGHT),
            ("Add/update\nindex changed vectors", CORAL_LIGHT),
            ("Query x N\nembed + ef_search", TEAL_LIGHT),
        ]
        box_w = (w - 72) / 4
        for i, (label, fill) in enumerate(stages):
            x = 12 + i * (box_w + 16)
            self._box(x, y, box_w, 61, label.replace("\n", " "), fill=fill, size=7.2)
            if i < 3:
                self._arrow(x + box_w, y + 30, x + box_w + 16, y + 30)
        self.canv.setFillColor(MUTED)
        self.canv.setFont("Helvetica", 7)
        self.canv.drawString(
            13,
            17,
            "Re-evaluate after material changes; do not run an exact baseline for every user request.",
        )

    def _draw_diagnosis(self) -> None:
        self._diagram_frame("Bad result diagnosis: isolate the failing layer")
        w, h = self.width, self.height
        self._box(
            w * 0.33,
            h - 70,
            w * 0.34,
            34,
            "Surprising ANN result",
            fill=CORAL_LIGHT,
            stroke=CORAL,
        )
        self._arrow(w * 0.50, h - 70, w * 0.50, h - 94)
        self._box(
            w * 0.30,
            h - 128,
            w * 0.40,
            34,
            "Run exact search with the same inputs",
            fill=BLUE_LIGHT,
            stroke=BLUE,
            size=7,
        )
        self._arrow(w * 0.40, h - 128, w * 0.22, h - 158)
        self._arrow(w * 0.60, h - 128, w * 0.78, h - 158)
        self._box(
            w * 0.06,
            24,
            w * 0.32,
            46,
            "Exact is better: investigate ANN recall, ef_search, graph",
            fill=GOLD_LIGHT,
            stroke=GOLD,
            size=6.8,
        )
        self._box(
            w * 0.62,
            24,
            w * 0.32,
            46,
            "Exact is also poor: investigate model, chunks, query, labels",
            fill=TEAL_LIGHT,
            stroke=TEAL,
            size=6.8,
        )

    def _draw_rag(self) -> None:
        self._diagram_frame(
            "Chroma supplies candidate evidence inside a larger RAG system"
        )
        w = self.width
        y = self.height / 2 - 12
        labels = [
            ("User + trusted identity", BLUE_LIGHT),
            ("Embed + authorization filters", GOLD_LIGHT),
            ("Chroma candidates", TEAL_LIGHT),
            ("Rerank + context budget", CORAL_LIGHT),
            ("LLM answer + citations", GREEN_LIGHT),
        ]
        box_w = (w - 70) / 5
        for i, (label, fill) in enumerate(labels):
            x = 10 + i * (box_w + 12)
            self._box(x, y, box_w, 52, label, fill=fill, size=6.9)
            if i < 4:
                self._arrow(x + box_w, y + 26, x + box_w + 12, y + 26)
        self.canv.setFillColor(CORAL)
        self.canv.setFont("Helvetica-Bold", 7)
        self.canv.drawCentredString(
            w / 2,
            18,
            "Candidate evidence is not proof. Validate access, support, and answer behavior.",
        )


def _styles():
    base = getSampleStyleSheet()
    return {
        "body": ParagraphStyle(
            "Body",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.2,
            textColor=INK,
            spaceAfter=5,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=19,
            leading=23,
            textColor=NAVY,
            spaceAfter=9,
        ),
        "h3": ParagraphStyle(
            "H3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=12.2,
            leading=15,
            textColor=TEAL,
            spaceBefore=7,
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.9,
            leading=12.5,
            leftIndent=13,
            firstLineIndent=-8,
            textColor=INK,
            spaceAfter=3,
        ),
        "number": ParagraphStyle(
            "Number",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.9,
            leading=12.5,
            leftIndent=17,
            firstLineIndent=-12,
            textColor=INK,
            spaceAfter=3,
        ),
        "quote": ParagraphStyle(
            "Quote",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.2,
            leftIndent=10,
            rightIndent=8,
            textColor=NAVY,
        ),
        "code": ParagraphStyle(
            "Code",
            parent=base["Code"],
            fontName="Courier",
            fontSize=7.7,
            leading=10.2,
            leftIndent=8,
            rightIndent=8,
            borderColor=LINE,
            borderWidth=0.7,
            borderPadding=8,
            backColor=colors.HexColor("#F1F5F9"),
            textColor=NAVY,
            spaceBefore=4,
            spaceAfter=8,
        ),
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=31,
            leading=35,
            textColor=WHITE,
            alignment=TA_LEFT,
            spaceAfter=12,
        ),
        "cover_subtitle": ParagraphStyle(
            "CoverSubtitle",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=14,
            leading=19,
            textColor=colors.HexColor("#D9EAF7"),
            spaceAfter=16,
        ),
        "cover_note": ParagraphStyle(
            "CoverNote",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=13.2,
            textColor=INK,
            alignment=TA_LEFT,
        ),
        "table": ParagraphStyle(
            "TableText",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=10.4,
            textColor=INK,
        ),
        "table_head": ParagraphStyle(
            "TableHead",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=7.7,
            leading=9.7,
            textColor=WHITE,
            alignment=TA_LEFT,
        ),
    }


def _table(rows: list[list[str]], styles) -> Table:
    cols = len(rows[0])
    if rows[0][0] == "Setting" and cols == 4:
        widths = [CONTENT_WIDTH * fraction for fraction in (0.18, 0.22, 0.33, 0.27)]
    else:
        weights = []
        for col in range(cols):
            longest = max(len(re.sub(r"[`*]", "", row[col])) for row in rows)
            weights.append(max(10, min(longest, 42)))
        total = sum(weights)
        widths = [CONTENT_WIDTH * weight / total for weight in weights]
    data = []
    for row_index, row in enumerate(rows):
        style = styles["table_head"] if row_index == 0 else styles["table"]
        data.append([Paragraph(_inline(cell), style) for cell in row])
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("GRID", (0, 0), (-1, -1), 0.5, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
            ]
        )
    )
    return table


def _callout(text: str, styles) -> Table:
    body = Paragraph(_inline(text), styles["quote"])
    table = Table([[body]], colWidths=[CONTENT_WIDTH])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), TEAL_LIGHT),
                ("BOX", (0, 0), (-1, -1), 0.8, TEAL),
                ("LINEBEFORE", (0, 0), (0, -1), 4, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def _parse_markdown(source: Path):
    lines = source.read_text(encoding="utf-8").splitlines()
    title = lines[0][2:].strip()
    subtitle = lines[2].strip()
    delimiter = lines.index("---")
    description = " ".join(line.strip() for line in lines[4:delimiter] if line.strip())
    return title, subtitle, description, lines[delimiter + 1 :]


def _story(source: Path):
    styles = _styles()
    title, subtitle, description, lines = _parse_markdown(source)
    story = [
        Spacer(1, 32 * mm),
        Paragraph(html.escape(title), styles["cover_title"]),
        Paragraph(html.escape(subtitle), styles["cover_subtitle"]),
        Spacer(1, 51 * mm),
        Table(
            [[Paragraph(_inline(description), styles["cover_note"])]],
            colWidths=[CONTENT_WIDTH],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), WHITE),
                    ("BOX", (0, 0), (-1, -1), 0.8, LINE),
                    ("LEFTPADDING", (0, 0), (-1, -1), 12),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                    ("TOPPADDING", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ]
            ),
        ),
        Spacer(1, 8 * mm),
        _callout(
            "One sentence to remember: Chroma stores meaning coordinates, filters who may compete, and uses an index to find nearby candidates quickly.",
            styles,
        ),
    ]

    index = 0
    in_code = False
    code_lines: list[str] = []
    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        if stripped.startswith("```"):
            if in_code:
                story.append(XPreformatted("\n".join(code_lines), styles["code"]))
                code_lines = []
                in_code = False
            else:
                in_code = True
            index += 1
            continue
        if in_code:
            code_lines.append(raw)
            index += 1
            continue
        if not stripped:
            index += 1
            continue
        if stripped.startswith("## "):
            story.extend([PageBreak(), Paragraph(_inline(stripped[3:]), styles["h2"])])
            index += 1
            continue
        if stripped.startswith("### "):
            story.append(KeepTogether([Paragraph(_inline(stripped[4:]), styles["h3"])]))
            index += 1
            continue
        diagram_match = re.fullmatch(r"\[\[DIAGRAM:([A-Z_]+)\]\]", stripped)
        if diagram_match:
            story.extend(
                [Spacer(1, 2 * mm), Diagram(diagram_match.group(1)), Spacer(1, 3 * mm)]
            )
            index += 1
            continue
        if stripped.startswith("> "):
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith("> "):
                quote_lines.append(lines[index].strip()[2:])
                index += 1
            story.extend([_callout(" ".join(quote_lines), styles), Spacer(1, 3 * mm)])
            continue
        if stripped.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                cells = [
                    cell.strip() for cell in lines[index].strip().strip("|").split("|")
                ]
                if not all(re.fullmatch(r"-+", cell) for cell in cells):
                    rows.append(cells)
                index += 1
            story.extend([_table(rows, styles), Spacer(1, 3 * mm)])
            continue
        bullet = re.match(r"^- (.+)$", stripped)
        if bullet:
            story.append(Paragraph(f"- {_inline(bullet.group(1))}", styles["bullet"]))
            index += 1
            continue
        numbered = re.match(r"^(\d+)\. (.+)$", stripped)
        if numbered:
            story.append(
                Paragraph(
                    f"{numbered.group(1)}. {_inline(numbered.group(2))}",
                    styles["number"],
                )
            )
            index += 1
            continue
        paragraph_lines = [stripped]
        index += 1
        while index < len(lines):
            candidate = lines[index].strip()
            if (
                not candidate
                or candidate.startswith(
                    ("## ", "### ", "```", "> ", "|", "- ", "[[DIAGRAM:")
                )
                or re.match(r"^\d+\. ", candidate)
            ):
                break
            paragraph_lines.append(candidate)
            index += 1
        story.append(Paragraph(_inline(" ".join(paragraph_lines)), styles["body"]))
    return story


def _cover_page(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_HEIGHT - 118 * mm, PAGE_WIDTH, 118 * mm, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.circle(
        PAGE_WIDTH - 14 * mm, PAGE_HEIGHT - 20 * mm, 34 * mm, fill=1, stroke=0
    )
    canvas.setFillColor(BLUE)
    canvas.circle(
        PAGE_WIDTH - 42 * mm, PAGE_HEIGHT - 94 * mm, 15 * mm, fill=1, stroke=0
    )
    canvas.setFillColor(GOLD)
    canvas.circle(20 * mm, PAGE_HEIGHT - 108 * mm, 9 * mm, fill=1, stroke=0)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        LEFT, 10 * mm, "Course 3 revision artifact - generated 9 August 2026"
    )
    canvas.restoreState()


def _content_page(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, fill=1, stroke=0)
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(2)
    canvas.line(LEFT, PAGE_HEIGHT - 11 * mm, PAGE_WIDTH - RIGHT, PAGE_HEIGHT - 11 * mm)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica-Bold", 7.5)
    canvas.drawString(
        LEFT, PAGE_HEIGHT - 8.5 * mm, "CHROMADB - CRYSTAL-CLEAR MENTAL MODEL"
    )
    canvas.setFont("Helvetica", 7.5)
    canvas.drawRightString(PAGE_WIDTH - RIGHT, 9 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(LEFT, 13 * mm, PAGE_WIDTH - RIGHT, 13 * mm)
    canvas.restoreState()


def generate(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        leftMargin=LEFT,
        rightMargin=RIGHT,
        topMargin=TOP,
        bottomMargin=BOTTOM,
        title="ChromaDB: A Crystal-Clear Mental Model",
        author="AI Engineering Lab",
        subject="Course 3 ChromaDB architecture, filtering, similarity search, and HNSW",
    )
    doc.build(_story(source), onFirstPage=_cover_page, onLaterPages=_content_page)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    generate(args.source.resolve(), args.output.resolve())
    print(args.output.resolve())


if __name__ == "__main__":
    main()
