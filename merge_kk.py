# -*- coding: utf-8 -*-
"""
Сборка полного казахского MCQ-датасета (326 вопросов):
  • блок A (179) — берётся как есть из questions.json (авторский казахский);
  • блок B (147) — из переводов агентов (_translate/b_chunk_*_kk.json),
    теги конвертируются в канонические казахские, дистракторы генерируются
    на казахском из общего пула ответов.
Выход: questions.js (window.QUESTIONS) и questions_full_kk.json.
"""
import json, re, sys, io, random, glob
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
random.seed(20260611)

# RU -> KK канонические названия тегов (как в блоке A / app.js)
RU2KK = {
    "Транспортировка": "Тасымалдау",
    "Упаковка и контейнеры": "Қаптама мен контейнер",
    "Радиоактивные отходы": "Радиоактивті қалдықтар",
    "Дозы и измерения": "Дозалар мен өлшемдер",
    "Законодательство и разрешения": "Заңнама мен рұқсат",
    "Физическая защита": "Физикалық қорғау",
    "Аварии": "Авариялар",
    "Источники ИИ": "Иондаушы сәулелену көздері",
    "Ядерные материалы": "Ядролық материалдар",
    "Термины и определения": "Терминдер мен анықтамалар",
    "Радиационные установки": "Радиациялық қондырғылар",
    "Радиоизотопные устройства": "Радиоизотопты құрылғылар",
    "Персонал и здоровье": "Персонал мен денсаулық",
    "Радиационный контроль": "Радиациялық бақылау",
    "Добыча урана": "Уран өндірісі",
    "Общие положения": "Жалпы ережелер",
    "МАГАТЭ и гарантии": "МАГАТЭ және кепілдіктер",
}


def num_distractors(answer):
    answer = re.sub(r"(?<=\d)[\s ](?=\d{3}\b)", "", answer)
    nums = re.findall(r"\d+(?:[.,]\d+)?", answer)
    if not nums:
        return []
    main = max(nums, key=lambda s: len(s.replace(",", "").replace(".", "")))
    base = float(main.replace(",", "."))

    def fmt(v):
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        return ("%.3f" % v).rstrip("0").rstrip(".").replace(".", ",")

    is_count = bool(re.search(r"санат|топ|класс", answer.lower()))
    cands = ([base + 1, base - 1, base + 2, base * 2, base + 3]
             if is_count or (base == int(base) and base <= 12)
             else [base * f for f in (0.5, 2, 3, 1.5, 5, 0.25)])
    cands = [c for c in cands if c > 0]
    out, seen = [], {main}
    for v in cands:
        s = fmt(v)
        if s not in seen:
            seen.add(s); out.append(answer.replace(main, s, 1))
        if len(out) >= 3:
            break
    return out[:3]


def yesno_distractors(correct):
    low = correct.lower()
    positive = bool(re.search(r"(^иә|^болады|рұқсат етіл(?!мейді)|жүргізіледі|^мүмкін(?! емес))", low))
    pos = ["иә, рұқсат етіледі", "болады", "жүргізіледі"]
    neg = ["жоқ, болмайды", "мүмкін емес", "тыйым салынады", "рұқсат етілмейді"]
    cond = ["уәкілетті органның келісімімен ғана", "тек ерекше жағдайларда рұқсат етіледі"]
    pool = (neg + cond) if positive else (pos + cond)
    pool = [o for o in pool if o.lower() not in low and low not in o.lower()]
    random.shuffle(pool)
    return pool[:3]


