// Grammar tab: the Finnish 1 grammar topics (data/grammar.json, built by
// scripts/build_grammar.py). Topic list → topic page (explanation, tables,
// examples with 🔊, teacher's Wordwall links) → practice quiz. "Exam mix"
// draws from the topics in the teacher's final summary. Best scores are kept
// on this device (finVocabGrammar.v1) and synced with name + PIN (sync.js).

const GRAMMAR_KEY = "finVocabGrammar.v1"; // { [topicId|"exam"]: { best, last, t } }
const grammarState = { topic: null, quiz: null, verb: "puhua" };
const QUIZ_LEN = 10;
const EXAM_LEN = 20;

function loadGrammarScores() {
  try { return JSON.parse(localStorage.getItem(GRAMMAR_KEY)) || {}; } catch { return {}; }
}
function saveGrammarScore(id, pct) {
  const all = loadGrammarScores();
  const prev = all[id] || {};
  all[id] = { best: Math.max(prev.best || 0, pct), last: pct, t: Date.now() };
  try { localStorage.setItem(GRAMMAR_KEY, JSON.stringify(all)); } catch {}
  if (typeof syncGrammarSoon === "function") syncGrammarSoon(); // name + PIN sync (sync.js)
}

function grammarTopic(id) {
  return (state.grammar.topics || []).find((t) => t.id === id);
}

function openGrammar(topicId = null) {
  grammarState.topic = topicId;
  grammarState.quiz = null;
  showTab("grammar");
}

function renderGrammar() {
  if (!state.grammar || !state.grammar.topics) {
    app.appendChild(el("div", { class: "card" }, [el("p", { text: "Couldn't load the grammar topics. Check your connection and reload." })]));
    return;
  }
  if (grammarState.quiz) return renderGrammarQuiz();
  const t = grammarState.topic && grammarTopic(grammarState.topic);
  if (t) return renderGrammarTopic(t);
  renderGrammarList();
}

// ---------- topic list ----------

function scoreBadge(id) {
  const s = loadGrammarScores()[id];
  if (!s) return el("span", { class: "g-score g-score--none", text: "not practised" });
  const cls = s.best >= 80 ? "good" : s.best >= 50 ? "ok" : "low";
  return el("span", { class: `g-score g-score--${cls}`, text: `best ${s.best}%` });
}

function topicCard(t) {
  return el("button", { type: "button", class: "card g-topic", onclick: () => openGrammar(t.id) }, [
    el("span", { class: "g-topic-icon", "aria-hidden": "true", text: t.icon }),
    el("span", { class: "g-topic-main" }, [
      el("span", { class: "g-topic-title" }, [t.title, t.exam ? el("span", { class: "g-exam", text: "📌 exam" }) : null]),
      el("span", { class: "g-topic-fi", text: t.fi }),
      el("span", { class: "g-topic-sum", text: t.summary }),
    ]),
    scoreBadge(t.id),
  ]);
}

function renderGrammarList() {
  const topics = state.grammar.topics;
  const exam = topics.filter((t) => t.exam);
  const more = topics.filter((t) => !t.exam);
  app.append(
    el("header", { class: "tab-header" }, [el("h1", { text: "📐 Grammar" }), el("p", { class: "muted", text: `${topics.length} topics from the Finnish 1 lessons` })]),
    el("section", { class: "card panel g-exam-card" }, [
      el("h2", { class: "panel-title", text: "📝 Final exam practice" }),
      el("p", { class: "small", html: "The 📌 topics are the ones in Sari's final summary (<em>Yhteenveto</em>). The exam mix gives you 20 questions from all of them." }),
      el("div", { class: "g-actions" }, [
        el("button", { type: "button", class: "primary-btn", text: `📝 Exam mix (${EXAM_LEN})`, onclick: () => startGrammarQuiz("exam") }),
        scoreBadge("exam"),
      ]),
      el("p", { class: "muted small", text: "Also from the summary: read the chapter 1–5 texts out loud, and do the extra exercises on pages 290–298 of the book." }),
    ]),
    el("h2", { class: "g-section-title", text: "📌 In the final summary" }),
    el("div", { class: "g-topics" }, exam.map(topicCard)),
    el("h2", { class: "g-section-title", text: "More topics from the lessons" }),
    el("div", { class: "g-topics" }, more.map(topicCard))
  );
}

// ---------- topic page ----------

function speakableCell(text) {
  const plain = String(text).replace(/<[^>]+>/g, "");
  // Short forms (puhun, en puhu) never break away from their 🔊; sentences may wrap.
  return el("td", { class: plain.length <= 18 ? "g-nw" : "" }, [el("span", { html: text }), plain.trim() ? speakBtn(plain.replace(/\(.*?\)/g, "").split(" / ")[0], { small: true }) : null]);
}

