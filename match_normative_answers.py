from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / "_normative_audit"

STOPWORDS = {
    "а", "без", "более", "бы", "быть", "в", "во", "все", "для", "до", "его",
    "ее", "если", "и", "из", "или", "их", "к", "как", "какие", "какой", "кем",
    "ко", "когда", "который", "ли", "на", "над", "не", "но", "о", "об", "от",
    "по", "под", "при", "с", "со", "так", "такое", "то", "у", "чем", "что", "это",
    "является", "республики", "казахстан", "рк", "ответ",
}

OBSOLETE_MARKERS = {
    "№ 260": "Приказ № 260 утратил силу; действует приказ № ҚР ДСМ-90 от 25.08.2022.",
    "ДСМ-97": "Приказ № ҚР ДСМ-97 утратил силу; действует № ҚР ДСМ-275/2020.",
    "№ 75": "Отдельные транспортные правила № 75 утратили силу; действуют единые правила № 183 от 28.05.2021.",
    "№ 76": "Отдельные транспортные правила № 76 утратили силу; действуют единые правила № 183 от 28.05.2021.",
    "№ 227": "Правила инспекций МАГАТЭ обновлены приказом 2023 года (регистрация № 33266).",
}

TITLE_BY_CODE = {
    item["code"]: item
    for item in json.loads((AUDIT / "documents.json").read_text(encoding="utf-8"))
}


def normalize(text: str) -> str:
    text = text.lower().replace("ё", "е").replace("–", "-").replace("—", "-")
    text = re.sub(r"^\s*ответ\s*:?\s*", "", text)
    text = re.sub(r"^\s*\d+\s*[.)]\s*", "", text)
    text = re.sub(r"([а-я])-(?=[а-я])", r"\1", text)
    text = re.sub(r"[^\w%/.,+-]+", " ", text, flags=re.UNICODE)
    text = re.sub(r"\s+", " ", text).strip(" .,")
    return text


def tokens(text: str) -> list[str]:
    return [
        token
        for token in re.findall(r"[a-zа-яәіңғүұқөһ0-9]+(?:[.,]\d+)?", normalize(text))
        if (len(token) > 1 or token.isdigit()) and token not in STOPWORDS
    ]


def build_chunks(text: str) -> list[str]:
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    chunks: list[str] = []
    for index in range(len(lines)):
        total = ""
        for width in range(1, 7):
            if index + width > len(lines):
                break
            total = f"{total} {lines[index + width - 1]}".strip()
            if len(total) <= 1800:
                chunks.append(total)
            else:
                break
    return chunks


def excerpt(text: str, terms: list[str], limit: int = 800) -> str:
    normalized = normalize(text)
    positions = [normalized.find(term) for term in terms if len(term) > 3 and normalized.find(term) >= 0]
    start = max(0, (min(positions) if positions else 0) - 120)
    result = text[start : start + limit].strip()
    return result + ("…" if start + limit < len(text) else "")