def main():
    # --- блок A ---
    A = json.load(open("questions.json", encoding="utf-8"))
    # --- метаданные блока B (тип, теги) из русской сборки ---
    ru = json.load(open("questions_full_ru_mcq.json", encoding="utf-8"))
    bmeta = {q["number"]: q for q in ru if q["scheme"] == "B"}
    # --- переводы блока B ---
    kk = {}
    for fn in sorted(glob.glob("_translate/b_chunk_*_kk.json")):
        for item in json.load(open(fn, encoding="utf-8")):
            kk[item["number"]] = item
    missing = [n for n in range(1, 148) if n not in kk]
    if missing:
        print("ВНИМАНИЕ: нет перевода для номеров:", missing)

    # собрать черновые записи блока B (без вариантов) для пула
    B = []
    for n in range(1, 148):
        if n not in kk:
            continue
        meta = bmeta[n]
        tags_kk = [RU2KK.get(t, t) for t in meta["tags"]]
        B.append({
            "scheme": "B", "number": n,
            "q": kk[n]["q_kk"].strip(),
            "answer": kk[n]["answer_kk"].strip(),
            "tags": tags_kk, "type": meta["type"],
        })

    # пул всех казахских правильных ответов (A + B) для дистракторов
    pool = [{"answer": o["text"], "tags": a["tags"], "type": a["type"]}
            for a in A for o in a["options"] if o["correct"]]
    pool += [{"answer": b["answer"], "tags": b["tags"], "type": b["type"]} for b in B]

    def pick_similar(ans, tags, typ, n=3):
        cand = [x for x in pool if x["type"] == typ and x["answer"] and x["answer"] != ans]
        same = [x for x in cand if set(x["tags"]) & set(tags)]
        L = len(ans)
        same.sort(key=lambda x: abs(len(x["answer"]) - L))
        other = [x for x in cand if x not in same]
        other.sort(key=lambda x: abs(len(x["answer"]) - L))
        out, used = [], set()
        for x in same + other:
            if x["answer"] not in used:
                used.add(x["answer"]); out.append(x["answer"])
            if len(out) >= n:
                break
        return out

    for b in B:
        correct = b["answer"]
        if b["type"] == "numeric":
            dis = num_distractors(correct)
            if len(dis) < 3:
                dis += pick_similar(correct, b["tags"], b["type"], 3 - len(dis))
        elif b["type"] == "yesno":
            dis = yesno_distractors(correct)
        else:
            dis = pick_similar(correct, b["tags"], b["type"], 3)
        seen, uniq = {correct}, []
        for d in dis:
            if d and d not in seen:
                seen.add(d); uniq.append(d)
        if len(uniq) < 3:
            for x in pick_similar(correct, b["tags"], b["type"], 12):
                if x not in seen:
                    seen.add(x); uniq.append(x)
                if len(uniq) >= 3:
                    break
        opts = [{"text": correct, "correct": True}] + [{"text": d, "correct": False} for d in uniq[:3]]
        random.shuffle(opts)
        b["options"] = opts
        b["explanation"] = correct

    # --- объединить: A (как есть) + B ---
    out = []
    gid = 0
    for a in A:
        gid += 1
        out.append({"id": gid, "scheme": "A", "number": a["id"],
                    "q": a["q"], "tags": a["tags"], "type": a["type"],
                    "options": a["options"], "explanation": a["explanation"]})
    for b in B:
        gid += 1
        out.append({"id": gid, "scheme": "B", "number": b["number"],
                    "q": b["q"], "tags": b["tags"], "type": b["type"],
                    "options": b["options"], "explanation": b["explanation"]})

    json.dump(out, open("questions_full_kk.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open("questions.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTIONS = ")
        json.dump(out, f, ensure_ascii=False)
        f.write(";\n")

    bad = [q["id"] for q in out if len(q["options"]) != 4 or sum(o["correct"] for o in q["options"]) != 1]
    print("Всего:", len(out), "| блок A:", sum(1 for q in out if q['scheme']=='A'),
          "| блок B:", sum(1 for q in out if q['scheme']=='B'))
    print("Дефект вариантов:", bad or "нет")
    print("Типы:", dict(Counter(q["type"] for q in out)))
    tc = Counter(t for q in out for t in q["tags"])
    print("Тегов:", len(tc))


if __name__ == "__main__":
    main()
