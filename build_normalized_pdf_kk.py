# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "questions.json"
OUT = ROOT / "Дұрыс жауаптары бар қалыпқа келтірілген тест.pdf"

pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "C:/Windows/Fonts/arialbd.ttf"))

QUESTION_REWRITES = {
    ("A", 63): (
        "Пайдаланудан шығарудың алдын ала жоспары объектінің өмірлік циклінің "
        "қай кезеңінде әзірленеді?"
    ),
    ("A", 143): (
        "Жабық гамма-сәулелену көзінен 0,1 м қашықтықтағы доза қуаты қандай "
        "мәннен аспаған кезде көз есепке алу мен бақылаудан босатылады?"
    ),
    ("A", 144): (
        "Қандай жағдайларда атом энергиясын пайдалану саласында "
        "санитариялық-эпидемиологиялық қорытынды мен лицензия алу талап етілмейді?"
    ),
    ("A", 178): (
        "Орамдар мен көліктік қаптама комплектілеріне қандай жалпы талаптар қойылады?"
    ),
    ("B", 34): (
        "Иондаушы сәулелену көздерімен қызметті жүзеге асыратын ұйымдарға "
        "радиациялық қауіпсіздікті қамтамасыз ету бойынша қандай міндеттер белгіленген?"
    ),
    ("B", 61): "Радиоактивті сәулеленудің негізгі қасиеттері қандай?",
    ("B", 106): (
        "Қандай жағдайларда атом энергиясын пайдалану саласында "
        "санитариялық-эпидемиологиялық қорытынды мен лицензия алу талап етілмейді?"
    ),
    ("B", 134): (
        "Иондаушы сәулеленуден қорғану үшін қандай әдістер мен құралдар қолданылады?"
    ),
}

ANSWER_REWRITES = {
    ("A", 173): (
        "Ядролық материалдарды тасымалдау кезінде физикалық қорғауды қамтамасыз ету "
        "үшін Ядролық материалды физикалық қорғау туралы конвенцияның талаптарын және "
        "Қазақстан Республикасы Энергетика министрінің 2016 жылғы 8 ақпандағы № 40 "
        "бұйрығымен бекітілген Ядролық материалдар мен ядролық қондырғыларды физикалық "
        "қорғау қағидаларын басшылыққа алу қажет."
    ),
    ("B", 61): (
        "Иондаушы сәулеленудің негізгі қасиеттері: 1) заттар арқылы өту қабілеті; "
        "2) ортаны иондау; 3) радиоактивті ыдырау кезінде жылу бөлу; "
        "4) фотоэмульсияға әсер ету; 5) люминесцентті заттардың жарқырауын тудыру; "
        "6) химиялық реакциялар мен молекулалардың ыдырауын тудыру қабілеті."
    ),
    ("B", 134): (
        "Иондаушы сәулеленуден қорғану үшін: 1) пайдаланылатын сәулелену көзінің "
        "белсенділігін азайту; 2) сәулелену көзінен қашықтықты ұлғайту; "
        "3) экрандар мен биологиялық қорғанышты қолдану; "
        "4) жеке қорғаныш құралдарын қолдану әдістері пайдаланылады."
    ),
}

