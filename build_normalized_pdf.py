# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from build_normalized_qa import normalize_answer, normalize_question


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "questions_full_ru.json"
OUT = ROOT / "Нормализованный тест с правильными ответами.pdf"

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))

styles = getSampleStyleSheet()
TITLE = ParagraphStyle(
    "TitleRU",
    fontName="Arial-Bold",
    fontSize=21,
    leading=25,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#1F4E79"),
    spaceAfter=7 * mm,
)
SUBTITLE = ParagraphStyle(
    "SubtitleRU",
    fontName="Arial",
    fontSize=12,
    leading=15,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#46515C"),
    spaceAfter=2 * mm,
)
META = ParagraphStyle(
    "MetaRU",
    fontName="Arial",
    fontSize=8,
    leading=10,
    textColor=colors.HexColor("#6B737B"),
    spaceBefore=3 * mm,
    spaceAfter=1 * mm,
)
HEADING = ParagraphStyle(
    "HeadingRU",
    fontName="Arial-Bold",
    fontSize=15,
    leading=18,
    textColor=colors.HexColor("#1F4E79"),
    spaceBefore=4 * mm,
    spaceAfter=4 * mm,
)
QUESTION = ParagraphStyle(
    "QuestionRU",
    fontName="Arial-Bold",
    fontSize=10.5,
    leading=13.5,
    textColor=colors.HexColor("#19232D"),
    spaceAfter=2 * mm,
)
ANSWER = ParagraphStyle(
    "AnswerRU",
    fontName="Arial",
    fontSize=9.7,
    leading=12.5,
    leftIndent=4 * mm,
    rightIndent=2 * mm,
    borderColor=colors.HexColor("#D8E8DE"),
    borderWidth=0.5,
    borderPadding=(2.5 * mm, 2.5 * mm, 2.5 * mm, 2.5 * mm),
    backColor=colors.HexColor("#F1F7F3"),
    textColor=colors.HexColor("#26352C"),
    spaceAfter=4 * mm,
    splitLongWords=False,
)
NOTE = ParagraphStyle(
    "NoteRU",
    fontName="Arial",
    fontSize=9.5,
    leading=13,
    leftIndent=5 * mm,
    rightIndent=5 * mm,
    borderColor=colors.HexColor("#D9DEE3"),
    borderWidth=0.5,
    borderPadding=4 * mm,
    backColor=colors.HexColor("#F3F5F7"),
    spaceBefore=5 * mm,
)


def rich_answer(text):
    text = escape(text)
    text = re.sub(r"\s+(?=(?:1[0-9]|[1-9])\)\s)", "<br/>", text)
    return text


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D9DEE3"))
    canvas.setLineWidth(0.4)
    canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#6B737B"))
    canvas.drawRightString(A4[0] - 18 * mm, 8.5 * mm, f"Страница {doc.page}")
    canvas.restoreState()


def build():
    items = json.loads(SRC.read_text(encoding="utf-8"))
    if len(items) != 326:
        raise ValueError(f"Ожидалось 326 вопросов, получено {len(items)}")

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=17 * mm,
        title="Нормализованный тест с правильными ответами",
        author="Codex",
        subject="Радиационная и ядерная безопасность",
        pageCompression=1,
    )

    flow = [
        Spacer(1, 22 * mm),
        Paragraph("Нормализованный тест<br/>с правильными ответами", TITLE),
        Paragraph("Радиационная и ядерная безопасность", SUBTITLE),
        Paragraph("326 вопросов: блок A — 179, блок B — 147", SUBTITLE),
        Paragraph(
            "Примечание. Нумерация приведена к единому сквозному порядку. "
            "В квадратных скобках сохранен номер из исходного блока. "
            "Глоссарий и повторные незавершенные подборки после основного теста "
            "не включены.",
            NOTE,
        ),
        PageBreak(),
    ]

    for global_no, item in enumerate(items, 1):
        if item["scheme"] == "A" and item["number"] == 1:
            flow.append(Paragraph("Блок A", HEADING))
        if item["scheme"] == "B" and item["number"] == 1:
            flow.extend([PageBreak(), Paragraph("Блок B", HEADING)])

        ref = Paragraph(f"Источник: {item['scheme']}{item['number']}", META)
        q = Paragraph(
            f"{global_no}. {escape(normalize_question(item))}",
            QUESTION,
        )
        a = Paragraph(
            f"<b><font color='#185C3A'>Правильный ответ:</font></b> "
            f"{rich_answer(normalize_answer(item))}",
            ANSWER,
        )

        if len(normalize_answer(item)) < 900:
            flow.append(KeepTogether([ref, q, a]))
        else:
            flow.extend([ref, q, a])

    doc.build(flow, onFirstPage=footer, onLaterPages=footer)
    print(OUT)


if __name__ == "__main__":
    build()
