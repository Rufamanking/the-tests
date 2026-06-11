from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

import pdfplumber
import requests
import urllib3
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Тест  общий тут.pdf"
OUT = ROOT / "_normative_audit"

DOCUMENTS = {
    "Z1600000442": ("Закон РК «Об использовании атомной энергии»", "https://adilet.zan.kz/rus/docs/Z1600000442"),
    "Z980000219": ("Закон РК «О радиационной безопасности населения»", "https://adilet.zan.kz/rus/docs/Z980000219_"),
    "V2000021822": ("Санитарные правила по обеспечению радиационной безопасности, № ҚР ДСМ-275/2020", "https://adilet.zan.kz/rus/docs/V2000021822"),
    "V2200029292": ("Санитарные правила для радиационно-опасных объектов, № ҚР ДСМ-90", "https://adilet.zan.kz/rus/docs/V2200029292"),
    "V2200029012": ("Гигиенические нормативы к обеспечению радиационной безопасности, № ҚР ДСМ-71", "https://adilet.zan.kz/rus/docs/V2200029012"),
    "V2100022905": ("Правила транспортировки ЯМ, РАВ и РАО, 2021", "https://adilet.zan.kz/rus/docs/V2100022905"),
    "V1600013458": ("Правила государственного учета источников ионизирующего излучения, № 59", "https://adilet.zan.kz/rus/docs/V1600013458"),
    "V1600013470": ("Правила государственного учета ядерных материалов, № 44", "https://adilet.zan.kz/rus/docs/V1600013470"),
    "V1600013498": ("Правила физической защиты ядерных материалов и ядерных установок, № 40", "https://adilet.zan.kz/rus/docs/V1600013498"),
    "V1600013468": ("Правила аттестации персонала на объектах использования атомной энергии, № 12", "https://adilet.zan.kz/rus/docs/V1600013468"),
    "V2100022501": ("Уровни изъятия для ЯМ, РВ и электрофизических установок, № 116", "https://adilet.zan.kz/rus/docs/V2100022501"),
    "V2300033266": ("Правила организации инспекций МАГАТЭ, 2023", "https://adilet.zan.kz/rus/docs/V2300033266"),
    "V1600013537": ("Правила организации сбора, хранения и захоронения радиоактивных отходов, № 39", "https://adilet.zan.kz/rus/docs/V1600013537"),
    "V2200028081": ("Правила обращения с радиоактивными отходами", "https://adilet.zan.kz/rus/docs/V2200028081"),
    "U2500000861": ("Положение об Агентстве РК по атомной энергии", "https://adilet.zan.kz/rus/docs/U2500000861"),
    "V2600038717": ("Изменения в приказы в сфере атомной энергии, июнь 2026", "https://adilet.zan.kz/rus/docs/V2600038717"),
}

NUMBERED_RE = re.compile(r"^\s*(\d+)\s*([.)])\s*")
ANSWER_RE = re.compile(r"^\s*Ответ\s*:?\s*", re.I)


def clean(line: str) -> str:
    line = line.replace("\u001f", "").replace("\u00a0", " ")
    line = re.sub(r"\s+", " ", line).strip()
    line = re.sub(r"\s+([,.;:?!])", r"\1", line)
    return line


def extract_lines() -> list[str]:
    lines = []
    with pdfplumber.open(SOURCE) as pdf:
        for page_no, page in enumerate(pdf.pages, 1):
            text = page.extract_text(x_tolerance=1, y_tolerance=3) or ""
            for raw in text.splitlines():
                line = clean(raw)
                if not line:
                    continue
                inline = re.search(r"\s+Ответ\s*:\s*", line, re.I)
                if inline:
                    before = line[: inline.start()].strip()
                    after = "Ответ: " + line[inline.end() :].strip()
                    if before:
                        lines.append(before)
                    lines.append(after)
                else:
                    lines.append(line)
    return lines


def is_new(line: str, current: str) -> bool:
    if not current or ANSWER_RE.match(line) or NUMBERED_RE.match(line):
        return True
    if current.endswith("?"):
        return True
    return False


