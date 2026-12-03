// Words tab: the full glossary with search + chapter filter, pronunciation,
// each word's level, and the teacher's Wordwall practice games. Plus topic
// word pages (numbers, time, calendar, weather, adjectives, colours,
// shopping), whose render functions live in talk.js.

const wordsState = {
  chapters: null, query: "", level: "all",
  section: "glossary",
  sub: { numbers: "numbers", calendar: "calendar", describe: "opposites" },
};

const WORD_SECTIONS = {
  numbers: [["numbers", "🔢 Numbers", () => renderNumbers], ["prices", "🏷️ Prices", () => renderPrices], ["clock", "🕒 Clock", () => renderClock]],
  calendar: [["calendar", "🍂 Seasons & months", () => renderCalendar], ["week", "📅 Week & days", () => renderWeek], ["weather", "🌦️ Weather", () => renderWeather]],
  describe: [["opposites", "↔️ Adjectives", () => renderOpposites], ["colours", "🎨 Colours", () => renderColours]],
  shopping: [["shopping", "🛒 Shopping", () => renderShopping]],
};

function openWords(section, sub) {
  wordsState.section = section;
  if (sub) wordsState.sub[section] = sub;
  showTab("words");
}

// Top row (Glossary · Numbers & time · …) and, inside a section, a second row.
function renderWordSections() {
  const seg = app.querySelector('[data-role="word-sections"]');
  seg.querySelectorAll(".segmented-btn").forEach((b) => {
    b.classList.toggle("segmented-btn--active", b.dataset.value === wordsState.section);
    b.addEventListener("click", () => { Speech.stop(); openWords(b.dataset.value); });
  });
  const subBox = app.querySelector('[data-role="word-sub"]');
  const body = app.querySelector('[data-role="section-body"]');
  const subs = WORD_SECTIONS[wordsState.section];
  if (!subs) { subBox.remove(); body.remove(); return false; }
  app.querySelector('[data-role="glossary-area"]').remove();
  app.querySelector('[data-role="count"]').remove();
  const cur = subs.find(([v]) => v === wordsState.sub[wordsState.section]) || subs[0];
  if (subs.length > 1) {
    subs.forEach(([v, label]) => subBox.appendChild(el("button", {
      type: "button", class: "chip sub-tab" + (v === cur[0] ? " chip--active" : ""), "data-value": v, text: label,
      onclick: () => { Speech.stop(); openWords(wordsState.section, v); },
    })));
  } else subBox.remove();
  cur[2]()(body);
  return true;
}

const LEVEL_FILTERS = [
  ["all", "All levels"],
  ["focus", "🎯 Needs focus"],
  ["growing", "🌱 Getting there"],
  ["almost", "🔥 Almost"],
  ["mastered", "🏆 Mastered"],
  ["new", "⚪ Not started"],
];

function renderWords() {
  if (!wordsState.chapters) wordsState.chapters = new Set(state.chapters);
  app.appendChild(tpl("tpl-words"));
  if (renderWordSections()) return;

  const search = app.querySelector('[data-role="search"]');
  const clear = app.querySelector('[data-role="search-clear"]');
  search.value = wordsState.query;
  clear.hidden = !wordsState.query;
  // Wait until typing pauses briefly before redrawing the list, so each
  // keystroke doesn't rebuild hundreds of rows.
  let searchTimer = null;
  search.addEventListener("input", () => {
    wordsState.query = search.value;
    clear.hidden = !search.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(renderWordList, 150);
  });
  clear.addEventListener("click", () => {
    wordsState.query = "";
    search.value = "";
    clear.hidden = true;
    search.focus();
    renderWordList();
  });

  const chipBox = app.querySelector('[data-role="chapters"]');
  const drawChips = () =>
    chapterChips(chipBox, state.chapters, wordsState.chapters, (next) => {
      wordsState.chapters = next;
      drawChips();
      renderWordList();
    });
  drawChips();

  const levelSel = app.querySelector('[data-role="level"]');
  LEVEL_FILTERS.forEach(([v, label]) => levelSel.appendChild(el("option", { value: v, text: label })));
  levelSel.value = wordsState.level;
  levelSel.addEventListener("change", () => {
    wordsState.level = levelSel.value;
    renderWordList();
  });

  renderTeacherGames(app.querySelector('[data-role="games"]'));
  renderWordList();
}

function wordMatches(w, q) {
  if (!q) return true;
  const hay = (w.fi + " " + w.en).toLowerCase();
  // Let people search without typing the dots: "aiti" finds "äiti".
  return hay.includes(q) || undot(hay).includes(undot(q));
}

function renderWordList() {
  const body = app.querySelector('[data-role="list"]');
  const countBox = app.querySelector('[data-role="count"]');
  if (!body) return;
  body.innerHTML = "";
  const q = wordsState.query.trim().toLowerCase();
  let shown = 0;
  const token = (renderWordList.token = (renderWordList.token || 0) + 1);

  const groups = [];
  state.chapters
    .filter((ch) => wordsState.chapters.has(ch))
    .forEach((ch) => {
      const words = state.words.filter(
        (w) => w.chapter === ch && wordMatches(w, q) && (wordsState.level === "all" || SRS.level(w.id) === wordsState.level)
      );
      if (!words.length) return;
      shown += words.length;
      groups.push([ch, words]);
    });

  // Draw the first chapter straight away and the rest just after, so the
  // screen appears immediately instead of waiting for every row.
  const drawGroup = ([ch, words]) => {
    const list = el("div", { class: "glossary-list" });
    words.forEach((w) => list.appendChild(wordRow(w)));
    body.appendChild(
      el("section", { class: "glossary-chapter" }, [
        el("h3", { class: "glossary-chapter-heading", text: `${ch} · ${words.length} word${words.length === 1 ? "" : "s"}` }),
        list,
      ])
    );
  };
  if (groups.length) drawGroup(groups[0]);
  let i = 1;
  const drawRest = () => {
    if (token !== renderWordList.token || !body.isConnected) return; // list was redrawn or tab changed
    if (i < groups.length) {
      drawGroup(groups[i++]);
      requestAnimationFrame(drawRest);
    }
  };
  if (groups.length > 1) requestAnimationFrame(drawRest);

  countBox.textContent = wordsState.chapters.size
    ? `${shown} word${shown === 1 ? "" : "s"} shown`
    : "No chapter selected";

  if (!shown) {
    body.appendChild(
      el("p", {
        class: "empty-selection-note",
        text: !wordsState.chapters.size
          ? "Pick a chapter above (or tap All)."
          : q
          ? `No words match “${wordsState.query}”. Try another spelling or chapter.`
          : "No words at this level yet.",
      })
    );
  }
}

function renderTeacherGames(box) {
  const groups = state.links.glossary || [];
  if (!groups.length) {
    box.remove();
    return;
  }
  const details = el("details", { class: "card games-card" }, [
    el("summary", { html: "🎮 <strong>Teacher's Wordwall games</strong> <span class='muted'>· opens wordwall.net</span>" }),
  ]);
  groups.forEach((g) => {
    const sec = el("div", { class: "games-chapter" }, [el("h4", { text: g.chapter })]);
    g.parts.forEach((p) => {
      sec.appendChild(
        el("div", { class: "games-part" }, [
          el("span", { class: "games-part-name", text: p.name }),
          el(
            "div",
            { class: "games-links" },
            p.games.map((gm) => el("a", { href: gm.url, target: "_blank", rel: "noopener", class: "game-link", text: gm.type }))
          ),
        ])
      );
    });
    details.appendChild(sec);
  });
  box.replaceWith(details);
}