def main() -> None:
    questions = json.loads((AUDIT / "unique_questions.json").read_text(encoding="utf-8"))

    chunks_by_code: dict[str, list[dict]] = {}
    inverted: dict[str, list[tuple[str, int]]] = defaultdict(list)
    doc_frequency: Counter[str] = Counter()
    total_chunks = 0

    for code in TITLE_BY_CODE:
        if code == "V2600038717":
            continue
        text = (AUDIT / "corpus" / f"{code}.txt").read_text(encoding="utf-8")
        records = []
        seen_tokens = set()
        for chunk in build_chunks(text):
            norm = normalize(chunk)
            chunk_tokens = set(tokens(chunk))
            if not chunk_tokens:
                continue
            record = {"text": chunk, "norm": norm, "tokens": chunk_tokens}
            records.append(record)
            for token in chunk_tokens:
                inverted[token].append((code, len(records) - 1))
                seen_tokens.add(token)
        for token in seen_tokens:
            doc_frequency[token] += 1
        chunks_by_code[code] = records
        total_chunks += len(records)

    results = []
    status_counts = Counter()
    for item in questions:
        question = item["question"]
        answer = item["answer"]
        if not answer.strip():
            continue
        q_tokens = set(tokens(question))
        a_tokens = set(tokens(answer))
        all_tokens = q_tokens | a_tokens

        candidates: Counter[tuple[str, int]] = Counter()
        answer_candidates: Counter[tuple[str, int]] = Counter()
        question_candidates: Counter[tuple[str, int]] = Counter()
        for token in a_tokens:
            weight = 1.0 / (1.0 + math.log1p(len(inverted.get(token, []))))
            for key in inverted.get(token, []):
                answer_candidates[key] += 3.0 * weight
        for token in q_tokens:
            weight = 1.0 / (1.0 + math.log1p(len(inverted.get(token, []))))
            for key in inverted.get(token, []):
                question_candidates[key] += weight
        for key, value in answer_candidates.most_common(220):
            candidates[key] += value
        for key, value in question_candidates.most_common(120):
            candidates[key] += value

        ranked = []
        for (code, index), _ in candidates.most_common(300):
            record = chunks_by_code[code][index]
            ct = record["tokens"]
            answer_recall = len(a_tokens & ct) / max(1, len(a_tokens))
            question_recall = len(q_tokens & ct) / max(1, len(q_tokens))
            answer_precision = len(a_tokens & ct) / max(1, len(ct))
            seq = SequenceMatcher(None, normalize(answer), record["norm"]).ratio()
            exact = bool(normalize(answer)) and normalize(answer) in record["norm"]
            score = (
                0.52 * answer_recall
                + 0.18 * question_recall
                + 0.12 * answer_precision
                + 0.18 * seq
                + (0.28 if exact else 0)
            )
            ranked.append((score, exact, answer_recall, question_recall, code, record))
        ranked.sort(key=lambda row: row[0], reverse=True)
        best = ranked[0] if ranked else (0, False, 0, 0, "", {"text": "", "norm": ""})
        score, exact, answer_recall, question_recall, code, record = best

        obsolete_notes = []
        combined = question + " " + answer
        for marker, note in OBSOLETE_MARKERS.items():
            if marker.lower() in combined.lower():
                obsolete_notes.append(note)
        if (
            "министерств" in answer.lower()
            and "энергетик" in answer.lower()
            and ("уполномоч" in question.lower() or "компетенц" in question.lower())
        ):
            obsolete_notes.append(
                "Актуальный уполномоченный орган — Агентство Республики Казахстан по атомной энергии."
            )

        if obsolete_notes:
            status = "Требует исправления"
        elif exact and answer_recall >= 0.92:
            status = "Подтверждено"
        elif answer_recall >= 0.82 and score >= 0.67:
            status = "Подтверждено по смыслу"
        elif answer_recall >= 0.60 and score >= 0.48:
            status = "Частичное совпадение"
        else:
            status = "Нужна ручная проверка"

        # A short answer can be valid while embedded in a larger official sentence.
        if len(a_tokens) <= 8 and answer_recall >= 0.86 and question_recall >= 0.24 and not obsolete_notes:
            status = "Подтверждено по смыслу"

        status_counts[status] += 1
        result = {
            **item,
            "status": status,
            "score": round(score, 4),
            "answer_recall": round(answer_recall, 4),
            "question_recall": round(question_recall, 4),
            "source_code": code,
            "source_title": TITLE_BY_CODE.get(code, {}).get("title", ""),
            "source_url": TITLE_BY_CODE.get(code, {}).get("url", ""),
            "source_excerpt": excerpt(record["text"], list(a_tokens | q_tokens)),
            "audit_note": " ".join(obsolete_notes),
        }
        results.append(result)

    (AUDIT / "audit_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (AUDIT / "audit_summary.json").write_text(
        json.dumps(dict(status_counts), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(dict(status_counts), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
