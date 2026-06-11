# -*- coding: utf-8 -*-
"""
Сборка MCQ-датасета (4 варианта + теги) для всех 326 вопросов (русский).
Стратегии дистракторов те же, что в build_data.py:
  numeric  — правдоподобные числовые соседи (та же единица);
  yesno    — учёт полярности;
  definition/short/long — определения/ответы других вопросов той же темы,
             близкой длины (не «протекают», не двусмысленны).
"""
import json, re, sys, io, random
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
random.seed(20260611)

SRC = json.load(open("questions_full_ru.json", encoding="utf-8"))

TAG_RULES = [
    ("Транспортировка",          r"транспортир|перевоз|груз|маршрут|погрузк|выгрузк|накладн"),
    ("Упаковка и контейнеры",    r"упаковк|контейнер|транспортн\w+ упаков|пакет"),
    ("Радиоактивные отходы",     r"отход|захорон|могильник|сбор\w* и хран"),
    ("Дозы и измерения",         r"мкзв|мзв|зв|бэр|доза|мощность дозы|активност|облучени|дозиметр"),
    ("Законодательство и разрешения", r"закон|уполномоч\w+ орган|лицензи|разреш|запрещ|отчет|срок|норматив|министерств|агентств"),
    ("Физическая защита",        r"физическ\w+ защит|охран|нападени|несанкционирован|категори\w+ ядерн"),
    ("Аварии",                   r"авари|инцидент|чрезвыч|несчастн"),
    ("Источники ИИ",             r"источник\w* ион|закрыт\w+ источник|электрофизическ|рентген|ускорител|генерирующ"),
    ("Ядерные материалы",        r"ядерн\w+ материал|уран|плутони|обогащени|ядерн\w+ установк|делящ"),
    ("Термины и определения",    r"что такое|что означает|дайте определение|определение|это:"),
    ("Радиационные установки",   r"установк|категори\w+ радиац|вывод\w* из эксплуатац|реактор"),
    ("Радиоизотопные устройства",r"радиоизотопн|стационарн|переносн|передвижн|дефектоскоп"),
    ("Персонал и здоровье",      r"персонал|здоров|медицинск|работник|аттестац|группы а"),
    ("Радиационный контроль",    r"контрол|мониторинг|измерени|инвентаризац|учет\w* источник"),
    ("Добыча урана",             r"урановы|скважинн|выщелачив|полигон|рудник|месторожд"),
    ("МАГАТЭ и гарантии",        r"магатэ|гарантий|инспекц|инспектор"),
]


def assign_tags(q, a):
    text = (q + " " + a).lower()
    tags = [name for name, pat in TAG_RULES if re.search(pat, text)]
    return tags or ["Общие положения"]


NUM = re.compile(r"\d")
UNIT = re.compile(r"(мкЗв/ч|мЗв/ч|мкЗв|мЗв|Зв|бэр|мбэр|м |метр|см|мм|сут|дн|год|лет|мес|час|категори|групп|%|кэВ|МэВ|раб\w*\s*дн|календарн)", re.I)


YESNO_Q = re.compile(r"(\bли\b|можно ли|допускается ли|разрешается ли|разреш\w*\s+ли|обязан\w*\s+ли|вправе|может ли|допустимо ли)", re.I)
PERIODIC = re.compile(r"(раз\w*\s+в\s+(год|мес|недел|сут|квартал)|не реже|не менее|ежегодн|ежеквартал|ежемесячн)", re.I)


def classify(q, a):
    al = a.lower()
    # да/нет — только если ВОПРОС имеет форму да/нет, а ответ короткий и не является
    # периодичностью/числовой нормой
    if (len(a) <= 55 and YESNO_Q.search(q) and not PERIODIC.search(al)
            and re.search(r"(^да\b|^нет\b|нельзя|запрещ|не допуск|^разреша|не разреш|^обязан|не может|^может\b|^вправе)", al)):
        return "yesno"
    if len(a) <= 95 and NUM.search(a) and UNIT.search(a):
        return "numeric"
    if re.search(r"(что такое|что означает|дайте определение)", q.lower()):
        return "definition"
    if len(a) <= 80:
        return "short"
    return "long"


