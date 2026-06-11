# -*- coding: utf-8 -*-
"""
Парсер исходного теста (docx) -> questions.json.
Для каждого вопроса генерируются 4 варианта (1 верный + 3 правдоподобных
дистрактора) с учётом темы и длины ответа, проставляются теги.
"""
import re, sys, io, json, random, zipfile, html

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
random.seed(20260611)

SRC = 'Радиациялық және ядролық қауіпсіздік бойынша тест (қазақша).docx'


# ---------- 1. извлечение чистого текста из docx ----------
def extract_text():
    z = zipfile.ZipFile(SRC)
    xml = z.read('word/document.xml').decode('utf-8')
    xml = xml.replace('</w:p>', '\n').replace('</w:tr>', '\n')
    text = re.sub(r'<[^>]+>', '', xml)
    text = html.unescape(text)
    return [l.strip() for l in text.split('\n')]


# ---------- 2. разбор на вопросы (строго последовательная нумерация) ----------
def parse(lines):
    expected, qs, cur = 1, [], None
    for l in lines:
        m = re.match(r'^(\d+)\)\s*(.*)', l)
        if m and int(m.group(1)) == expected:
            if cur:
                qs.append(cur)
            cur = {'id': expected, 'q': m.group(2).strip(), 'ans_lines': []}
            expected += 1
        elif cur is not None and l:
            cur['ans_lines'].append(l)
    if cur:
        qs.append(cur)
    for q in qs:
        a = ' '.join(q['ans_lines'])
        a = re.sub(r'^Жауап:\s*', '', a).strip()
        a = re.sub(r'\s+', ' ', a)
        q['answer'] = a
    return qs


# ---------- 3. теги по ключевым словам ----------
TAG_RULES = [
    ('Тасымалдау',            r'тасымалда|көлік|жүк|жөнелт|маршрут|тиеу|түсіру'),
    ('Қаптама мен контейнер', r'қаптама|контейнер|орам|пакет|комплект'),
    ('Радиоактивті қалдықтар', r'қалдық|көму|кәдеге жарат'),
    ('Дозалар мен өлшемдер',  r'мкзв|мзв|зв|доза|белсенділік|сәулелену деңгей|бэр|грей|гр '),
    ('Заңнама мен рұқсат',    r'заң|уәкілетті орган|лицензи|рұқсат|тыйым|есеп|мерзім|нормативт|министрлік'),
    ('Физикалық қорғау',      r'физикалық қорғау|қауіпсіздік|шабуыл|күзет|қорғау шара'),
    ('Авариялар',             r'авари|апат|жазатайым|инцидент|оқыс оқиға'),
    ('Иондаушы сәулелену көздері', r'иондаушы|сәулелену көз|электрофизикалық|рентген|үдеткіш'),
    ('Ядролық материалдар',   r'ядролық материал|уран|плутоний|байыт|ядролық қондырғы'),
    ('Терминдер мен анықтамалар', r'дегеніміз не|деген не|деп нені'),
    ('Радиациялық қондырғылар', r'қондырғы|санат|пайдаланудан шығар|реактор'),
    ('Радиоизотопты құрылғылар', r'радиоизотопт|стационарлық|портативт'),
    ('Персонал мен денсаулық', r'персонал|денсаулық|медициналық|жұмыскер|маман'),
    ('Радиациялық бақылау',   r'бақылау|мониторинг|өлшеу|дозиметр'),
    ('Уран өндірісі',         r'уран өнім|ұңғымалық|шаймалау|полигон|кен'),
]


def assign_tags(q):
    text = (q['q'] + ' ' + q['answer']).lower()
    tags = [name for name, pat in TAG_RULES if re.search(pat, text)]
    if not tags:
        tags = ['Жалпы ережелер']
    return tags


# ---------- 4. классификация ответа ----------
NUM_RE = re.compile(r'\d')
UNIT_RE = re.compile(
    r'(мкЗв/сағ|мЗв/сағ|мкЗв/жыл|мЗв/жыл|Зв/жыл|мкЗв|мЗв|Зв|'
    r'м-ден|метр| м\.| м | см| мм|'
    r'күн|жыл|ай|сағат|апта|тәулік|'
    r'санат|топ|%|кэв|кэВ|МэВ)')


def classify(q):
    a = q['answer']
    low = a.lower()
    if len(a) <= 70 and re.search(r'(мүмкін емес|болмайды|тыйым салын|рұқсат етілмейді)'
                                  r'|^(иә|жоқ|болады|мүмкін|рұқсат)', low):
        return 'yesno'
    if len(a) <= 90 and NUM_RE.search(a) and UNIT_RE.search(a):
        return 'numeric'
    if re.search(r'дегеніміз не|деген не', q['q'].lower()):
        return 'definition'
    if len(a) <= 80:
        return 'short'
    return 'long'