function grammarTable(b) {
  const speak = new Set(b.speak || []);
  return el("div", { class: "g-table-wrap" }, [
    el("table", { class: "g-table" }, [
      el("thead", {}, [el("tr", {}, b.head.map((hd) => el("th", { text: hd })))]),
      el("tbody", {}, b.rows.map((r) => el("tr", {}, r.map((c, i) => (speak.has(i) && c ? speakableCell(c) : el("td", { html: c })))))),
    ]),
  ]);
}

function verbExplorer() {
  const verbs = state.grammar.verbs || [];
  const wrap = el("section", { class: "card panel g-verbs" });
  const sel = el("select", { class: "select", "aria-label": "Choose a verb" });
  [1, 2, 3, 4, 5].forEach((type) => {
    const og = el("optgroup", { label: `Type ${type}` });
    verbs.filter((v) => v.type === type).forEach((v) => og.appendChild(el("option", { value: v.inf, text: `${v.inf} – ${v.en}` })));
    sel.appendChild(og);
  });
  sel.value = grammarState.verb;
  const out = el("div");
  const draw = () => {
    grammarState.verb = sel.value;
    const v = verbs.find((x) => x.inf === sel.value);
    out.innerHTML = "";
    if (!v) return;
    out.append(
      el("p", { class: "small" }, [el("strong", { text: v.inf }), ` = ${v.en} · verb type ${v.type}`, v.irregular ? " · irregular" : "", speakBtn(v.inf, { small: true })]),
      grammarTable({ head: ["", "positive", "negative", "question"], rows: PERSONS_FI.map((p, i) => [p, v.forms.pos[i], v.forms.neg[i], v.forms.q[i]]), speak: [1, 2, 3] })
    );
  };
  sel.addEventListener("change", draw);
  draw();
  wrap.append(el("h2", { class: "panel-title", text: "🔎 Conjugate any course verb" }), sel, out);
  return wrap;
}
const PERSONS_FI = ["minä", "sinä", "hän", "me", "te", "he"];

function grammarBlock(b) {
  switch (b.type) {
    case "heading": return el("h2", { class: "g-h", text: b.text });
    case "text": return el("p", { class: "g-text", html: b.html });
    case "tip": return el("p", { class: "g-tip", html: "💡 " + b.html });
    case "rule":
      return el("div", { class: "g-rule" }, [el("p", { class: "g-rule-title", html: b.title }), el("ul", {}, b.items.map((i) => el("li", { html: i })))]);
    case "table": return grammarTable(b);
    case "examples":
      return el("div", { class: "g-examples" }, b.items.map((x) =>
        el("div", { class: "g-ex" }, [el("span", { class: "g-ex-fi" }, [x.fi, speakBtn(x.fi.split(" – ")[0], { small: true })]), el("span", { class: "g-ex-en", text: x.en })])));
    case "wordlist":
      return el("details", { class: "g-wordlist" }, [
        el("summary", { text: `📋 ${b.title} (${b.items.length})` }),
        el("div", { class: "g-table-wrap" }, [el("table", { class: "g-table" }, [
          el("tbody", {}, b.items.map((x) => el("tr", {}, [el("td", { text: x.fi }), speakableCell(x.fi2), el("td", { class: "muted", text: x.en })]))),
        ])]),
      ]);
    case "verbs": return verbExplorer();
    case "component":
      if (b.name === "commonQuestions" && typeof renderCommonQuestions === "function") {
        const box = el("div", { class: "g-component" });
        renderCommonQuestions(box);
        return box;
      }
      return null;
    default: return null;
  }
}

// Blocks after each "heading" go into a tap-to-open section, so long topics
// (verb types) stay short on a phone. The intro before the first heading is
// always shown; if a topic has only one section it starts open.
grammarState.open = {};
function groupedBlocks(t) {
  const out = [];
  let sec = null;
  const nHeads = t.blocks.filter((b) => b.type === "heading").length;
  t.blocks.forEach((b, i) => {
    if (b.type === "heading") {
      const key = `${t.id}:${i}`;
      const d = el("details", { class: "g-sec" }, [el("summary", { class: "g-h", text: b.text })]);
      d.open = nHeads === 1 || !!grammarState.open[key];
      d.addEventListener("toggle", () => (grammarState.open[key] = d.open));
      out.push((sec = d));
      return;
    }
    const node = grammarBlock(b);
    if (!node) return;
    if (sec && b.type !== "verbs") sec.appendChild(node);
    else out.push(node);
  });
  return out;
}

