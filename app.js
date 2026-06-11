/* ===== Радиациялық қауіпсіздік тесті — логика + аналитика ===== */
(function () {
  "use strict";

  var Q = window.QUESTIONS || [];
  var LS_LANG = "tt_lang", LS_THEME = "tt_theme", LS_ATT = "tt_attempts_v1";

  /* ---------- i18n ---------- */
  var I = {
    kk: {
      appTitle: "Радиациялық және ядролық қауіпсіздік",
      appSub: "Білімді тексеруге арналған тест · 326 сұрақ",
      homeH: "Қош келдіңіз!",
      homeLead: "Тест радиациялық және ядролық қауіпсіздік бойынша білімді тексереді. Әр сұраққа 4 жауап нұсқасы беріледі. Тест соңында толық талдау, әлсіз тақырыптар мен жауаптар тарихын көресіз.",
      chooseMode: "Режимді таңдаңыз",
      pickTag: "Тақырыпты таңдаңыз",
      countLbl: "Сұрақтар саны",
      shuffleOpt: "Сұрақтар мен нұсқаларды араластыру",
      instantOpt: "Дереу дұрыс жауапты көрсету",
      start: "Тестті бастау", viewStats: "Жалпы статистика",
      quit: "Шығу", next: "Келесі", finish: "Аяқтау",
      correct: "Дұрыс!", incorrect: "Қате.",
      yourAns: "Сіздің жауабыңыз", rightAns: "Дұрыс жауап",
      resH: "Тест аяқталды", resPie: "Дұрыс / қате",
      resTrend: "Нәтижелер динамикасы", resByTag: "Тақырыптар бойынша дәлдік",
      weakH: "Әлсіз тақырыптар", reviewH: "Жауаптар тарихы (осы тест)",
      again: "Қайта өту", retryWeak: "Қателерді қайталау", home: "Басты бет",
      statH: "Жалпы статистика", statLead: "Барлық тапсырылған тесттер бойынша жиынтық деректер.",
      statTrend: "Нәтижелер динамикасы (барлық тесттер)",
      statMastery: "Тақырыптарды меңгеру деңгейі",
      statHist: "Тесттер тарихы",
      export: "JSON экспорт", reset: "Тарихты тазарту",
      footer: "Радиациялық қауіпсіздік тесті",
      score: "Нәтиже", accuracy: "Дәлдік", time: "Уақыт", questions: "Сұрақтар",
      attempts: "Тапсырылған", best: "Үздік", average: "Орташа",
      all: "Барлығы", noData: "Әзірге деректер жоқ. Алғашқы тестті өтіңіз.",
      qof: function (a, b) { return a + " / " + b + " сұрақ"; },
      date: "Күні", mode: "Режим", result: "Нәтиже",
      filterAll: "Барлығы", filterWrong: "Тек қателер", filterRight: "Тек дұрыс",
      modes: {
        full: ["Толық тест", "Барлық 326 сұрақ ретімен"],
        topic: ["Тақырып бойынша", "Бір тақырыпты таңдап жаттығу"],
        quick: ["Жылдам тест", "Кездейсоқ N сұрақ"],
        exam: ["Емтихан режимі", "30 кездейсоқ сұрақ, жауап тек соңында"]
      },
      confirmReset: "Барлық тарихты жою керек пе? Бұл әрекетті қайтару мүмкін емес.",
      noWeak: "Жарайсыз! Әлсіз тақырыптар анықталмады."
    },
    ru: {
      appTitle: "Радиационная и ядерная безопасность",
      appSub: "Тест для проверки знаний · 326 вопросов",
      homeH: "Добро пожаловать!",
      homeLead: "Тест проверяет знания по радиационной и ядерной безопасности. К каждому вопросу — 4 варианта ответа. В конце вы увидите полную аналитику, слабые темы и историю ответов.",
      chooseMode: "Выберите режим",
      pickTag: "Выберите тему",
      countLbl: "Количество вопросов",
      shuffleOpt: "Перемешивать вопросы и варианты",
      instantOpt: "Показывать правильный ответ сразу",
      start: "Начать тест", viewStats: "Общая статистика",
      quit: "Выйти", next: "Далее", finish: "Завершить",
      correct: "Верно!", incorrect: "Неверно.",
      yourAns: "Ваш ответ", rightAns: "Правильный ответ",
      resH: "Тест завершён", resPie: "Верно / неверно",
      resTrend: "Динамика результатов", resByTag: "Точность по темам",
      weakH: "Слабые темы", reviewH: "История ответов (этот тест)",
      again: "Пройти снова", retryWeak: "Повторить ошибки", home: "На главную",
      statH: "Общая статистика", statLead: "Сводные данные по всем пройденным тестам.",
      statTrend: "Динамика результатов (все тесты)",
      statMastery: "Уровень освоения тем",
      statHist: "История тестов",
      export: "Экспорт JSON", reset: "Очистить историю",
      footer: "Тест по радиационной безопасности",
      score: "Результат", accuracy: "Точность", time: "Время", questions: "Вопросы",
      attempts: "Пройдено", best: "Лучший", average: "Средний",
      all: "Все", noData: "Пока нет данных. Пройдите первый тест.",
      qof: function (a, b) { return "Вопрос " + a + " из " + b; },
      date: "Дата", mode: "Режим", result: "Результат",
      filterAll: "Все", filterWrong: "Только ошибки", filterRight: "Только верные",
      modes: {
        full: ["Полный тест", "Все 326 вопросов по порядку"],
        topic: ["По теме", "Тренировка по одной выбранной теме"],
        quick: ["Быстрый тест", "Случайные N вопросов"],
        exam: ["Режим экзамена", "30 случайных вопросов, ответы только в конце"]
      },
      confirmReset: "Удалить всю историю? Это действие необратимо.",
      noWeak: "Отлично! Слабых тем не обнаружено."
    }
  };

  /* Перевод названий тегов KZ -> RU (вопросы всегда на казахском) */
  var TAG_RU = {
    "Тасымалдау": "Транспортировка",
    "Қаптама мен контейнер": "Упаковка и контейнеры",
    "Радиоактивті қалдықтар": "Радиоактивные отходы",
    "Дозалар мен өлшемдер": "Дозы и измерения",
    "Заңнама мен рұқсат": "Законодательство и разрешения",
    "Физикалық қорғау": "Физическая защита",
    "Авариялар": "Аварии",
    "Иондаушы сәулелену көздері": "Источники ИИ",
    "Ядролық материалдар": "Ядерные материалы",
    "Терминдер мен анықтамалар": "Термины и определения",
    "Радиациялық қондырғылар": "Радиационные установки",
    "Радиоизотопты құрылғылар": "Радиоизотопные устройства",
    "Персонал мен денсаулық": "Персонал и здоровье",
    "Радиациялық бақылау": "Радиационный контроль",
    "Уран өндірісі": "Добыча урана",
    "МАГАТЭ және кепілдіктер": "МАГАТЭ и гарантии",
    "Жалпы ережелер": "Общие положения"
  };

  var lang = localStorage.getItem(LS_LANG) || "kk";
  function t(k) { return I[lang][k]; }
  function tag(name) { return lang === "ru" ? (TAG_RU[name] || name) : name; }

  /* ---------- storage ---------- */
  function attempts() {
    try { return JSON.parse(localStorage.getItem(LS_ATT)) || []; }
    catch (e) { return []; }
  }
  function saveAttempt(a) {
    var arr = attempts(); arr.push(a);
    localStorage.setItem(LS_ATT, JSON.stringify(arr));
  }

  /* ---------- helpers ---------- */
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function el(tag, cls, txt) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  }
  function shuffle(a) {
    a = a.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var x = a[i]; a[i] = a[j]; a[j] = x;
    }
    return a;
  }
  function fmtTime(ms) {
    var s = Math.round(ms / 1000), m = Math.floor(s / 60);
    s = s % 60; return m + ":" + (s < 10 ? "0" : "") + s;
  }
  function pct(c, tot) { return tot ? Math.round(100 * c / tot) : 0; }
  function accColor(p) {
    return p >= 80 ? getCss("--ok") : p >= 50 ? getCss("--warn") : getCss("--bad");
  }
  function getCss(v) { return getComputedStyle(document.documentElement).getPropertyValue(v).trim(); }

  /* ---------- screens ---------- */
  function show(id) {
    ["home", "quiz", "results", "stats"].forEach(function (s) {
      $("#" + s).classList.toggle("hidden", s !== id);
    });
    window.scrollTo(0, 0);
  }

  /* ---------- apply language to static labels ---------- */
  function applyI18n() {
    $$("[data-i]").forEach(function (e) {
      var v = t(e.getAttribute("data-i"));
      if (typeof v === "string") e.textContent = v;
    });
    document.documentElement.lang = lang;
    $("#lang-kk").classList.toggle("active", lang === "kk");
    $("#lang-ru").classList.toggle("active", lang === "ru");
  }

  /* ---------- state ---------- */
  var state = null, curMode = "quick";
  var charts = {};
  function destroyCharts(keys) {
    keys.forEach(function (k) { if (charts[k]) { charts[k].destroy(); charts[k] = null; } });
  }

  /* ====================== HOME ====================== */
  function renderHome() {
    // quick stats
    var arr = attempts();
    var box = $("#quickStats"); box.innerHTML = "";
    var best = 0, avg = 0;
    if (arr.length) {
      var ps = arr.map(function (a) { return pct(a.correct, a.total); });
      best = Math.max.apply(null, ps);
      avg = Math.round(ps.reduce(function (x, y) { return x + y; }, 0) / ps.length);
    }
    [[arr.length, t("attempts")], [arr.length ? best + "%" : "—", t("best")],
     [arr.length ? avg + "%" : "—", t("average")], [Q.length, t("questions")]]
      .forEach(function (s) {
        var d = el("div", "stat");
        d.appendChild(el("div", "v", s[0]));
        d.appendChild(el("div", "l", s[1]));
        box.appendChild(d);
      });

    // modes
    var modes = $("#modes"); modes.innerHTML = "";
    Object.keys(I[lang].modes).forEach(function (key) {
      var m = I[lang].modes[key];
      var d = el("div", "mode" + (key === curMode ? " active" : ""));
      d.appendChild(el("div", "mt", m[0]));
      d.appendChild(el("div", "md", m[1]));
      d.onclick = function () { curMode = key; renderHome(); };
      modes.appendChild(d);
    });

    // tag selector
    $("#tagPick").classList.toggle("hidden", curMode !== "topic");
    if (curMode === "topic") {
      var sel = $("#tagSelect"); sel.innerHTML = "";
      allTags().forEach(function (tg) {
        var o = el("option", null, tag(tg) + " (" + countByTag(tg) + ")");
        o.value = tg; sel.appendChild(o);
      });
    }
    // count default per mode
    var c = $("#count");
    if (curMode === "full") { c.value = Q.length; c.disabled = true; }
    else if (curMode === "exam") { c.value = 30; c.disabled = true; }
    else { c.disabled = false; if (+c.value > Q.length) c.value = 20; }
    // exam => answers only at end
    var inst = $("#optInstant");
    if (curMode === "exam") { inst.checked = false; inst.disabled = true; }
    else inst.disabled = false;
  }

  function allTags() {
    var set = {};
    Q.forEach(function (q) { q.tags.forEach(function (tg) { set[tg] = (set[tg] || 0) + 1; }); });
    return Object.keys(set).sort(function (a, b) { return set[b] - set[a]; });
  }
  function countByTag(tg) {
    return Q.filter(function (q) { return q.tags.indexOf(tg) >= 0; }).length;
  }

  /* ====================== QUIZ ====================== */
  function startQuiz(pool) {
    var doShuffle = $("#optShuffle").checked;
    var instant = $("#optInstant").checked && curMode !== "exam";
    var list = pool ? pool.slice() : Q.slice();

    if (curMode === "topic") {
      var tg = $("#tagSelect").value;
      list = list.filter(function (q) { return q.tags.indexOf(tg) >= 0; });
    }
    if (doShuffle) list = shuffle(list);
    var n = curMode === "full" ? list.length
      : curMode === "exam" ? Math.min(30, list.length)
        : Math.max(1, Math.min(+$("#count").value || 20, list.length));
    if (!pool) list = list.slice(0, n);

    // подготовить нумерацию вариантов (перемешивание опций)
    var qs = list.map(function (q) {
      var opts = doShuffle ? shuffle(q.options) : q.options.slice();
      return { ref: q, opts: opts };
    });

    state = {
      qs: qs, idx: 0, answers: [], instant: instant,
      mode: curMode, start: Date.now()
    };
    show("quiz");
    renderQ();
  }

  function renderQ() {
    var item = state.qs[state.idx], q = item.ref;
    $("#pbar").style.width = (100 * state.idx / state.qs.length) + "%";
    $("#qcount").textContent = t("qof")(state.idx + 1, state.qs.length);
    var tags = $("#qtags"); tags.innerHTML = "";
    q.tags.forEach(function (tg) { tags.appendChild(el("span", "chip", tag(tg))); });
    $("#qtext").textContent = q.q;

    var box = $("#opts"); box.innerHTML = "";
    var fb = $("#fb"); fb.className = "feedback"; fb.innerHTML = "";
    var next = $("#nextBtn"); next.disabled = true;
    next.querySelector("span").textContent =
      (state.idx === state.qs.length - 1) ? t("finish") : t("next");

    item.opts.forEach(function (o, i) {
      var b = el("button", "opt");
      b.appendChild(el("span", "key", String.fromCharCode(65 + i)));
      b.appendChild(el("span", null, o.text));
      b.onclick = function () { pick(i); };
      box.appendChild(b);
    });
  }

  function pick(i) {
    if (state.answered) return;
    var item = state.qs[state.idx];
    var chosen = item.opts[i];
    var correctIdx = item.opts.findIndex(function (o) { return o.correct; });
    var isRight = chosen.correct;
    state.answered = true;
    state.answers.push({
      id: item.ref.id, q: item.ref.q, tags: item.ref.tags,
      chosen: chosen.text, correctText: item.opts[correctIdx].text,
      correct: isRight
    });

    var btns = $$(".opt", $("#opts"));
    if (state.instant) {
      btns.forEach(function (b, j) {
        b.disabled = true;
        if (item.opts[j].correct) b.classList.add("correct");
        if (j === i && !isRight) b.classList.add("wrong");
      });
      var fb = $("#fb");
      fb.className = "feedback show " + (isRight ? "ok" : "no");
      fb.innerHTML = "";
      fb.appendChild(el("b", null, isRight ? t("correct") : t("incorrect")));
      if (!isRight) {
        fb.appendChild(el("div", null, t("rightAns") + ": " + item.opts[correctIdx].text));
      }
    } else {
      // exam: just mark chosen, no reveal
      btns.forEach(function (b, j) { b.disabled = true; if (j === i) b.style.borderColor = getCss("--brand"); });
    }
    $("#nextBtn").disabled = false;
  }

  function nextQ() {
    state.answered = false;
    if (state.idx < state.qs.length - 1) { state.idx++; renderQ(); }
    else finishQuiz();
  }

  /* ====================== RESULTS ====================== */
  function finishQuiz() {
    var dur = Date.now() - state.start;
    var correct = state.answers.filter(function (a) { return a.correct; }).length;
    var byTag = {};
    state.answers.forEach(function (a) {
      a.tags.forEach(function (tg) {
        byTag[tg] = byTag[tg] || { c: 0, t: 0 };
        byTag[tg].t++; if (a.correct) byTag[tg].c++;
      });
    });
    var rec = {
      date: Date.now(), mode: state.mode, total: state.answers.length,
      correct: correct, durationMs: dur, byTag: byTag, answers: state.answers
    };
    saveAttempt(rec);
    renderResults(rec);
    show("results");
  }

  function renderResults(rec) {
    var p = pct(rec.correct, rec.total);
    var box = $("#resStats"); box.innerHTML = "";
    [[p + "%", t("score")], [rec.correct + "/" + rec.total, t("accuracy")],
     [fmtTime(rec.durationMs), t("time")]]
      .forEach(function (s) {
        var d = el("div", "stat");
        var v = el("div", "v", s[0]);
        if (s[1] === t("score")) v.style.color = accColor(p);
        d.appendChild(v); d.appendChild(el("div", "l", s[1])); box.appendChild(d);
      });

    destroyCharts(["pie", "trend", "tag"]);
    // pie
    charts.pie = new Chart($("#cPie"), {
      type: "doughnut",
      data: {
        labels: [t("correct"), t("incorrect")],
        datasets: [{ data: [rec.correct, rec.total - rec.correct],
          backgroundColor: [getCss("--ok"), getCss("--bad")], borderWidth: 0 }]
      },
      options: { plugins: { legend: { position: "bottom", labels: { color: getCss("--ink") } } },
        cutout: "62%", maintainAspectRatio: false }
    });
    // trend (all attempts)
    renderTrend($("#cTrend"), "trend");
    // tag accuracy this attempt
    var tags = Object.keys(rec.byTag);
    var data = tags.map(function (tg) { return pct(rec.byTag[tg].c, rec.byTag[tg].t); });
    charts.tag = barTag($("#cTag"), tags, data);

    renderWeak($("#weakList"), rec.byTag);
    renderReview();
  }

  function renderTrend(canvas, key) {
    var arr = attempts();
    var labels = arr.map(function (a, i) { return "#" + (i + 1); });
    var data = arr.map(function (a) { return pct(a.correct, a.total); });
    charts[key] = new Chart(canvas, {
      type: "line",
      data: {
        labels: labels,
        datasets: [{
          label: t("score") + " %", data: data, tension: .3,
          borderColor: getCss("--brand"), backgroundColor: "rgba(37,99,235,.12)",
          fill: true, pointRadius: 4, pointBackgroundColor: getCss("--brand")
        }]
      },
      options: {
        maintainAspectRatio: false,
        scales: { y: { min: 0, max: 100, ticks: { color: getCss("--muted") }, grid: { color: getCss("--line") } },
          x: { ticks: { color: getCss("--muted") }, grid: { display: false } } },
        plugins: { legend: { display: false } }
      }
    });
  }

  function barTag(canvas, tags, data) {
    return new Chart(canvas, {
      type: "bar",
      data: {
        labels: tags.map(tag),
        datasets: [{
          label: t("accuracy") + " %", data: data,
          backgroundColor: data.map(accColor), borderRadius: 6
        }]
      },
      options: {
        indexAxis: "y", maintainAspectRatio: false,
        scales: { x: { min: 0, max: 100, ticks: { color: getCss("--muted") }, grid: { color: getCss("--line") } },
          y: { ticks: { color: getCss("--ink"), font: { size: 11 } }, grid: { display: false } } },
        plugins: { legend: { display: false } }
      }
    });
  }

  function renderWeak(container, byTag) {
    container.innerHTML = "";
    var rows = Object.keys(byTag).map(function (tg) {
      return { tg: tg, p: pct(byTag[tg].c, byTag[tg].t), c: byTag[tg].c, t: byTag[tg].t };
    }).filter(function (r) { return r.p < 80; })
      .sort(function (a, b) { return a.p - b.p; });
    if (!rows.length) { container.appendChild(el("div", "empty", t("noWeak"))); return; }
    rows.forEach(function (r) {
      var w = el("div", "weak");
      w.appendChild(el("span", null, tag(r.tg)));
      var bar = el("div", "bar"); var fill = el("i");
      fill.style.width = r.p + "%"; fill.style.background = accColor(r.p);
      bar.appendChild(fill); w.appendChild(bar);
      w.appendChild(el("span", null, r.p + "% (" + r.c + "/" + r.t + ")"));
      container.appendChild(w);
    });
  }

  var revFilter = "all";
  function renderReview() {
    var fbar = $("#revFilter"); fbar.innerHTML = "";
    [["all", t("filterAll")], ["wrong", t("filterWrong")], ["right", t("filterRight")]]
      .forEach(function (f) {
        var b = el("button", "fb" + (revFilter === f[0] ? " active" : ""), f[1]);
        b.onclick = function () { revFilter = f[0]; renderReview(); };
        fbar.appendChild(b);
      });
    var list = $("#reviewList"); list.innerHTML = "";
    var ans = state.answers.filter(function (a) {
      return revFilter === "all" || (revFilter === "wrong" ? !a.correct : a.correct);
    });
    if (!ans.length) { list.appendChild(el("div", "empty", "—")); return; }
    ans.forEach(function (a, i) {
      var r = el("div", "rev");
      var head = el("div", "rq");
      head.appendChild(el("span", "badge " + (a.correct ? "ok" : "no"),
        a.correct ? "✓" : "✗"));
      head.appendChild(document.createTextNode("  " + a.q));
      r.appendChild(head);
      var you = el("div", "ra you" + (a.correct ? " right" : ""),
        (a.correct ? "✓ " : "✗ ") + t("yourAns") + ": " + a.chosen);
      r.appendChild(you);
      if (!a.correct) {
        r.appendChild(el("div", "ra cor", "✓ " + t("rightAns") + ": " + a.correctText));
      }
      var tl = el("div", "tag-line", a.tags.map(tag).join(" · "));
      r.appendChild(tl);
      list.appendChild(r);
    });
  }

  /* ====================== GLOBAL STATS ====================== */
  function renderStats() {
    var arr = attempts();
    var top = $("#statTop"); top.innerHTML = "";
    if (!arr.length) {
      top.appendChild(el("div", "empty", t("noData")));
      $("#histTable").innerHTML = "";
      destroyCharts(["sTrend", "sTag"]);
      return;
    }
    var ps = arr.map(function (a) { return pct(a.correct, a.total); });
    var best = Math.max.apply(null, ps);
    var avg = Math.round(ps.reduce(function (x, y) { return x + y; }, 0) / ps.length);
    var totalAns = arr.reduce(function (s, a) { return s + a.total; }, 0);
    [[arr.length, t("attempts")], [best + "%", t("best")], [avg + "%", t("average")],
     [totalAns, t("questions")]]
      .forEach(function (s) {
        var d = el("div", "stat");
        d.appendChild(el("div", "v", s[0])); d.appendChild(el("div", "l", s[1]));
        top.appendChild(d);
      });

    destroyCharts(["sTrend", "sTag"]);
    renderTrend($("#sTrend"), "sTrend");

    // aggregate mastery by tag across all attempts
    var agg = {};
    arr.forEach(function (a) {
      Object.keys(a.byTag || {}).forEach(function (tg) {
        agg[tg] = agg[tg] || { c: 0, t: 0 };
        agg[tg].c += a.byTag[tg].c; agg[tg].t += a.byTag[tg].t;
      });
    });
    var tgs = Object.keys(agg).sort(function (a, b) {
      return pct(agg[a].c, agg[a].t) - pct(agg[b].c, agg[b].t);
    });
    charts.sTag = barTag($("#sTag"), tgs, tgs.map(function (tg) { return pct(agg[tg].c, agg[tg].t); }));

    var weak = {};
    tgs.forEach(function (tg) { weak[tg] = agg[tg]; });
    renderWeak($("#statWeak"), weak);

    // history table
    renderHist(arr);
  }

  function renderHist(arr) {
    var box = $("#histTable"); box.innerHTML = "";
    var tbl = el("table");
    var thead = el("tr");
    [t("date"), t("mode"), t("questions"), t("result"), t("time")].forEach(function (h) {
      thead.appendChild(el("th", null, h));
    });
    tbl.appendChild(thead);
    arr.slice().reverse().forEach(function (a) {
      var tr = el("tr");
      var d = new Date(a.date);
      var ds = d.toLocaleDateString() + " " + d.toLocaleTimeString().slice(0, 5);
      var modeName = (I[lang].modes[a.mode] || [a.mode])[0];
      var p = pct(a.correct, a.total);
      tr.appendChild(el("td", null, ds));
      tr.appendChild(el("td", null, modeName));
      tr.appendChild(el("td", null, a.total));
      var res = el("td"); var sp = el("span", "badge " + (p >= 60 ? "ok" : "no"),
        a.correct + "/" + a.total + " · " + p + "%");
      res.appendChild(sp); tr.appendChild(res);
      tr.appendChild(el("td", null, fmtTime(a.durationMs)));
      tbl.appendChild(tr);
    });
    box.appendChild(tbl);
  }

  /* ====================== retry weak ====================== */
  function retryWeak() {
    // собрать вопросы, на которые ответили неверно в последнем тесте
    var arr = attempts();
    if (!arr.length) return;
    var last = arr[arr.length - 1];
    var wrongIds = {};
    last.answers.forEach(function (a) { if (!a.correct) wrongIds[a.id] = 1; });
    var pool = Q.filter(function (q) { return wrongIds[q.id]; });
    if (!pool.length) { renderHome(); show("home"); return; }
    curMode = "quick";
    $("#optInstant").checked = true;
    startQuiz(pool);
  }

  /* ====================== events ====================== */
  function bind() {
    $("#lang-kk").onclick = function () { setLang("kk"); };
    $("#lang-ru").onclick = function () { setLang("ru"); };
    $("#theme").onclick = toggleTheme;
    $("#startBtn").onclick = function () { startQuiz(null); };
    $("#toStats").onclick = function () { renderStats(); show("stats"); };
    $("#nextBtn").onclick = nextQ;
    $("#quitBtn").onclick = function () { renderHome(); show("home"); };
    $("#againBtn").onclick = function () { renderHome(); startQuiz(null); };
    $("#retryWeak").onclick = retryWeak;
    $("#resHome").onclick = function () { renderHome(); show("home"); };
    $("#statHome").onclick = function () { renderHome(); show("home"); };
    $("#resetBtn").onclick = function () {
      if (confirm(t("confirmReset"))) { localStorage.removeItem(LS_ATT); renderStats(); }
    };
    $("#exportBtn").onclick = exportJSON;
    document.addEventListener("keydown", function (e) {
      if ($("#quiz").classList.contains("hidden")) return;
      if (/^[1-4]$/.test(e.key)) {
        var b = $$(".opt", $("#opts"))[+e.key - 1]; if (b && !b.disabled) b.click();
      } else if (e.key === "Enter") {
        var n = $("#nextBtn"); if (!n.disabled) n.click();
      }
    });
  }

  function setLang(l) {
    lang = l; localStorage.setItem(LS_LANG, l);
    applyI18n();
    // refresh dynamic screens
    if (!$("#home").classList.contains("hidden")) renderHome();
    if (!$("#stats").classList.contains("hidden")) renderStats();
    if (!$("#results").classList.contains("hidden") && state) {
      var arr = attempts(); if (arr.length) renderResults(arr[arr.length - 1]);
    }
    if (!$("#quiz").classList.contains("hidden") && state) renderQ();
  }

  function toggleTheme() {
    var cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", cur);
    localStorage.setItem(LS_THEME, cur);
    $("#theme").textContent = cur === "dark" ? "☀️" : "🌙";
    // recolor charts on open screens
    if (!$("#results").classList.contains("hidden") && state) {
      var arr = attempts(); if (arr.length) renderResults(arr[arr.length - 1]);
    }
    if (!$("#stats").classList.contains("hidden")) renderStats();
  }

  function exportJSON() {
    var blob = new Blob([JSON.stringify(attempts(), null, 2)], { type: "application/json" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url; a.download = "test-history.json"; a.click();
    URL.revokeObjectURL(url);
  }

  /* ====================== init ====================== */
  function init() {
    var th = localStorage.getItem(LS_THEME);
    if (th) { document.documentElement.setAttribute("data-theme", th);
      $("#theme").textContent = th === "dark" ? "☀️" : "🌙"; }
    applyI18n();
    bind();
    renderHome();
    show("home");
    if (!Q.length) {
      $("#home").innerHTML = '<div class="card empty">questions.js жүктелмеді / не загрузился.</div>';
    }
  }
  document.addEventListener("DOMContentLoaded", init);
})();