styles = getSampleStyleSheet()
TITLE = ParagraphStyle(
    "TitleKK",
    fontName="Arial-Bold",
    fontSize=21,
    leading=25,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#1F4E79"),
    spaceAfter=7 * mm,
)
SUBTITLE = ParagraphStyle(
    "SubtitleKK",
    fontName="Arial",
    fontSize=12,
    leading=15,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#46515C"),
    spaceAfter=2 * mm,
)
META = ParagraphStyle(
    "MetaKK",
    fontName="Arial",
    fontSize=8,
    leading=10,
    textColor=colors.HexColor("#6B737B"),
    spaceBefore=3 * mm,
    spaceAfter=1 * mm,
)
HEADING = ParagraphStyle(
    "HeadingKK",
    fontName="Arial-Bold",
    fontSize=15,
    leading=18,
    textColor=colors.HexColor("#1F4E79"),
    spaceBefore=4 * mm,
    spaceAfter=4 * mm,
)
QUESTION = ParagraphStyle(
    "QuestionKK",
    fontName="Arial-Bold",
    fontSize=10.5,
    leading=13.5,
    textColor=colors.HexColor("#19232D"),
    spaceAfter=2 * mm,
)
ANSWER = ParagraphStyle(
    "AnswerKK",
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
    "NoteKK",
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


def clean_text(text):
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\b1қамтамасыз ету", "қамтамасыз ету", text)
    return text


def normalize_question(item):
    text = QUESTION_REWRITES.get(
        (item["scheme"], item["number"]),
        clean_text(item["q"]),
    )
    if not text.endswith(("?", ":", ".", ";")):
        text += "?"
    return text


def normalize_answer(item):
    key = (item["scheme"], item["number"])
    if key == ("A", 144):
        # A144 and B106 describe the same exemptions; B106 contains the complete
        # Kazakh list, including the conditions lost in the truncated A144 text.
        all_items = json.loads(SRC.read_text(encoding="utf-8"))
        text = next(
            x["explanation"]
            for x in all_items
            if x["scheme"] == "B" and x["number"] == 106
        )
    else:
        text = ANSWER_REWRITES.get(key, item["explanation"])
    text = clean_text(text)
    if key == ("A", 17):
        text = text.replace(
            "ядролық материалдар жұмсайтын жалпы уақытты барынша шектеу",
            "ядролық материалдардың жолда болатын жалпы уақытын барынша қысқарту",
        )
        text = text.replace(
            "беру санын және беру ұзақтығын",
            "қайта тиеу операцияларының саны мен ұзақтығын",
        )
        text = text.replace(
            "жүру кестесін, жүру кестесін және маршрутын",
            "қозғалыс кестесі мен маршрутын",
        )
        text = text.replace(
            "қатерді аяқталған бағалауға",
            "қатерді бағалау нәтижелеріне",
        )
    if key == ("A", 31):
        text = text.replace("Келесі сұрақтар қолданылады:", "Мынадай мәселелер көзделеді:")
    if key == ("A", 64):
        text = text.replace("бастауыш оқыту", "бастапқы даярлау")
        text = text.replace(
            "білімдері жеткіліксіз анықталған тараулар",
            "білім жеткіліксіз болған тақырыптар",
        )
    if key == ("A", 127):
        text = text.replace("авариятарға", "аварияларға")
    if key == ("A", 167):
        text = text.replace(
            "аумақтың аумақтарын асфальттау",
            "негізгі жабдық орналасқан аумақты асфальттау",
        )
    if key == ("B", 1):
        text = text.replace(
            "объектілерімен мақсатты жұмыс істеуді",
            "объектілерді мақсатына сай пайдалануды",
        )
        text = text.replace(
            "өмірлік цикл кезеңінің барлық бойында",
            "өмірлік циклінің барлық кезеңдерінде",
        )
        text = text.replace(
            "ресурстарға ие болу және білікті персоналының болуы",
            "ресурстары мен білікті персоналының болуы",
        )
    if key == ("B", 34):
        text = text.replace(
            "жұмыс орындайтын басқа да адамдар",
            "жұмыс істейтін өзге де адамдар",
        )
        text = text.replace("апаттық жағдайлар", "авариялық жағдайлар")
        text = text.replace(
            "осыған уәкілеттік берілген лауазымды адамдары",
            "уәкілетті лауазымды адамдары",
        )
    if key in {("A", 144), ("B", 106)}:
        text = text.replace("қол жетімді", "қолжетімді")
        text = text.replace(
            "МЗА-дан 10 еседен астам аспаса",
            "МЗА-ның он еселенген мәнінен аспаса",
        )
    if (item["scheme"], item["number"]) == ("A", 178):
        text = re.sub(
            r"^5\)\s*(?:Бумалар|Орамдар)\s+мен\s+"
            r"(?:көліктік|тасымалдау)\s+қаптама(?:ға|ларына|ларына)\s+"
            r"қойылатын\s+жалпы\s+талаптар:\s*",
            "",
            text,
            flags=re.I,
        )
    return text


def rich_answer(text):
    text = escape(text)
    return re.sub(r"\s+(?=(?:1[0-9]|[1-9])\)\s)", "<br/>", text)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D9DEE3"))
    canvas.setLineWidth(0.4)
    canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#6B737B"))
    canvas.drawRightString(A4[0] - 18 * mm, 8.5 * mm, f"{doc.page}-бет")
    canvas.restoreState()


def build():
    items = json.loads(SRC.read_text(encoding="utf-8"))
    if len(items) != 326:
        raise ValueError(f"326 сұрақ күтілді, табылғаны: {len(items)}")
    for index, item in enumerate(items, 1):
        expected = ("A", index) if index <= 179 else ("B", index - 179)
        actual = (item["scheme"], item["number"])
        if actual != expected:
            raise ValueError(f"Реттілік қатесі: {index}: {actual}, күтілгені {expected}")

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=17 * mm,
        title="Дұрыс жауаптары бар қалыпқа келтірілген тест",
        author="Codex",
        subject="Радиациялық және ядролық қауіпсіздік",
        pageCompression=1,
    )

    flow = [
        Spacer(1, 22 * mm),
        Paragraph("Дұрыс жауаптары бар<br/>қалыпқа келтірілген тест", TITLE),
        Paragraph("Радиациялық және ядролық қауіпсіздік", SUBTITLE),
        Paragraph("326 сұрақ: A блогы — 179, B блогы — 147", SUBTITLE),
        Paragraph(
            "Ескертпе. Сұрақтар бірыңғай өтпелі ретпен нөмірленді. "
            "Тік жақшада бастапқы блоктағы нөмір сақталды. Негізгі тесттен кейінгі "
            "глоссарий, қайталанған және аяқталмаған топтамалар енгізілген жоқ.",
            NOTE,
        ),
        PageBreak(),
    ]

    for global_no, item in enumerate(items, 1):
        if item["scheme"] == "A" and item["number"] == 1:
            flow.append(Paragraph("A блогы", HEADING))
        if item["scheme"] == "B" and item["number"] == 1:
            flow.extend([PageBreak(), Paragraph("B блогы", HEADING)])

        ref = Paragraph(f"Бастапқы нөмір: {item['scheme']}{item['number']}", META)
        q = Paragraph(f"{global_no}. {escape(normalize_question(item))}", QUESTION)
        answer_text = normalize_answer(item)
        a = Paragraph(
            "<b><font color='#185C3A'>Дұрыс жауап:</font></b> "
            + rich_answer(answer_text),
            ANSWER,
        )

        if len(answer_text) < 900:
            flow.append(KeepTogether([ref, q, a]))
        else:
            flow.extend([ref, q, a])

    doc.build(flow, onFirstPage=footer, onLaterPages=footer)
    print(OUT)


if __name__ == "__main__":
    build()
