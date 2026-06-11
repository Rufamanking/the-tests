from __future__ import annotations

import json
import shutil
from collections import Counter
from pathlib import Path

import xlsxwriter
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / "_normative_audit"
RESULTS = json.loads((AUDIT / "audit_deliverable.json").read_text(encoding="utf-8"))
DOCUMENTS = json.loads((AUDIT / "documents.json").read_text(encoding="utf-8"))

XLSX_PATH = ROOT / "Нормативный аудит ответов теста.xlsx"
REPORT_DOCX = ROOT / "Нормативный аудит ответов теста.docx"
REPORT_PDF = ROOT / "Нормативный аудит ответов теста.pdf"
REVISED_DOCX = ROOT / "Радиациялық және ядролық қауіпсіздік бойынша тест (нормативтік түзетулермен).docx"
REVISED_PDF = ROOT / "Радиациялық және ядролық қауіпсіздік бойынша тест (нормативтік түзетулермен).pdf"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def configure_doc(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(1.7)
    section.bottom_margin = Cm(1.7)
    section.left_margin = Cm(1.8)
    section.right_margin = Cm(1.8)
    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(9)
    normal.paragraph_format.space_after = Pt(4)
    for style_name in ("Title", "Heading 1", "Heading 2"):
        style = styles[style_name]
        style.font.name = "Arial"
        style.font.color.rgb = RGBColor(31, 78, 121)


def create_workbook() -> None:
    wb = xlsxwriter.Workbook(XLSX_PATH)
    wb.set_properties(
        {
            "title": "Нормативный аудит ответов теста",
            "subject": "Проверка по официальным нормативным актам Республики Казахстан",
            "author": "Нормативный аудит",
        }
    )
    title_fmt = wb.add_format(
        {
            "bold": True,
            "font_size": 18,
            "font_color": "#FFFFFF",
            "bg_color": "#1F4E78",
            "align": "left",
            "valign": "vcenter",
        }
    )
    subtitle_fmt = wb.add_format(
        {"font_size": 10, "font_color": "#44546A", "text_wrap": True, "valign": "top"}
    )
    kpi_label = wb.add_format(
        {
            "bold": True,
            "font_size": 8,
            "font_color": "#FFFFFF",
            "bg_color": "#5B9BD5",
            "align": "center",
            "valign": "vcenter",
            "text_wrap": True,
        }
    )
    kpi_value = wb.add_format(
        {"bold": True, "font_size": 16, "font_color": "#1F4E78", "align": "center"}
    )
    header = wb.add_format(
        {
            "bold": True,
            "font_color": "#FFFFFF",
            "bg_color": "#1F4E78",
            "border": 1,
            "align": "center",
            "valign": "vcenter",
            "text_wrap": True,
        }
    )
    text = wb.add_format({"valign": "top", "text_wrap": True, "border": 1, "font_size": 9})
    integer = wb.add_format({"valign": "top", "border": 1, "align": "center"})
    score = wb.add_format({"valign": "top", "border": 1, "num_format": "0.0%"})
    link = wb.add_format(
        {"font_color": "#0563C1", "underline": 1, "valign": "top", "text_wrap": True, "border": 1}
    )

    ws = wb.add_worksheet("Сводка")
    ws.hide_gridlines(2)
    ws.set_column("A:A", 3)
    ws.set_column("B:G", 12)
    ws.set_column("H:H", 3)
    ws.merge_range("B2:G3", "НОРМАТИВНЫЙ АУДИТ ОТВЕТОВ ТЕСТА", title_fmt)
    ws.merge_range(
        "B4:G5",
        "Проверка выполнена по официальным текстам ИПС «Әділет». Дата среза: 11 июня 2026 года. "
        "Автоматическое совпадение не заменяет экспертное юридическое заключение.",
        subtitle_fmt,
    )
    confirmed = sum(x["decision"] == "Оставить" for x in RESULTS)
    partial = sum(x["status"] == "Частичное совпадение" for x in RESULTS)
    manual = sum(x["decision"] == "Сверить вручную" for x in RESULTS)
    corrected = sum(x["decision"] == "Исправить" for x in RESULTS)
    malformed = sum(x["decision"] == "Переформулировать вопрос" for x in RESULTS)
    kpis = [
        ("Всего вопросов", len(RESULTS)),
        ("Подтверждено", confirmed),
        ("Однозначно исправить", corrected),
        ("Частичное совпадение", partial),
        ("Ручная сверка", manual),
        ("Переформулировать", malformed),
    ]
    for col, (label, value) in enumerate(kpis, 1):
        ws.write(7, col, label, kpi_label)
        ws.write(8, col, value, kpi_value)
    ws.set_row(7, 30)
    ws.write_row("B12", ["Решение", "Количество"], header)
    decisions = Counter(x["decision"] for x in RESULTS)
    chart_rows = []
    for row, (name, value) in enumerate(decisions.items(), 12):
        ws.write(row, 1, name, text)
        ws.write(row, 2, value, integer)
        chart_rows.append(row)
    chart = wb.add_chart({"type": "column"})
    chart.add_series(
        {
            "name": "Результаты аудита",
            "categories": "='Сводка'!$B$13:$B$16",
            "values": "='Сводка'!$C$13:$C$16",
            "data_labels": {"value": True},
            "points": [
                {"fill": {"color": "#70AD47"}},
                {"fill": {"color": "#FFC000"}},
                {"fill": {"color": "#ED7D31"}},
                {"fill": {"color": "#C00000"}},
            ],
        }
    )
    chart.set_title({"name": "Распределение решений"})
    chart.set_legend({"none": True})
    chart.set_y_axis({"major_gridlines": {"visible": False}, "min": 0})
    ws.insert_chart("D12", chart, {"x_scale": 0.82, "y_scale": 0.92})
    ws.merge_range(
        "B29:G31",
        "Ключевой вывод: в исходном тесте используются отменённые приказы № 260, № ҚР ДСМ-97, "
        "постановление № 227 и прежнее наименование уполномоченного органа. "
        "Эти позиции исправлены в отдельной казахской версии.",
        subtitle_fmt,
    )

    wa = wb.add_worksheet("Аудит ответов")
    wa.hide_gridlines(2)
    headers = [
        "ID",
        "Вопрос (рус.)",
        "Исходный ответ",
        "Статус сопоставления",
        "Решение",
        "Актуальный / рекомендуемый ответ",
        "Примечание аудитора",
        "Официальный фрагмент",
        "Нормативный источник",
        "Ссылка",
        "Коэффициент совпадения",
        "Повторы в тесте",
    ]
    wa.write_row(0, 0, headers, header)
    for row, item in enumerate(RESULTS, 1):
        values = [
            item["id"],
            item["question"],
            item["original_answer_clean"],
            item["status"],
            item["decision"],
            item["recommended_answer"],
            item["audit_note"],
            item["source_excerpt"],
            item["source_title"],
            item["source_url"],
            item["score"],
            ", ".join(map(str, item["occurrences"])),
        ]
        for col, value in enumerate(values):
            fmt = integer if col in (0, 11) else score if col == 10 else link if col == 9 else text
            if col == 9 and value:
                wa.write_url(row, col, value, fmt, string="Открыть в «Әділет»")
            else:
                wa.write(row, col, value, fmt)
    wa.freeze_panes(1, 2)
    wa.autofilter(0, 0, len(RESULTS), len(headers) - 1)
    wa.set_row(0, 36)
    for row in range(1, len(RESULTS) + 1):
        wa.set_row(row, 78)
    widths = [7, 42, 42, 22, 22, 44, 36, 55, 38, 20, 14, 13]
    for col, width in enumerate(widths):
        wa.set_column(col, col, width)
    wa.conditional_format(
        1, 4, len(RESULTS), 4,
        {"type": "text", "criteria": "containing", "value": "Оставить", "format": wb.add_format({"bg_color": "#E2F0D9"})},
    )
    wa.conditional_format(
        1, 4, len(RESULTS), 4,
        {"type": "text", "criteria": "containing", "value": "Исправить", "format": wb.add_format({"bg_color": "#F4CCCC"})},
    )
    wa.conditional_format(
        1, 4, len(RESULTS), 4,
        {"type": "text", "criteria": "containing", "value": "Сверить", "format": wb.add_format({"bg_color": "#FFF2CC"})},
    )
    wa.conditional_format(
        1, 4, len(RESULTS), 4,
        {"type": "text", "criteria": "containing", "value": "Переформулировать", "format": wb.add_format({"bg_color": "#FCE4D6"})},
    )

    wr = wb.add_worksheet("Требуют внимания")
    wr.hide_gridlines(2)
    attention = [x for x in RESULTS if x["decision"] != "Оставить"]
    short_headers = ["ID", "Вопрос", "Решение", "Рекомендуемый ответ", "Примечание", "Источник", "Ссылка"]
    wr.write_row(0, 0, short_headers, header)
    for row, item in enumerate(attention, 1):
        vals = [
            item["id"],
            item["question"],
            item["decision"],
            item["recommended_answer"],
            item["audit_note"] or item["source_excerpt"],
            item["source_title"],
            item["source_url"],
        ]
        for col, value in enumerate(vals):
            if col == 6 and value:
                wr.write_url(row, col, value, link, string="Открыть")
            else:
                wr.write(row, col, value, integer if col == 0 else text)
        wr.set_row(row, 88)
    wr.freeze_panes(1, 1)
    wr.autofilter(0, 0, len(attention), len(short_headers) - 1)
    for col, width in enumerate([7, 50, 24, 48, 54, 38, 16]):
        wr.set_column(col, col, width)

    wsources = wb.add_worksheet("Источники")
    wsources.hide_gridlines(2)
    wsources.write_row(0, 0, ["Код", "Наименование", "Официальная ссылка"], header)
    for row, item in enumerate(DOCUMENTS, 1):
        wsources.write(row, 0, item["code"], text)
        wsources.write(row, 1, item["title"], text)
        wsources.write_url(row, 2, item["url"], link, string=item["url"])
    wsources.freeze_panes(1, 0)
    wsources.autofilter(0, 0, len(DOCUMENTS), 2)
    wsources.set_column("A:A", 18)
    wsources.set_column("B:B", 65)
    wsources.set_column("C:C", 55)
    wb.close()


def create_report() -> None:
    doc = Document()
    configure_doc(doc)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("НОРМАТИВНЫЙ АУДИТ\nОТВЕТОВ ТЕСТА")
    run.bold = True
    run.font.name = "Arial"
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(31, 78, 121)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(
        "Радиационная и ядерная безопасность\n"
        "Проверка по официальным нормативным актам Республики Казахстан\n"
        "Состояние законодательства на 11 июня 2026 года"
    ).italic = True
    doc.add_paragraph()
    doc.add_heading("Итог", level=1)
    confirmed = sum(x["decision"] == "Оставить" for x in RESULTS)
    doc.add_paragraph(
        f"Проверено {len(RESULTS)} уникальных вопросов. "
        f"{confirmed} ответов можно оставить без изменения по результатам сопоставления. "
        f"{sum(x['decision'] == 'Исправить' for x in RESULTS)} позиций требуют однозначного исправления. "
        f"{sum(x['decision'] == 'Сверить вручную' for x in RESULTS)} позиций оставлены на ручную экспертную сверку, "
        f"{sum(x['decision'] == 'Переформулировать вопрос' for x in RESULTS)} вопросов необходимо переформулировать."
    )
    doc.add_paragraph(
        "Основные причины расхождений: отменённые санитарные правила, обновлённые транспортные и инспекционные "
        "правила, создание Агентства Республики Казахстан по атомной энергии, а также вопросы вида "
        "«какой ответ неверный» без приложенных вариантов."
    )
    doc.add_heading("Однозначные исправления", level=1)
    corrections = [x for x in RESULTS if x["decision"] == "Исправить"]
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    table.autofit = False
    widths = [Cm(0.9), Cm(6.2), Cm(6.2), Cm(3.6)]
    for index, (cell, width) in enumerate(zip(table.rows[0].cells, widths)):
        cell.width = width
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        cell.text = ["ID", "Вопрос", "Актуальный ответ", "Источник"][index]
        set_cell_shading(cell, "1F4E78")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.font.size = Pt(8)
    for item in corrections:
        row = table.add_row().cells
        row[0].text = str(item["id"])
        row[1].text = item["question"]
        row[2].text = item["recommended_answer"]
        row[3].text = item["source_code"]
        for cell, width in zip(row, widths):
            cell.width = width
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Arial"
                    run.font.size = Pt(7.5)
    doc.add_heading("Ограничения аудита", level=1)
    doc.add_paragraph(
        "Статус «подтверждено по смыслу» означает, что содержание ответа соответствует найденному пункту, "
        "но формулировка не является дословной цитатой. Позиции ручной сверки нельзя использовать как "
        "утверждённый ключ без решения профильного специалиста или владельца программы обучения."
    )
    doc.add_heading("Официальные источники", level=1)
    for source in DOCUMENTS:
        p = doc.add_paragraph(style=None)
        p.paragraph_format.left_indent = Cm(0.4)
        p.add_run(f"{source['code']}: ").bold = True
        p.add_run(f"{source['title']}\n{source['url']}")
    doc.add_section(WD_SECTION.NEW_PAGE)
    doc.add_heading("Позиции для ручной сверки", level=1)
    for item in RESULTS:
        if item["decision"] not in {"Сверить вручную", "Переформулировать вопрос"}:
            continue
        p = doc.add_paragraph()
        p.add_run(f"{item['id']}. {item['question']}\n").bold = True
        p.add_run(f"Исходный ответ: {item['original_answer_clean']}\n")
        p.add_run(f"Причина: {item['audit_note'] or item['status']}\n")
        p.add_run(f"Источник для проверки: {item['source_title']} — {item['source_url']}")
    doc.save(REPORT_DOCX)


def replace_cell_text(cell, value: str) -> None:
    cell.text = value
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.name = "Arial"
            run.font.size = Pt(10)
            run.font.bold = True


def create_revised_kazakh_test() -> None:
    source = next(path for path in ROOT.glob("*.docx") if "қазақша" in path.name)
    shutil.copy2(source, REVISED_DOCX)
    doc = Document(REVISED_DOCX)

    paragraph_replacements = {
        "№ 260 бұйрықтың 38-қосымшасында көрсетілген нысан бойынша": "қолданыстағы № ҚР ДСМ-90 санитариялық қағидаларында белгіленген нысан бойынша",
        "№ 260 бұйрықтың 40-қосымшасында көрсетілген 1 және 2-нысандар бойынша": "қолданыстағы № ҚР ДСМ-90 санитариялық қағидаларында белгіленген нысандар бойынша",
        "(№ ҚР ДСМ-97 санитариялық қағидаларының 60-тармағы)": "(№ ҚР ДСМ-275/2020 санитариялық қағидаларының 59-тармағы)",
    }
    for paragraph in doc.paragraphs:
        updated = paragraph.text
        for old, new in paragraph_replacements.items():
            updated = updated.replace(old, new)
        if updated != paragraph.text:
            paragraph.text = updated
            for run in paragraph.runs:
                run.font.name = "Arial"
                run.font.size = Pt(10)

    exact_table_replacements = {
        "Жауап: Қазақстан Республикасы Энергетика министрлігі":
            "Жауап: Қазақстан Республикасының Атом энергиясы жөніндегі агенттігі.",
        "Жауап: Энергетика министрлігі (атом энергиясын пайдалану саласындағы уәкілетті орган)":
            "Жауап: Қазақстан Республикасының Атом энергиясы жөніндегі агенттігі (атом энергиясын пайдалану саласындағы уәкілетті орган).",
        "Жауап: Қазақстан Республикасы Денсаулық сақтау министрінің 2019 жылғы 26 маусымдағы № ҚР ДСМ-97 бұйрығымен бекітілген «Радиациялық қауіпсіздікті қамтамасыз етуге қойылатын санитариялық-эпидемиологиялық талаптар» санитариялық қағидалары.":
            "Жауап: Қазақстан Республикасы Денсаулық сақтау министрінің 2020 жылғы 15 желтоқсандағы № ҚР ДСМ-275/2020 бұйрығымен бекітілген «Радиациялық қауіпсіздікті қамтамасыз етуге қойылатын санитариялық-эпидемиологиялық талаптар» санитариялық қағидалары.",
        "Жауап: Қазақстан Республикасы Ұлттық экономика министрінің міндетін атқарушының 2015 жылғы 27 наурыздағы № 260 бұйрығымен бекітілген «Радиациялық қауіпті объектілерге қойылатын санитариялық-эпидемиологиялық талаптар» санитариялық қағидалары.":
            "Жауап: Қазақстан Республикасы Денсаулық сақтау министрінің 2022 жылғы 25 тамыздағы № ҚР ДСМ-90 бұйрығымен бекітілген «Радиациялық қауіпті объектілерге қойылатын санитариялық-эпидемиологиялық талаптар» санитариялық қағидалары.",
        "Жауап: Қазақстан Республикасы Үкіметінің 2016 жылғы 15 сәуірдегі № 227 «Қазақстан Республикасының аумағында Атом энергиясы жөніндегі халықаралық агенттіктің инспекцияларын ұйымдастыру қағидаларын бекіту туралы» қаулысымен.":
            "Жауап: Қазақстан Республикасы Энергетика министрінің 2023 жылғы 8 тамыздағы № 302 «Қазақстан Республикасының аумағында Атом энергиясы жөніндегі халықаралық агенттіктің инспекцияларын ұйымдастыру қағидаларын бекіту туралы» бұйрығымен.",
    }
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                current = cell.text.strip()
                if current in exact_table_replacements:
                    replace_cell_text(cell, exact_table_replacements[current])

    # The translated document places each answer in the table following its question.
    # Locate the updated personnel-admission question and replace the following answer table.
    body = doc.element.body
    elements = list(body.iterchildren())
    for index, element in enumerate(elements):
        if element.tag != qn("w:p"):
            continue
        text = "".join(element.itertext())
        if text.startswith("101.") and "ДСМ-275/2020" in text:
            for next_element in elements[index + 1 :]:
                if next_element.tag == qn("w:tbl"):
                    for table in doc.tables:
                        if table._tbl is next_element:
                            replace_cell_text(
                                table.cell(0, 0),
                                "Жауап: 18 жасқа толған, медициналық қарсы көрсетілімдері жоқ, радиациялық объект басшысының бұйрығымен «А» тобының персоналына жатқызылған, белгіленген оқудан, радиациялық қауіпсіздік бойынша нұсқамадан және білімін тексеруден өткен адамдар.",
                            )
                            break
                    break
    doc.save(REVISED_DOCX)


def main() -> None:
    create_workbook()
    create_report()
    create_revised_kazakh_test()
    print(XLSX_PATH)
    print(REPORT_DOCX)
    print(REVISED_DOCX)


if __name__ == "__main__":
    main()