def structure(lines: list[str]) -> list[dict]:
    raw_blocks = []
    current = ""
    for line in lines:
        if is_new(line, current):
            if current:
                raw_blocks.append(current)
            current = line
        elif current.endswith("-"):
            current = current[:-1] + line
        else:
            current += " " + line
    if current:
        raw_blocks.append(current)

    blocks = []
    in_answer = False
    previous_question_number = None
    previous_kind = ""
    previous_text = ""
    for text in raw_blocks:
        if re.fullmatch(r"\d+\s*[.)]", text):
            continue
        numbered = NUMBERED_RE.match(text)
        if ANSWER_RE.match(text):
            kind = "answer"
            in_answer = True
        elif numbered:
            number = int(numbered.group(1))
            if previous_kind == "question" and number == 1 and previous_text.endswith(":"):
                kind = "answer_continuation"
                in_answer = True
            elif previous_question_number is not None and number == previous_question_number + 1:
                kind = "question"
                in_answer = False
                previous_question_number = number
            elif not in_answer or "?" in text or (
                previous_question_number is not None
                and number >= previous_question_number
                and len(text) > 90
            ):
                kind = "question"
                in_answer = False
                previous_question_number = number
            else:
                kind = "answer_continuation"
        elif in_answer:
            kind = "answer_continuation"
        elif previous_kind == "question":
            kind = "answer"
            in_answer = True
        else:
            kind = "question" if text.endswith("?") else "body"
        blocks.append({"kind": kind, "text": text})
        previous_kind = kind
        previous_text = text
    return blocks


def question_answer_pairs(blocks: list[dict]) -> list[dict]:
    pairs = []
    current = None
    for index, block in enumerate(blocks, 1):
        if block["kind"] == "question":
            if current:
                pairs.append(current)
            current = {
                "first_block": index,
                "question": block["text"],
                "answer_blocks": [],
            }
        elif current and block["kind"].startswith("answer"):
            current["answer_blocks"].append(block["text"])
    if current:
        pairs.append(current)
    for pair in pairs:
        pair["answer"] = " ".join(pair.pop("answer_blocks"))
        pair["normalized_question"] = normalize_question(pair["question"])
    return pairs


def normalize_question(text: str) -> str:
    text = re.sub(r"^\s*\d+\s*[.)]\s*", "", text)
    text = text.lower().replace("ё", "е")
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def unique_pairs(pairs: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for pair in pairs:
        groups[pair["normalized_question"]].append(pair)
    result = []
    for key, values in groups.items():
        result.append(
            {
                "id": len(result) + 1,
                "question": values[0]["question"],
                "answer": values[0]["answer"],
                "occurrences": [v["first_block"] for v in values],
                "answer_variants": sorted({v["answer"] for v in values}),
            }
        )
    return result


def download_documents() -> list[dict]:
    urllib3.disable_warnings()
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0"
    docs = []
    corpus_dir = OUT / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)
    for code, (title, url) in DOCUMENTS.items():
        response = session.get(url, timeout=120, verify=False)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        container = soup.select_one(".container_gamma.text")
        text = container.get_text("\n", strip=True) if container else soup.get_text("\n", strip=True)
        text = re.sub(r"\n{3,}", "\n\n", text)
        path = corpus_dir / f"{code}.txt"
        path.write_text(text, encoding="utf-8")
        docs.append({"code": code, "title": title, "url": url, "chars": len(text)})
        print(code, len(text))
    return docs


def main() -> None:
    OUT.mkdir(exist_ok=True)
    blocks = structure(extract_lines())
    pairs = question_answer_pairs(blocks)
    unique = unique_pairs(pairs)
    docs = download_documents()
    (OUT / "blocks.json").write_text(json.dumps(blocks, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "pairs.json").write_text(json.dumps(pairs, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "unique_questions.json").write_text(json.dumps(unique, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "documents.json").write_text(json.dumps(docs, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"blocks={len(blocks)} pairs={len(pairs)} unique={len(unique)} docs={len(docs)}")


if __name__ == "__main__":
    main()
