# -*- coding: utf-8 -*-
"""
Очистка нормативного аудита: устранение завышения числа вопросов.

Исходный парсер (build_normative_audit.py) ошибочно повышал подпункты
многострочных ответов до уровня отдельных «вопросов». В результате
pairs=412 / unique=360 / audit=336 вместо реальных вопросов.

Тест «общий» содержит ДВА блока:
  • блок A — нумерация «N)», вопросы 1..179;
  • блок B — нумерация «N.», вопросы 1..147.
Итого 326 номеров, ~24 дублируются по смыслу между блоками (~302 уникальных).

Скрипт строит чистый список вопросов (канонический вопрос на каждый
(схема, номер)) и перезаписывает unique_questions.json, сохранив оригиналы
в _inflated_backup/. После этого нужно перезапустить match_normative_answers.py.
"""
import json, re, sys, io, shutil
from collections import defaultdict
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

AUDIT = Path(__file__).resolve().parent / "_normative_audit"
BACKUP = AUDIT / "_inflated_backup"

QWORDS = ("что", "как", "какой", "какие", "каким", "каков", "когда", "где",
          "сколько", "чем", "кто", "зачем", "почему", "дайте", "определите",
          "назовите", "перечислите", "укажите", "опишите", "в каких",
          "на что", "относится", "это", "кем", "за сколько")


def scheme_num(q):
    m = re.match(r"^\s*(\d+)\)", q)
    if m:
        return "A", int(m.group(1))
    m = re.match(r"^\s*(\d+)\.", q)
    if m:
        return "B", int(m.group(1))
    return None, None


def body(q):
    return re.sub(r"^\s*\d+\s*[.)]\s*", "", q).strip()


def q_score(q):
    """Насколько строка похожа на настоящий вопрос (а не фрагмент ответа)."""
    t = body(q).lower()
    s = 0
    if t.endswith("?"):
        s += 5
    if t.endswith(":"):
        s += 2
    if any(t.startswith(w) for w in QWORDS):
        s += 3
    s += min(len(q), 200) / 1000.0  # лёгкий тай-брейк по длине
    return s


def main():
    pairs = json.loads((AUDIT / "pairs.json").read_text(encoding="utf-8"))

    # допустимые диапазоны номеров для каждого блока
    LIMITS = {"A": 179, "B": 147}

    groups = defaultdict(list)
    dropped_no_scheme = 0
    dropped_out_of_range = 0
    for p in pairs:
        sch, num = scheme_num(p["question"])
        if sch is None:
            dropped_no_scheme += 1
            continue
        if num < 1 or num > LIMITS[sch]:
            dropped_out_of_range += 1
            continue
        groups[(sch, num)].append(p)

    # канонический вопрос на каждый (схема, номер)
    clean = []
    leaks = 0
    for (sch, num), items in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        items_sorted = sorted(items, key=lambda it: q_score(it["question"]), reverse=True)
        canon = items_sorted[0]
        leaks += len(items) - 1
        clean.append({
            "scheme": sch,
            "number": num,
            "question": canon["question"],
            "answer": canon["answer"],
            "duplicate_rows_removed": len(items) - 1,
        })

    # пометка дубликатов по смыслу между блоками
    def norm(q):
        return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", body(q).lower())).strip()
    seen = {}
    for c in clean:
        n = norm(c["question"])
        if n in seen:
            c["cross_block_duplicate_of"] = seen[n]
        else:
            seen[n] = "%s%d" % (c["scheme"], c["number"])
            c["cross_block_duplicate_of"] = None

    # присвоить сквозной id и привести к формату, который ждёт матчер
    unique = []
    for i, c in enumerate(clean, 1):
        unique.append({
            "id": i,
            "scheme": c["scheme"],
            "number": c["number"],
            "question": c["question"],
            "answer": c["answer"],
            "occurrences": [c["number"]],
            "answer_variants": [c["answer"]],
            "cross_block_duplicate_of": c["cross_block_duplicate_of"],
        })

    # бэкап оригиналов
    BACKUP.mkdir(exist_ok=True)
    for f in ("pairs.json", "unique_questions.json", "audit_results.json",
              "audit_summary.json", "audit_deliverable.json"):
        src = AUDIT / f
        if src.exists() and not (BACKUP / f).exists():
            shutil.copy2(src, BACKUP / f)

    (AUDIT / "unique_questions.json").write_text(
        json.dumps(unique, ensure_ascii=False, indent=2), encoding="utf-8")

    dups = sum(1 for c in clean if c["cross_block_duplicate_of"])
    a = sum(1 for c in clean if c["scheme"] == "A")
    b = sum(1 for c in clean if c["scheme"] == "B")
    print("Исходных pairs:", len(pairs))
    print("Отброшено строк без схемы нумерации:", dropped_no_scheme)
    print("Отброшено строк с номером вне диапазона:", dropped_out_of_range)
    print("Убрано строк-фрагментов (повторы номера):", leaks)
    print("--- ЧИСТЫЙ НАБОР ---")
    print("Блок A (N)):", a)
    print("Блок B (N.):", b)
    print("Всего номеров:", len(clean))
    print("Дубликаты по смыслу между блоками:", dups)
    print("Уникальных по смыслу:", len(clean) - dups)
    print("\nunique_questions.json перезаписан. Запусти: python match_normative_answers.py")


if __name__ == "__main__":
    main()