# ---------- 5. генерация числовых дистракторов ----------
def num_distractors(answer):
    """Меняем числа в ответе на правдоподобные соседние значения."""
    nums = re.findall(r'\d+(?:[.,]\d+)?', answer)
    if not nums:
        return []
    # берём самое «значимое» (последнее крупное) число как опорное
    main = max(nums, key=lambda s: len(s.replace(',', '').replace('.', '')))
    base = float(main.replace(',', '.'))

    def fmt(val):
        if abs(val - round(val)) < 1e-9:
            return str(int(round(val)))
        return ('%.3f' % val).rstrip('0').rstrip('.').replace('.', ',')

    # счётчики (санат/топ/класс) и небольшие целые — соседние целые значения,
    # без неправдоподобных «×10»
    is_count = bool(re.search(r'санат|топ|класс|түр', answer.lower()))
    if (is_count or (base == int(base) and base <= 12)):
        cands = [base + 1, base - 1, base + 2, base * 2, base + 3]
        cands = [c for c in cands if c > 0]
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


POS_RE = re.compile(r'(^иә|^болады|^рұқсат етіл(?!мейді)|жүргізіледі|^мүмкін(?! емес)|рұқсат етіледі)')
NEG_RE = re.compile(r'(^жоқ|болмайды|мүмкін емес|тыйым салын|рұқсат етілмейді|жүргізілмейді)')


def yesno_distractors(correct):
    """Дистракторы противоположной/нейтральной полярности, без синонимов
    правильного ответа (чтобы не было двусмысленности)."""
    low = correct.lower()
    positive = bool(POS_RE.search(low))
    pos_opts = ['иә, рұқсат етіледі', 'болады', 'жүргізіледі']
    neg_opts = ['жоқ, болмайды', 'мүмкін емес', 'тыйым салынады', 'рұқсат етілмейді']
    cond_opts = ['уәкілетті органның келісімімен ғана', 'тек ерекше жағдайларда рұқсат етіледі']
    if positive:
        pool = neg_opts + cond_opts
    else:
        pool = pos_opts + cond_opts
    # убираем варианты, совпадающие/слишком близкие к правильному
    pool = [o for o in pool if o.lower() not in low and low not in o.lower()]
    random.shuffle(pool)
    return pool[:3]


# ---------- 6. сборка ----------
def build():
    lines = extract_text()
    qs = parse(lines)
    for q in qs:
        q['tags'] = assign_tags(q)
        q['type'] = classify(q)

    # пулы ответов по типу и по тегу — для подбора похожих дистракторов
    by_type = {}
    for q in qs:
        by_type.setdefault(q['type'], []).append(q)

    def pick_similar(q, n=3):
        """Дистракторы из ответов того же типа, желательно той же темы,
        близкой длины."""
        cand = [x for x in qs if x['id'] != q['id'] and x['type'] == q['type']]
        same_tag = [x for x in cand if set(x['tags']) & set(q['tags'])]
        L = len(q['answer'])
        # сортируем по близости длины -> правдоподобность (не выдаёт длиной)
        same_tag.sort(key=lambda x: abs(len(x['answer']) - L))
        other = [x for x in cand if x not in same_tag]
        other.sort(key=lambda x: abs(len(x['answer']) - L))
        ordered = same_tag + other
        out, used = [], set()
        for x in ordered:
            a = x['answer']
            if a and a != q['answer'] and a not in used:
                used.add(a)
                out.append(a)
            if len(out) >= n:
                break
        return out

    for q in qs:
        correct = q['answer']
        distract = []
        if q['type'] == 'numeric':
            distract = num_distractors(correct)
            if len(distract) < 3:
                distract += pick_similar(q, 3 - len(distract))
        elif q['type'] == 'yesno':
            distract = yesno_distractors(correct)
        else:  # definition, short, long
            distract = pick_similar(q, 3)

        # подчистка и гарантия 3 уникальных дистракторов
        distract = [d for d in distract if d and d != correct]
        seen = {correct}
        uniq = []
        for d in distract:
            if d not in seen:
                seen.add(d)
                uniq.append(d)
        # добор, если не хватило
        if len(uniq) < 3:
            for x in pick_similar(q, 8):
                if x not in seen:
                    seen.add(x)
                    uniq.append(x)
                if len(uniq) >= 3:
                    break
        distract = uniq[:3]

        options = [{'text': correct, 'correct': True}] + \
                  [{'text': d, 'correct': False} for d in distract]
        random.shuffle(options)
        q['options'] = options

    # финальная структура
    out = []
    for q in qs:
        out.append({
            'id': q['id'],
            'q': q['q'],
            'tags': q['tags'],
            'type': q['type'],
            'options': q['options'],
            'explanation': q['answer'],
        })

    with open('questions.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    # questions.js — чтобы работало и локально (file://), и на GitHub Pages
    with open('questions.js', 'w', encoding='utf-8') as f:
        f.write('window.QUESTIONS = ')
        json.dump(out, f, ensure_ascii=False)
        f.write(';\n')

    # отчёт
    from collections import Counter
    tcnt = Counter(t for q in out for t in q['tags'])
    typecnt = Counter(q['type'] for q in out)
    print('Вопросов:', len(out))
    print('Типы:', dict(typecnt))
    print('Теги:')
    for t, c in tcnt.most_common():
        print('  %-30s %d' % (t, c))
    bad = [q['id'] for q in out if len(q['options']) != 4]
    print('С неполными вариантами:', bad if bad else 'нет')


if __name__ == '__main__':
    build()