def num_distractors(answer):
    # склеить пробел-разделитель тысяч: «1 000» -> «1000»
    answer = re.sub(r"(?<=\d)[\s ](?=\d{3}\b)", "", answer)
    nums = re.findall(r"\d+(?:[.,]\d+)?", answer)
    if not nums:
        return []
    main = max(nums, key=lambda s: len(s.replace(",", "").replace(".", "")))
    base = float(main.replace(",", "."))

    def fmt(v):
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        return ("%.3f" % v).rstrip("0").rstrip(".").replace(".", ",")

    is_count = bool(re.search(r"категори|групп|класс", answer.lower()))
    if is_count or (base == int(base) and base <= 12):
        cands = [base + 1, base - 1, base + 2, base * 2, base + 3]
    else:
        cands = [base * f for f in (0.5, 2, 3, 1.5, 5, 0.25)]
    cands = [c for c in cands if c > 0]
    out, seen = [], {main}
    for v in cands:
        s = fmt(v)
        if s not in seen:
            seen.add(s)
            out.append(answer.replace(main, s, 1))
        if len(out) >= 3:
            break
    return out[:3]


POS = re.compile(r"(^да\b|разреша|допуск|обязан|^может\b|являет)", re.I)


def yesno_distractors(correct):
    positive = bool(POS.search(correct.lower())) and not re.search(r"^нет|не разреш|не допуск|запрещ|нельзя|не может", correct.lower())
    pos = ["да, разрешается", "да, допускается", "обязаны"]
    neg = ["нет, не допускается", "запрещается", "не разрешается", "нельзя"]
    cond = ["только с разрешения уполномоченного органа", "только в исключительных случаях"]
    pool = (neg + cond) if positive else (pos + cond)
    low = correct.lower()
    pool = [o for o in pool if o.lower() not in low and low not in o.lower()]
    random.shuffle(pool)
    return pool[:3]


def main():
    qs = []
    for i, item in enumerate(SRC, 1):
        qs.append({
            "id": i, "scheme": item["scheme"], "number": item["number"],
            "q": item["q_ru"], "answer": item["answer_ru"],
            "tags": assign_tags(item["q_ru"], item["answer_ru"]),
            "type": classify(item["q_ru"], item["answer_ru"]),
        })

    def pick_similar(q, n=3):
        cand = [x for x in qs if x["id"] != q["id"] and x["type"] == q["type"] and x["answer"]]
        same = [x for x in cand if set(x["tags"]) & set(q["tags"])]
        L = len(q["answer"])
        same.sort(key=lambda x: abs(len(x["answer"]) - L))
        other = [x for x in cand if x not in same]
        other.sort(key=lambda x: abs(len(x["answer"]) - L))
        out, used = [], set()
        for x in same + other:
            if x["answer"] != q["answer"] and x["answer"] not in used:
                used.add(x["answer"]); out.append(x["answer"])
            if len(out) >= n:
                break
        return out

    for q in qs:
        correct = q["answer"]
        if q["type"] == "numeric":
            dis = num_distractors(correct)
            if len(dis) < 3:
                dis += pick_similar(q, 3 - len(dis))
        elif q["type"] == "yesno":
            dis = yesno_distractors(correct)
        else:
            dis = pick_similar(q, 3)
        dis = [d for d in dis if d and d != correct]
        seen, uniq = {correct}, []
        for d in dis:
            if d not in seen:
                seen.add(d); uniq.append(d)
        if len(uniq) < 3:
            for x in pick_similar(q, 10):
                if x not in seen:
                    seen.add(x); uniq.append(x)
                if len(uniq) >= 3:
                    break
        opts = [{"text": correct, "correct": True}] + [{"text": d, "correct": False} for d in uniq[:3]]
        random.shuffle(opts)
        q["options"] = opts
        q["explanation"] = correct

    out = [{"id": q["id"], "scheme": q["scheme"], "number": q["number"],
            "q": q["q"], "tags": q["tags"], "type": q["type"],
            "options": q["options"], "explanation": q["explanation"]} for q in qs]
    json.dump(out, open("questions_full_ru_mcq.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    bad = [q["id"] for q in out if len(q["options"]) != 4 or sum(o["correct"] for o in q["options"]) != 1]
    print("Готово:", len(out), "вопросов | с дефектом вариантов:", bad or "нет")
    print("Типы:", dict(Counter(q["type"] for q in out)))
    tc = Counter(t for q in out for t in q["tags"])
    print("Тегов:", len(tc))
    for t, c in tc.most_common():
        print("  %-28s %d" % (t, c))


if __name__ == "__main__":
    main()
