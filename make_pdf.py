# -*- coding: utf-8 -*-
"""
Генерация печатных PDF теста (казахский) из questions_full_kk.json:
  • the-test.pdf       — вопросы с вариантами (без отметки правильного);
  • the-test-answers.pdf — те же вопросы с выделенным правильным ответом + пояснение.
Шрифт Arial (кириллица + казахские буквы).
"""
import json, sys, io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                PageBreak, Table, TableStyle)
from xml.sax.saxutils import escape

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))

QS = json.load(open("questions.json", encoding="utf-8"))
LETTERS = ["A", "B", "C", "D"]

styles = getSampleStyleSheet()
title = ParagraphStyle("t", fontName="Arial-Bold", fontSize=18, leading=22,
                       spaceAfter=6, alignment=1)
sub = ParagraphStyle("s", fontName="Arial", fontSize=11, leading=14,
                     textColor=colors.HexColor("#444"), alignment=1, spaceAfter=2)
qstyle = ParagraphStyle("q", fontName="Arial-Bold", fontSize=10.5, leading=14,
                        spaceBefore=8, spaceAfter=3)
ostyle = ParagraphStyle("o", fontName="Arial", fontSize=10, leading=13, leftIndent=14)
ostyle_ok = ParagraphStyle("ok", fontName="Arial-Bold", fontSize=10, leading=13,
                           leftIndent=14, textColor=colors.HexColor("#16782f"))
tagstyle = ParagraphStyle("tag", fontName="Arial", fontSize=7.5, leading=10,
                          textColor=colors.HexColor("#888"), spaceAfter=2)
expl = ParagraphStyle("e", fontName="Arial", fontSize=8.5, leading=11,
                      leftIndent=14, textColor=colors.HexColor("#555"), spaceAfter=4)


def build(with_answers):
    fname = "the-test-answers.pdf" if with_answers else "the-test.pdf"
    doc = SimpleDocTemplate(fname, pagesize=A4,
                            leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm,
                            title="Радиациялық қауіпсіздік тесті")
    fl = []
    fl.append(Paragraph("Радиациялық және ядролық қауіпсіздік", title))
    fl.append(Paragraph("Тест · 326 сұрақ" + ("  ·  ЖАУАП КІЛТІ" if with_answers else ""), sub))
    fl.append(Paragraph("Блок A: 1–179 · Блок B: 1–147", sub))
    fl.append(Spacer(1, 8))

    for i, q in enumerate(QS, 1):
        head = "%d. [%s%d] %s" % (i, q["scheme"], q["number"], escape(q["q"]))
        fl.append(Paragraph(head, qstyle))
        fl.append(Paragraph(" · ".join(escape(t) for t in q["tags"]), tagstyle))
        for j, o in enumerate(q["options"]):
            letter = LETTERS[j]
            txt = "%s) %s" % (letter, escape(o["text"]))
            if with_answers and o["correct"]:
                fl.append(Paragraph("✔ " + txt, ostyle_ok))
            else:
                fl.append(Paragraph(txt, ostyle))
        if with_answers:
            corr = next(LETTERS[j] for j, o in enumerate(q["options"]) if o["correct"])
            fl.append(Paragraph("Дұрыс жауап: <b>%s</b>" % corr, expl))
    doc.build(fl)
    return fname


def main():
    f1 = build(False)
    f2 = build(True)
    print("Создано:", f1, "и", f2, "| вопросов:", len(QS))


if __name__ == "__main__":
    main()
