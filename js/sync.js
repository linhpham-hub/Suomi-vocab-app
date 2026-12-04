// Optional online features, all backed by the Supabase project in js/config.js:
//   1. Owner dashboard snapshot: after each study session a small summary
//      (name + counts per chapter) is sent so Chloe's /dashboard.html can show it.
//   2. "Save to all my devices": username + 4-digit PIN. The full progress is
//      stored in Supabase through two database functions (account_pull /
//      account_push) that check the PIN server-side; the PIN is stored hashed.
// Everything here fails silently -- studying never depends on the network.

const DEVICE_ID_KEY = "finVocabDeviceId.v1";
const PLAYER_NAME_KEY = "finVocabPlayerName.v1";
const ACCOUNT_KEY = "finVocabAccount.v1";

function syncIsConfigured() {
  const c = window.APP_CONFIG;
  return !!(c && c.SUPABASE_URL && c.SUPABASE_ANON_KEY && !c.SUPABASE_URL.startsWith("YOUR_SUPABASE_URL"));
}

function supabaseHeaders(extra = {}) {
  const c = window.APP_CONFIG;
  return {
    "Content-Type": "application/json",
    apikey: c.SUPABASE_ANON_KEY,
    Authorization: `Bearer ${c.SUPABASE_ANON_KEY}`,
    ...extra,
  };
}

function getDeviceId() {
  let id = localStorage.getItem(DEVICE_ID_KEY);
  if (!id) {
    id = crypto.randomUUID ? crypto.randomUUID() : "id-" + Date.now() + "-" + Math.random().toString(36).slice(2);
    localStorage.setItem(DEVICE_ID_KEY, id);
  }
  return id;
}

function getPlayerName() {
  return localStorage.getItem(PLAYER_NAME_KEY);
}
function setPlayerName(name) {
  localStorage.setItem(PLAYER_NAME_KEY, name);
}
function displayName() {
  const n = getPlayerName();
  return n && n !== "Friend" ? n : "";
}

// ---------- Account (cross-device) ----------

function getAccount() {
  try {
    return JSON.parse(localStorage.getItem(ACCOUNT_KEY)) || null;
  } catch {
    return null;
  }
}
function setAccount(acct) {
  if (acct) localStorage.setItem(ACCOUNT_KEY, JSON.stringify(acct));
  else localStorage.removeItem(ACCOUNT_KEY);
}

async function rpc(fn, args) {
  const c = window.APP_CONFIG;
  const res = await fetch(`${c.SUPABASE_URL}/rest/v1/rpc/${fn}`, {
    method: "POST",
    headers: supabaseHeaders(),
    body: JSON.stringify(args),
  });
  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(`Server said ${res.status}${txt ? ": " + txt.slice(0, 160) : ""}`);
  }
  return res.json();
}

const ACCOUNT_MESSAGES = {
  wrong_pin: "That name is already used with a different PIN. Check your PIN, or pick another name.",
  locked: "Too many wrong PINs. Please wait 15 minutes and try again.",
  invalid: "Use a name and a 4-digit PIN (numbers only).",
};

// Link this device: loads progress saved under this name (if any), merges it
// with what's on this device, and saves the result back.
// Returns { ok, created, merged, message }.
async function linkAccount(name, pin) {
  if (!syncIsConfigured()) return { ok: false, message: "Online sync isn't set up for this app yet." };
  const username = String(name || "").trim();
  if (!username || !/^\d{4}$/.test(pin)) return { ok: false, message: ACCOUNT_MESSAGES.invalid };

  try {
    const pulled = await rpc("account_pull", { p_username: username, p_pin: pin });
    if (pulled.status === "wrong_pin" || pulled.status === "locked" || pulled.status === "invalid") {
      return { ok: false, message: ACCOUNT_MESSAGES[pulled.status] };
    }
    let merged = 0;
    let created = pulled.status === "not_found";
    if (pulled.status === "ok") merged = SRS.mergeIn(pulled.srs || {});
    const shownName = (pulled.status === "ok" && pulled.display_name) || username;
    setPlayerName(shownName);

    const pushed = await rpc("account_push", {
      p_username: username,
      p_pin: pin,
      p_display_name: shownName,
      p_srs: SRS.exportAll(),
    });
    if (pushed.status !== "ok" && pushed.status !== "created") {
      return { ok: false, message: ACCOUNT_MESSAGES[pushed.status] || "Couldn't save. Please try again." };
    }
    setAccount({ username, pin, lastSync: new Date().toISOString() });
    merged += await syncOral(username, pin);
    merged += await syncGrammar(username, pin);
    return { ok: true, created, merged };
  } catch (e) {
    console.warn("linkAccount failed", e);
    return { ok: false, message: "Couldn't reach the server. Check your internet and try again." };
  }
}

// ---------- Oral test answers (accounts.oral via oral_pull / oral_push) ----------
// Per question, the newer edit wins (timestamps au / hu). Answers written
// before timestamps existed count as time 0, so any dated edit beats them,
// and an undated local answer is only kept if the server has none.

function mergeOral(local, remote) {
  const out = { answers: { ...local.answers }, hard: { ...local.hard }, au: { ...local.au }, hu: { ...local.hu } };
  let changed = 0;
  const r = { answers: {}, hard: {}, au: {}, hu: {}, ...(remote || {}) };
  Object.keys(r.answers).forEach((id) => {
    const lt = out.au[id] || 0, rt = r.au[id] || 0;
    const localEmpty = !(out.answers[id] || "").trim();
    if (rt > lt || (rt === lt && localEmpty && r.answers[id])) {
      if (out.answers[id] !== r.answers[id]) changed++;
      out.answers[id] = r.answers[id]; out.au[id] = rt;
    }
  });
  Object.keys(r.hard).forEach((id) => {
    const lt = out.hu[id] || 0, rt = r.hu[id] || 0;
    if (rt > lt || (rt === lt && r.hard[id] && !out.hard[id])) {
      if (!!out.hard[id] !== !!r.hard[id]) changed++;
      out.hard[id] = r.hard[id]; out.hu[id] = rt;
    }
  });
  return { data: out, changed };
}

