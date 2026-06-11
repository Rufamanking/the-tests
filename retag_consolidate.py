# -*- coding: utf-8 -*-
"""
Консолидация и оптимизация тегов для questions_full_kk.json.
  • объединяет близкие теги в единую каноническую базу (17 -> 12);
  • ограничивает количество тегов на вопрос (<=3), отбрасывая самые общие;
  • перезаписывает questions_full_kk.json и questions.js.
"""
import json, sys, io
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# слияние мелких/дублирующих тегов в канонические
MERGE = {
    "Уран өндірісі": "Ядролық материалдар",
    "Радиоизотопты құрылғылар": "Иондаушы сәулелену көздері",
    "Қаптама мен контейнер": "Тасымалдау",
    "МАГАТЭ және кепілдіктер": "Радиациялық бақылау",
}

# приоритет «специфичности»: при превышении лимита первыми отбрасываем
# самые общие теги (больший rank = отбрасывается раньше)
GENERIC_RANK = {
    "Жалпы ережелер": 100,
    "Заңнама мен рұқсат": 90,
    "Дозалар мен өлшемдер": 60,
    "Радиациялық бақылау": 55,
    "Терминдер мен анықтамалар": 50,
}
MAX_TAGS = 3


def canon(tags):
    seen, out = set(), []
    for t in tags:
        t = MERGE.get(t, t)
        if t not in seen:
            seen.add(t); out.append(t)
    return out


def cap(tags):
    if len(tags) <= MAX_TAGS:
        return tags
    # сортируем по «специфичности» (общие — в конец), сохраняя порядок при равенстве
    ranked = sorted(enumerate(tags), key=lambda it: (GENERIC_RANK.get(it[1], 0), it[0]))
    keep = [t for _, t in ranked[:MAX_TAGS]]
    # вернуть в исходном порядке
    return [t for t in tags if t in keep]


def main():
    qs = json.load(open("questions_full_kk.json", encoding="utf-8"))
    before = Counter(t for q in qs for t in q["tags"])
    per_before = [len(q["tags"]) for q in qs]
    for q in qs:
        q["tags"] = cap(canon(q["tags"])) or ["Жалпы ережелер"]
    after = Counter(t for q in qs for t in q["tags"])
    per_after = [len(q["tags"]) for q in qs]

    json.dump(qs, open("questions_full_kk.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open("questions.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTIONS = ")
        json.dump(qs, f, ensure_ascii=False)
        f.write(";\n")

    print("Тегов было:", len(before), "-> стало:", len(after))
    print("Макс. тегов на вопрос: было", max(per_before), "-> стало", max(per_after),
          "| среднее %.2f -> %.2f" % (sum(per_before)/len(qs), sum(per_after)/len(qs)))
    print("\nИтоговая теговая база:")
    for t, c in after.most_common():
        print("  %-30s %d" % (t, c))


if __name__ == "__main__":
    main()
