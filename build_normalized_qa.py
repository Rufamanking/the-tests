# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "questions_full_ru.json"
OUT = ROOT / "Нормализованный тест с правильными ответами.docx"

ACCENT = RGBColor(31, 78, 121)
MUTED = RGBColor(100, 108, 116)
ANSWER = RGBColor(24, 92, 58)


QUESTION_REWRITES = {
    ("A", 144): "В каких случаях не требуется получение санитарно-эпидемиологического заключения и лицензии в сфере использования атомной энергии?",
    ("A", 178): "Какие общие требования предъявляются к упаковкам и транспортным упаковочным комплектам?",
    ("B", 34): "Какие обязанности по обеспечению радиационной безопасности установлены для организаций, осуществляющих деятельность с источниками ионизирующего излучения?",
    ("B", 61): "Каковы основные свойства радиоактивных излучений?",
    ("B", 106): "В каких случаях не требуется получение санитарно-эпидемиологического заключения и лицензии в сфере использования атомной энергии?",
    ("B", 134): "Какие методы и средства применяются для защиты от ионизирующего излучения?",
}


def clean_text(text):
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"санитарноэпидемиолог", "санитарно-эпидемиолог", text, flags=re.I)
    text = re.sub(r"\b1обеспечивать\b", "обеспечивать", text)
    text = re.sub(r"\bВ течении\b", "В течение", text)
    return text


def normalize_question(item):
    key = (item["scheme"], item["number"])
    text = QUESTION_REWRITES.get(key, clean_text(item["q_ru"]))
    if not text.endswith(("?", ":", ".", ";")):
        text += "?"
    return text


def normalize_answer(item):
    text = clean_text(item["answer_ru"])
    if (item["scheme"], item["number"]) == ("A", 178):
        text = re.sub(
            r"^5\)\s*Общие требования к упаковкам и транспортным упаковочным комплектам:\s*",
            "",
            text,
            flags=re.I,
        )
    return text


def set_cell_shading(paragraph, fill):
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Страница ")
    run.font.name = "Arial"
    run.font.size = Pt(8)
    run.font.color.rgb = MUTED
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)


def add_answer_paragraph(doc, answer):
    p = doc.add_paragraph(style="Answer")
    p.paragraph_format.keep_together = False
    label = p.add_run("Правильный ответ: ")
    label.bold = True
    label.font.color.rgb = ANSWER
    body = p.add_run(answer)
    body.font.color.rgb = RGBColor(35, 45, 40)
    set_cell_shading(p, "F1F7F3")
    return p


def build():
    items = json.loads(SRC.read_text(encoding="utf-8"))
    if len(items) != 326:
        raise ValueError(f"Ожидалось 326 вопросов, получено {len(items)}")

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.7)
    sec.bottom_margin = Cm(1.6)
    sec.left_margin = Cm(1.8)
    sec.right_margin = Cm(1.8)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.12

    title = styles["Title"]
    title.font.name = "Arial"
    title.font.size = Pt(22)
    title.font.bold = True
    title.font.color.rgb = ACCENT
    title.paragraph_format.space_after = Pt(8)

    h1 = styles["Heading 1"]
    h1.font.name = "Arial"
    h1.font.size = Pt(15)
    h1.font.bold = True
    h1.font.color.rgb = ACCENT
    h1.paragraph_format.space_before = Pt(14)
    h1.paragraph_format.space_after = Pt(7)
    h1.paragraph_format.keep_with_next = True

    q_style = styles.add_style("Question", WD_STYLE_TYPE.PARAGRAPH)
    q_style.font.name = "Arial"
    q_style.font.size = Pt(11)
    q_style.font.bold = True
    q_style.font.color.rgb = RGBColor(25, 35, 45)
    q_style.paragraph_format.space_before = Pt(8)
    q_style.paragraph_format.space_after = Pt(3)
    q_style.paragraph_format.line_spacing = 1.12
    q_style.paragraph_format.keep_with_next = True

    a_style = styles.add_style("Answer", WD_STYLE_TYPE.PARAGRAPH)
    a_style.font.name = "Arial"
    a_style.font.size = Pt(10)
    a_style.paragraph_format.left_indent = Cm(0.35)
    a_style.paragraph_format.right_indent = Cm(0.15)
    a_style.paragraph_format.space_before = Pt(0)
    a_style.paragraph_format.space_after = Pt(7)
    a_style.paragraph_format.line_spacing = 1.12

    meta_style = styles.add_style("SourceRef", WD_STYLE_TYPE.PARAGRAPH)
    meta_style.font.name = "Arial"
    meta_style.font.size = Pt(8)
    meta_style.font.color.rgb = MUTED
    meta_style.paragraph_format.space_after = Pt(2)
    meta_style.paragraph_format.keep_with_next = True

    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Нормализованный тест\nс правильными ответами")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Радиационная и ядерная безопасность")
    r.font.name = "Arial"
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(55, 65, 75)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("326 вопросов: блок A — 179, блок B — 147")
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = MUTED

    note = doc.add_paragraph()
    note.paragraph_format.space_before = Pt(10)
    note.paragraph_format.space_after = Pt(10)
    note.paragraph_format.left_indent = Cm(0.5)
    note.paragraph_format.right_indent = Cm(0.5)
    note.add_run(
        "Примечание. Нумерация приведена к единому сквозному порядку. "
        "В квадратных скобках сохранен номер из исходного блока. "
        "Глоссарий и повторные незавершенные подборки после основного теста не включены."
    )
    set_cell_shading(note, "F2F4F7")

    for global_no, item in enumerate(items, 1):
        if item["scheme"] == "B" and item["number"] == 1:
            doc.add_page_break()
            doc.add_heading("Блок B", level=1)
        elif item["scheme"] == "A" and item["number"] == 1:
            doc.add_heading("Блок A", level=1)

        ref = doc.add_paragraph(style="SourceRef")
        ref.add_run(f"Источник: {item['scheme']}{item['number']}")

        q = doc.add_paragraph(style="Question")
        q.add_run(f"{global_no}. {normalize_question(item)}")

        add_answer_paragraph(doc, normalize_answer(item))

    footer = doc.sections[0].footer.paragraphs[0]
    add_page_number(footer)

    props = doc.core_properties
    props.title = "Нормализованный тест с правильными ответами"
    props.subject = "Радиационная и ядерная безопасность"
    props.author = "Codex"

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