// Returns number of questions changed on this device (0 on any failure).
async function syncOral(username, pin) {
  if (!syncIsConfigured() || typeof loadOral !== "function") return 0;
  try {
    const pulled = await rpc("oral_pull", { p_username: username, p_pin: pin });
    if (pulled.status !== "ok") return 0;
    const { data, changed } = mergeOral(loadOral(), pulled.oral);
    saveOral(data, false);
    await rpc("oral_push", { p_username: username, p_pin: pin, p_oral: data });
    return changed;
  } catch (e) {
    console.warn("Oral sync skipped (run the oral part of setup.sql?):", e);
    return 0;
  }
}

// ---------- Grammar scores (accounts.grammar via grammar_pull / grammar_push) ----------
// Per topic: best = highest on any device; last/t = the most recent attempt.

function mergeGrammar(local, remote) {
  const out = { ...local };
  let changed = 0;
  Object.entries(remote || {}).forEach(([id, r]) => {
    const l = out[id];
    if (!r || typeof r !== "object") return;
    const best = Math.max((l && l.best) || 0, r.best || 0);
    const newer = !l || (r.t || 0) > (l.t || 0);
    const next = { best, last: newer ? r.last : l.last, t: newer ? r.t : l.t };
    if (!l || l.best !== next.best || l.last !== next.last || l.t !== next.t) changed++;
    out[id] = next;
  });
  return { data: out, changed };
}

async function syncGrammar(username, pin) {
  if (!syncIsConfigured() || typeof loadGrammarScores !== "function") return 0;
  try {
    const pulled = await rpc("grammar_pull", { p_username: username, p_pin: pin });
    if (pulled.status !== "ok") return 0;
    const { data, changed } = mergeGrammar(loadGrammarScores(), pulled.grammar);
    try { localStorage.setItem(GRAMMAR_KEY, JSON.stringify(data)); } catch {}
    await rpc("grammar_push", { p_username: username, p_pin: pin, p_grammar: data });
    return changed;
  } catch (e) {
    console.warn("Grammar sync skipped (run the grammar part of setup.sql?):", e);
    return 0;
  }
}

function syncGrammarSoon() {
  const acct = getAccount();
  if (acct) syncGrammar(acct.username, acct.pin);
}

let oralSyncTimer = null;
function scheduleOralSync() {
  const acct = getAccount();
  if (!acct) return;
  clearTimeout(oralSyncTimer);
  oralSyncTimer = setTimeout(() => syncOral(acct.username, acct.pin), 2000);
}
document.addEventListener("visibilitychange", () => {
  const acct = getAccount();
  if (document.visibilityState === "hidden" && acct && oralSyncTimer) {
    clearTimeout(oralSyncTimer); oralSyncTimer = null;
    syncOral(acct.username, acct.pin);
  }
});

// Pull + merge + push for an already-linked device. Silent on failure.
async function syncAccount() {
  const acct = getAccount();
  if (!acct || !syncIsConfigured()) return { ok: false };
  try {
    const pulled = await rpc("account_pull", { p_username: acct.username, p_pin: acct.pin });
    if (pulled.status !== "ok" && pulled.status !== "not_found") return { ok: false, status: pulled.status };
    let merged = pulled.status === "ok" ? SRS.mergeIn(pulled.srs || {}) : 0;
    await rpc("account_push", {
      p_username: acct.username,
      p_pin: acct.pin,
      p_display_name: displayName() || acct.username,
      p_srs: SRS.exportAll(),
    });
    setAccount({ ...acct, lastSync: new Date().toISOString() });
    merged += await syncOral(acct.username, acct.pin);
    merged += await syncGrammar(acct.username, acct.pin);
    return { ok: true, merged };
  } catch (e) {
    console.warn("Account sync skipped:", e);
    return { ok: false };
  }
}

function unlinkAccount() {
  setAccount(null);
}

// ---------- Owner dashboard snapshot ----------

function buildProgressSnapshot(allWords, chapterList) {
  const chapters = {};
  chapterList.forEach((chapter) => {
    const ids = allWords.filter((w) => w.chapter === chapter).map((w) => w.id);
    chapters[chapter] = SRS.statsForIds(ids);
  });
  const totals = SRS.statsForIds(allWords.map((w) => w.id));
  const acct = getAccount();
  return {
    // One row per person when linked (all their devices), otherwise per device.
    device_id: acct ? "acct:" + acct.username.toLowerCase() : getDeviceId(),
    name: getPlayerName() || "Friend",
    chapters,
    total_mastered: totals.mastered,
    total_learning: totals.learning,
    total_words: totals.total,
    last_active: new Date().toISOString(),
  };
}

async function syncProgress(allWords, chapterList) {
  if (!syncIsConfigured()) return;
  try {
    const c = window.APP_CONFIG;
    await fetch(`${c.SUPABASE_URL}/rest/v1/progress?on_conflict=device_id`, {
      method: "POST",
      headers: supabaseHeaders({ Prefer: "resolution=merge-duplicates,return=minimal" }),
      body: JSON.stringify([buildProgressSnapshot(allWords, chapterList)]),
    });
  } catch (e) {
    console.warn("Progress sync skipped:", e);
  }
}