function renderGrammarTopic(t) {
  const practise = () => startGrammarQuiz(t.id);
  app.append(
    el("header", { class: "session-header g-topic-head" }, [
      el("button", { type: "button", class: "icon-btn", "aria-label": "All grammar topics", text: "←", onclick: () => openGrammar(null) }),
      el("div", { class: "g-topic-headtext" }, [el("h1", { text: `${t.icon} ${t.title}` }), el("p", { class: "muted small", text: t.fi })]),
    ]),
    el("div", { class: "g-actions g-actions--top" }, [
      el("button", { type: "button", class: "primary-btn", text: `✏️ Practise (${Math.min(QUIZ_LEN, t.practice.length)} questions)`, onclick: practise }),
      scoreBadge(t.id),
    ]),
    el("article", { class: "card g-body" }, groupedBlocks(t))
  );
  if (t.links && t.links.length) {
    app.append(el("section", { class: "card panel" }, [
      el("h2", { class: "panel-title", text: "🎡 Sari's Wordwall exercises" }),
      el("div", { class: "link-list" }, t.links.map((l) => el("a", { href: l.url, target: "_blank", rel: "noopener", class: "game-link game-link--wide", text: "🎡 " + l.title }))),
    ]));
  }
  app.append(el("button", { type: "button", class: "primary-btn g-bottom-btn", text: "✏️ Practise this topic", onclick: practise }));
}

// ---------- quiz ----------

function startGrammarQuiz(id) {
  let items;
  if (id === "exam") {
    const exam = state.grammar.topics.filter((t) => t.exam);
    // Spread questions evenly over the exam topics.
    const per = Math.ceil(EXAM_LEN / exam.length);
    items = shuffle(exam.flatMap((t) => shuffle([...t.practice]).slice(0, per).map((q) => ({ ...q, topic: t.id })))).slice(0, EXAM_LEN);
  } else {
    const t = grammarTopic(id);
    items = shuffle([...t.practice]).slice(0, QUIZ_LEN).map((q) => ({ ...q, topic: id }));
  }
  grammarState.quiz = { id, items, i: 0, score: 0, missed: [] };
  showTab("grammar");
}

