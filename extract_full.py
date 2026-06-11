# -*- coding: utf-8 -*-
"""
Чистое извлечение всех 326 вопросов (рус.) из «Тест общий тут.pdf».

Структура источника (проверено):
  • блок A: вопросы «1) … 179)»  (стр. 0–19)
  • блок B: вопросы «1. … 147.»  (стр. 19–35)
Внутри ответов встречаются подсписки «1) 2) …» — они часть ОТВЕТА,
а не отдельные вопросы. Отделяем по строгой последовательности номеров
основного блока + переключению схемы A→B.
"""
import re, sys, io, json
import pdfplumber

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
SRC = "Тест  общий тут.pdf"


def extract_lines():
    out = []
    with pdfplumber.open(SRC) as pdf:
        for pg in pdf.pages:
            t = pg.extract_text(x_tolerance=1, y_tolerance=3) or ""
            for ln in t.splitlines():
                ln = ln.replace(" ", " ")
                ln = re.sub(r"\s+", " ", ln).strip()
                if ln:
                    out.append(ln)
    return out


def join(lines):
    """Склейка переноса слов и многострочности в один поток с маркерами."""
    return lines


ANSWER = re.compile(r"^\s*Ответ\s*:?\s*", re.I)


def parse():
    lines = extract_lines()
    n = len(lines)

    # 1) найти строки-старты вопросов блока A (строго 1..179)
    qstarts = []  # (scheme, number, line_index)
    expA = 1
    i = 0
    a_end = None
    while i < n:
        m = re.match(r"^(\d+)\)\s", lines[i])
        if m and int(m.group(1)) == expA:
            qstarts.append(("A", expA, i))
            expA += 1
            if expA > 179:
                a_end = i
                break
        i += 1

    # 2) блок B (строго 1..147), начиная после последнего вопроса A
    expB = 1
    j = a_end + 1
    while j < n:
        m = re.match(r"^(\d+)\.\s", lines[j])
        if m and int(m.group(1)) == expB:
            qstarts.append(("B", expB, j))
            expB += 1
            if expB > 147:
                break
        j += 1

    # 3) для каждого вопроса: текст вопроса (до 'Ответ:') и ответ (до след. вопроса)
    questions = []
    for idx, (sch, num, li) in enumerate(qstarts):
        end = qstarts[idx + 1][2] if idx + 1 < len(qstarts) else n
        block = lines[li:end]
        # найти разделитель 'Ответ'
        ans_at = None
        for k, ln in enumerate(block):
            if ANSWER.match(ln):
                ans_at = k
                break
        if ans_at is None:
            q_lines = block
            a_lines = []
        else:
            q_lines = block[:ans_at]
            a_lines = [ANSWER.sub("", block[ans_at])] + block[ans_at + 1:]
        q_text = " ".join(q_lines)
        q_text = re.sub(r"^\s*\d+\s*[.)]\s*", "", q_text).strip()
        a_text = " ".join(a_lines).strip()
        a_text = re.sub(r"\s+", " ", a_text)
        # после уже снятого ведущего «Ответ:» любой следующий «Ответ:» —
        # это утёкший далее раздел (глоссарий в конце документа). Обрезаем.
        if re.search(r"Ответ\s*:", a_text, re.I):
            a_text = re.split(r"Ответ\s*:", a_text, maxsplit=1, flags=re.I)[0].strip()
            # снять хвост вида « 1. термин –», начинавший глоссарий
            a_text = re.sub(r"\s*\d+\.\s+[^.]{1,60}–\s*$", "", a_text).strip()
        q_text = re.sub(r"\s+", " ", q_text)
        # склейка переносов «сло-\nво»
        a_text = re.sub(r"(\w)- (\w)", r"\1\2", a_text)
        q_text = re.sub(r"(\w)- (\w)", r"\1\2", q_text)
        questions.append({
            "scheme": sch, "number": num,
            "q_ru": q_text, "answer_ru": a_text,
        })
    return questions


def main():
    qs = parse()
    with open("questions_full_ru.json", "w", encoding="utf-8") as f:
        json.dump(qs, f, ensure_ascii=False, indent=1)
    a = sum(1 for q in qs if q["scheme"] == "A")
    b = sum(1 for q in qs if q["scheme"] == "B")
    noans = [q for q in qs if not q["answer_ru"]]
    print("Извлечено вопросов:", len(qs), "| блок A:", a, "| блок B:", b)
    print("Без ответа:", len(noans), [(q["scheme"], q["number"]) for q in noans])
    import statistics
    ql = [len(q["q_ru"]) for q in qs]
    al = [len(q["answer_ru"]) for q in qs]
    print("Длина вопроса  min/med/max:", min(ql), int(statistics.median(ql)), max(ql))
    print("Длина ответа   min/med/max:", min(al), int(statistics.median(al)), max(al))


if __name__ == "__main__":
    main()