function normAnswer(s) {
  return String(s).toLowerCase().replace(/[.!?,;:”“"']/g, "").replace(/\s+/g, " ").trim();
}
function stripPronoun(s) {
  return s.replace(/^(minä|sinä|hän|me|te|he|mä|sä)\s+/, "");
}
// 1 = right, 0.5 = right except ä/ö dots, 0 = wrong
function checkWritten(input, answers) {
  const a = normAnswer(input);
  const opts = answers.map(normAnswer);
  const cands = [a, stripPronoun(a)];
  if (cands.some((c) => opts.includes(c))) return 1;
  const flat = (s) => undot(s);
  if (cands.some((c) => opts.some((o) => flat(o) === flat(c)))) return 0.5;
  return 0;
}

function renderGrammarQuiz() {
  const q = grammarState.quiz;
  if (q.i >= q.items.length) return renderGrammarResult();
  const it = q.items[q.i];
  const topic = grammarTopic(it.topic);
  const exit = () => { grammarState.quiz = null; showTab("grammar"); };

  app.append(
    el("header", { class: "session-header" }, [
      el("button", { type: "button", class: "icon-btn", "aria-label": "Stop practice", text: "←", onclick: exit }),
      el("div", { class: "session-progress" }, [
        el("div", { class: "session-progress-bar" }, [el("div", { class: "session-progress-fill", style: `width:${Math.round((q.i / q.items.length) * 100)}%` })]),
        el("span", { class: "session-progress-label", text: `Question ${q.i + 1} / ${q.items.length} · ${topic ? topic.icon + " " + topic.title : ""}` }),
      ]),
      el("span", { class: "icon-btn-spacer" }),
    ])
  );

  const card = el("section", { class: "card g-q" }, [el("p", { class: "g-q-text", text: it.q }), it.en ? el("p", { class: "muted small", text: it.en }) : null]);
  const fb = el("div", { class: "g-fb", hidden: true });
  const next = el("button", { type: "button", class: "primary-btn", hidden: true, text: q.i + 1 < q.items.length ? "Next →" : "See result", onclick: () => { q.i++; showTab("grammar"); } });
  let done = false;
  const finish = (points, given) => {
    if (done) return;
    done = true;
    q.score += points;
    if (points < 1) q.missed.push({ q: it.q, given, right: it.type === "mc" ? it.opts[it.a] : it.answers[0], why: it.why });
    fb.hidden = false;
    fb.className = "g-fb " + (points === 1 ? "g-fb--right" : points ? "g-fb--half" : "g-fb--wrong");
    const right = it.type === "mc" ? it.opts[it.a] : it.answers[0];
    fb.append(
      el("p", { class: "g-fb-verdict", text: points === 1 ? "✅ Oikein!" : points ? "🟡 Almost – check the dots (ä / ö)." : "❌ Not quite." }),
      points < 1 ? el("p", {}, ["Answer: ", el("strong", { text: right }), speakBtn(right, { small: true })]) : el("p", {}, [el("strong", { text: right }), speakBtn(right, { small: true })]),
      el("p", { class: "small", text: it.why })
    );
    next.hidden = false;
    next.focus();
  };

  if (it.type === "mc") {
    const btns = it.opts.map((o, i) => el("button", {
      type: "button", class: "option-btn", text: o,
      onclick: () => {
        if (done) return;
        btns.forEach((b, j) => { b.disabled = true; if (j === it.a) b.classList.add("option-btn--correct"); });
        if (i !== it.a) btns[i].classList.add("option-btn--wrong");
        finish(i === it.a ? 1 : 0, o);
      },
    }));
    card.append(el("div", { class: "g-opts" }, btns));
  } else {
    const input = el("input", { type: "text", class: "write-input g-input", autocomplete: "off", autocapitalize: "off", spellcheck: "false", "aria-label": "Your answer", placeholder: "Kirjoita vastaus…" });
    const insert = (ch) => {
      const s = input.selectionStart ?? input.value.length, e = input.selectionEnd ?? input.value.length;
      input.value = input.value.slice(0, s) + ch + input.value.slice(e);
      input.focus(); input.setSelectionRange(s + 1, s + 1);
    };
    const check = el("button", { type: "button", class: "primary-btn", text: "Check" });
    const doCheck = () => {
      if (done || !input.value.trim()) return;
      input.disabled = true; check.hidden = true; hintBtn.hidden = true;
      finish(checkWritten(input.value, it.answers), input.value);
    };
    check.addEventListener("click", doCheck);
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); done ? next.click() : doCheck(); } });
    const hintBox = el("p", { class: "muted small", hidden: true, text: "💡 " + (it.hint || "") });
    const hintBtn = el("button", { type: "button", class: "link-btn", hidden: !it.hint, text: "💡 Hint", onclick: () => { hintBox.hidden = false; hintBtn.hidden = true; } });
    card.append(
      input,
      el("div", { class: "g-keys" }, ["ä", "ö"].map((ch) => el("button", { type: "button", class: "chip g-key", text: ch, onclick: () => insert(ch) }))),
      el("div", { class: "g-actions" }, [check, hintBtn]),
      hintBox
    );
    setTimeout(() => input.focus(), 50);
  }
  card.append(fb, next);
  app.append(card);
}

function renderGrammarResult() {
  const q = grammarState.quiz;
  const pct = Math.round((q.score / q.items.length) * 100);
  saveGrammarScore(q.id, pct);
  const title = q.id === "exam" ? "📝 Exam mix" : (() => { const t = grammarTopic(q.id); return `${t.icon} ${t.title}`; })();
  const again = () => startGrammarQuiz(q.id);
  app.append(
    el("section", { class: "card g-result" }, [
      el("p", { class: "muted small", text: title }),
      el("h1", { text: `${pct}%` }),
      el("p", { text: `${q.score} / ${q.items.length} correct` + (pct >= 80 ? " · Hienoa! 🎉" : pct >= 50 ? " · Hyvä! Keep going 💪" : " · Read the topic again, then retry 📖") }),
      el("div", { class: "g-actions" }, [
        el("button", { type: "button", class: "primary-btn", text: "↻ Try again (new questions)", onclick: again }),
        q.id !== "exam" ? el("button", { type: "button", class: "ghost-btn", text: "📖 Read the topic", onclick: () => openGrammar(q.id) }) : null,
        el("button", { type: "button", class: "ghost-btn", text: "All topics", onclick: () => openGrammar(null) }),
      ]),
    ])
  );
  if (q.missed.length) {
    app.append(el("section", { class: "card panel" }, [
      el("h2", { class: "panel-title", text: `Review (${q.missed.length})` }),
      el("div", { class: "g-review" }, q.missed.map((m) => el("div", { class: "g-review-item" }, [
        el("p", { class: "g-q-text small", text: m.q }),
        el("p", { class: "small" }, [m.given ? el("span", { class: "g-wrong", text: m.given + " → " }) : null, el("strong", { text: m.right }), speakBtn(m.right, { small: true })]),
        el("p", { class: "muted small", text: m.why }),
      ]))),
    ]));
  }
}
