# -*- coding: utf-8 -*-
"""Build data/grammar.json for the Grammar tab.

Content follows the Finnish 1 course topics (teacher's lesson slides, esp. the
final summary "Yhteenveto"), explained in our own words with our own example
sentences. Verb forms are generated from explicit stems below and checked by
asserts, so tables and quiz answers can't drift apart.

Run:  python3 scripts/build_grammar.py
"""
import json, random, os, re

random.seed(7)
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "grammar.json")

# ---------------------------------------------------------------- helpers

def back(word):
    """Vowel harmony: True if the word takes a/o/u endings."""
    return any(c in "aou" for c in word.lower())

def h(word, a, ae):
    return a if back(word) else ae

PERSONS = ["minä", "sinä", "hän", "me", "te", "he"]
NEG = ["en", "et", "ei", "emme", "ette", "eivät"]

def double_last(stem):
    """hän-form for types 1/4: stem + its last vowel, unless it already ends in a long vowel."""
    if len(stem) >= 2 and stem[-1] == stem[-2]:
        return stem
    return stem + stem[-1]

# Each verb: inf, type, en, strong stem (hän/he), weak stem (minä/sinä/me/te + negative)
VERBS = [
    # type 1
    ("puhua", 1, "to speak", "puhu", "puhu"),
    ("asua", 1, "to live", "asu", "asu"),
    ("kysyä", 1, "to ask", "kysy", "kysy"),
    ("maksaa", 1, "to cost, to pay", "maksa", "maksa"),
    ("tanssia", 1, "to dance", "tanssi", "tanssi"),
    ("laulaa", 1, "to sing", "laula", "laula"),
    ("ostaa", 1, "to buy", "osta", "osta"),
    ("etsiä", 1, "to look for", "etsi", "etsi"),
    ("rakastaa", 1, "to love", "rakasta", "rakasta"),
    ("itkeä", 1, "to cry", "itke", "itke"),
    ("nukkua", 1, "to sleep", "nukku", "nuku"),
    ("antaa", 1, "to give", "anta", "anna"),
    ("lukea", 1, "to read", "luke", "lue"),
    ("ottaa", 1, "to take", "otta", "ota"),
    ("auttaa", 1, "to help", "autta", "auta"),
    ("odottaa", 1, "to wait", "odotta", "odota"),
    ("soittaa", 1, "to call, to play (an instrument)", "soitta", "soita"),
    ("kirjoittaa", 1, "to write", "kirjoitta", "kirjoita"),
    ("tietää", 1, "to know", "tietä", "tiedä"),
    ("ymmärtää", 1, "to understand", "ymmärtä", "ymmärrä"),
    ("lähteä", 1, "to leave", "lähte", "lähde"),
    ("oppia", 1, "to learn", "oppi", "opi"),
    ("hiihtää", 1, "to ski (cross-country)", "hiihtä", "hiihdä"),
    ("nukkua", 1, "to sleep", "nukku", "nuku"),
    # type 2
    ("syödä", 2, "to eat", "syö", "syö"),
    ("juoda", 2, "to drink", "juo", "juo"),
    ("saada", 2, "to get, to be allowed", "saa", "saa"),
    ("voida", 2, "can, to be able to", "voi", "voi"),
    ("käydä", 2, "to visit, to go", "käy", "käy"),
    ("uida", 2, "to swim", "ui", "ui"),
    ("tuoda", 2, "to bring", "tuo", "tuo"),
    ("viedä", 2, "to take (somewhere)", "vie", "vie"),
    ("imuroida", 2, "to vacuum", "imuroi", "imuroi"),
    # type 3
    ("tulla", 3, "to come", "tule", "tule"),
    ("mennä", 3, "to go", "mene", "mene"),
    ("opiskella", 3, "to study", "opiskele", "opiskele"),
    ("kävellä", 3, "to walk", "kävele", "kävele"),
    ("pestä", 3, "to wash", "pese", "pese"),
    ("nousta", 3, "to get up", "nouse", "nouse"),
    ("juosta", 3, "to run", "juokse", "juokse"),
    # type 4
    ("haluta", 4, "to want", "halua", "halua"),
    ("osata", 4, "can, to know how to", "osaa", "osaa"),
    ("pelata", 4, "to play (a game)", "pelaa", "pelaa"),
    ("herätä", 4, "to wake up", "herää", "herää"),
    ("avata", 4, "to open", "avaa", "avaa"),
    ("tilata", 4, "to order", "tilaa", "tilaa"),
    ("siivota", 4, "to clean", "siivoa", "siivoa"),
    ("vastata", 4, "to answer", "vastaa", "vastaa"),
    ("tykätä", 4, "to like", "tykkää", "tykkää"),
    # type 5
    ("tarvita", 5, "to need", "tarvitse", "tarvitse"),
    ("valita", 5, "to choose", "valitse", "valitse"),
    ("häiritä", 5, "to disturb", "häiritse", "häiritse"),
    ("mainita", 5, "to mention", "mainitse", "mainitse"),
]
# remove the accidental duplicate, keep order
_seen = set(); VERBS = [v for v in VERBS if not (v[0] in _seen or _seen.add(v[0]))]

IRREGULAR = {
    "tehdä": dict(type=2, en="to do, to make",
                  pos=["teen", "teet", "tekee", "teemme", "teette", "tekevät"], weak="tee"),
    "nähdä": dict(type=2, en="to see",
                  pos=["näen", "näet", "näkee", "näemme", "näette", "näkevät"], weak="näe"),
    "olla": dict(type=3, en="to be",
                 pos=["olen", "olet", "on", "olemme", "olette", "ovat"], weak="ole"),
}

def conj(inf):
    if inf in IRREGULAR:
        d = IRREGULAR[inf]
        pos = d["pos"]; weak = d["weak"]
    else:
        _, t, _, strong, weak = next(v for v in VERBS if v[0] == inf)
        vat = h(inf, "vat", "vät")
        if t == 1:
            hän = double_last(strong)
        elif t == 2:
            hän = strong
        elif t in (3, 5):
            hän = strong + "e"
        else:  # 4
            hän = double_last(strong)
        pos = [weak + "n", weak + "t", hän, weak + "mme", weak + "tte", strong + vat]
    neg = [f"{n} {weak}" for n in NEG]
    ko = h(inf, "ko", "kö")
    q = [p + ko for p in pos]
    return dict(pos=pos, neg=neg, q=q)

# spot checks against the teacher's tables
assert conj("puhua")["pos"] == ["puhun", "puhut", "puhuu", "puhumme", "puhutte", "puhuvat"]
assert conj("kysyä")["pos"][5] == "kysyvät" and conj("kysyä")["q"][1] == "kysytkö"
assert conj("nukkua")["pos"] == ["nukun", "nukut", "nukkuu", "nukumme", "nukutte", "nukkuvat"]
assert conj("nukkua")["neg"][2] == "ei nuku"
assert conj("antaa")["pos"] == ["annan", "annat", "antaa", "annamme", "annatte", "antavat"]
assert conj("lukea")["pos"] == ["luen", "luet", "lukee", "luemme", "luette", "lukevat"]
assert conj("itkeä")["pos"][5] == "itkevät"
assert conj("syödä")["pos"] == ["syön", "syöt", "syö", "syömme", "syötte", "syövät"]
assert conj("saada")["neg"][5] == "eivät saa"
assert conj("opiskella")["pos"] == ["opiskelen", "opiskelet", "opiskelee", "opiskelemme", "opiskelette", "opiskelevat"]
assert conj("mennä")["neg"][0] == "en mene"
assert conj("juosta")["pos"] == ["juoksen", "juokset", "juoksee", "juoksemme", "juoksette", "juoksevat"]
assert conj("osata")["pos"] == ["osaan", "osaat", "osaa", "osaamme", "osaatte", "osaavat"]
assert conj("haluta")["pos"] == ["haluan", "haluat", "haluaa", "haluamme", "haluatte", "haluavat"]
assert conj("siivota")["pos"][2] == "siivoaa"
assert conj("tykätä")["pos"] == ["tykkään", "tykkäät", "tykkää", "tykkäämme", "tykkäätte", "tykkäävät"] and conj("tykätä")["neg"][0] == "en tykkää"
assert conj("valita")["pos"] == ["valitsen", "valitset", "valitsee", "valitsemme", "valitsette", "valitsevat"]
assert conj("tarvita")["neg"][0] == "en tarvitse"
assert conj("tehdä")["neg"][2] == "ei tee"
assert conj("puhua")["q"] == ["puhunko", "puhutko", "puhuuko", "puhummeko", "puhutteko", "puhuvatko"]

def verb_table(inf, cols=("pos", "neg")):
    c = conj(inf)
    head = ["", inf] + (["negative"] if "neg" in cols else []) + (["question"] if "q" in cols else [])
    rows = []
    for i, p in enumerate(PERSONS):
        r = [p, c["pos"][i]]
        if "neg" in cols: r.append(c["neg"][i])
        if "q" in cols: r.append(c["q"][i])
        rows.append(r)
    return {"type": "table", "head": head, "rows": rows, "speak": [1] + ([2] if "neg" in cols else []) + ([3] if "q" in cols else [])}

def mc(q, opts, a, why, en=None):
    assert a in opts, (q, a)
    d = {"type": "mc", "q": q, "opts": opts, "a": opts.index(a), "why": why}
    if en: d["en"] = en
    return d

def write(q, answers, why, hint=None, en=None):
    d = {"type": "write", "q": q, "answers": answers if isinstance(answers, list) else [answers], "why": why}
    if hint: d["hint"] = hint
    if en: d["en"] = en
    return d

def text(html): return {"type": "text", "html": html}
def tip(html): return {"type": "tip", "html": html}
def rule(title, items): return {"type": "rule", "title": title, "items": items}
def ex(items): return {"type": "examples", "items": [{"fi": a, "en": b} for a, b in items]}
def table(head, rows, speak=None): return {"type": "table", "head": head, "rows": rows, "speak": speak or []}
def heading(t): return {"type": "heading", "text": t}
def link(title, url): return {"title": title, "url": url}

# ---------------------------------------------------------------- verb practice

def verb_practice(types, n_write=14, n_type=6):
    items = []
    pool = [v for v in VERBS if v[1] in types] + [(k, d["type"], d["en"]) for k, d in IRREGULAR.items() if d["type"] in types and k != "olla"]
    pool = [p[:3] for p in pool]
    for inf, t, en in random.sample(pool, min(n_write, len(pool))):
        c = conj(inf)
        i = random.randrange(6)
        kind = random.choice(["pos", "pos", "neg", "q"])
        label = {"pos": "", "neg": " (negative)", "q": " (question, -ko/-kö)"}[kind]
        items.append(write(f"{PERSONS[i]} + {inf}{label}", c[kind][i],
                           f"{inf} = {en}, verb type {t}. {PERSONS[i].capitalize()}: {c[kind][i]}."))
    # which type?
    allv = [v for v in VERBS if v[1] in types]
    for inf, t, en, *_ in random.sample(allv, min(n_type, len(allv))):
        opts = [f"Type {x}" for x in sorted(types)] if len(types) > 1 else None
        if opts:
            items.append(mc(f"Which verb type is {inf} ({en})?", opts, f"Type {t}", TYPE_WHY[t].format(inf=inf)))
    return items

TYPE_WHY = {
    1: "{inf} ends in two vowels → type 1.",
    2: "{inf} ends in -da/-dä → type 2.",
    3: "{inf} ends in -la/-na/-ra/-sta (or with dots) → type 3.",
    4: "{inf} ends in a vowel + ta/tä (-ata, -ota, -ytä…) → type 4.",
    5: "{inf} ends in -ita/-itä → type 5.",
}

# ---------------------------------------------------------------- topics

T = []

# 1. Verbs
vt_blocks = [
    text("Every Finnish verb belongs to one of <strong>5 verb types</strong>. The type tells you how to cut the infinitive (dictionary form) into a <strong>stem</strong>. Then you add the same personal endings to every type."),
    table(["", "ending", "example"], [
        ["minä", "-n", "puhun"], ["sinä", "-t", "puhut"], ["hän / se", "(longer vowel)", "puhuu"],
        ["me", "-mme", "puhumme"], ["te", "-tte", "puhutte"], ["he / ne", "-vat / -vät", "puhuvat"]], [2]),
    table(["type", "ends in", "stem (example)"], [
        ["1", "two vowels: -aa, -ea, -ia, -ua, -yä, -ää…", "remove the last letter, check KPT: puhua → <strong>puhu</strong>n"],
        ["2", "-da / -dä", "remove -da/-dä: syödä → <strong>syö</strong>n"],
        ["3", "-la, -na, -ra, -sta (-lä…)", "remove 2 letters + e: tulla → <strong>tule</strong>n"],
        ["4", "vowel + -ta / -tä", "remove -ta/-tä + a/ä: haluta → <strong>halua</strong>n"],
        ["5", "-ita / -itä", "remove -ta/-tä + tse: tarvita → <strong>tarvitse</strong>n"]]),
    heading("Type 1 (two vowels at the end)"),
    rule("How to conjugate", [
        "Remove the last letter: puhua → <strong>puhu</strong>, antaa → <strong>anta</strong>.",
        "Is the second-last letter now <strong>K, P or T</strong>? Then minä, sinä, me, te and the negative use the <strong>weak</strong> form (KPT change). Hän and he stay <strong>strong</strong>.",
        "No K/P/T after S, and no change in -tk- / -hk- (ostaa → ostan, itkeä → itken). But -ht- does change: ht → hd (lähteä → lähden).",
        "Negative: every person weak (en nuku, ei nuku, eivät nuku)."]),
    verb_table("puhua", ("pos", "neg", "q")),
    verb_table("antaa"),
    verb_table("lukea"),
    tip("Strong vs weak: <strong>nukkua</strong> → hän nukkuu, he nukkuvat, but minä nukun, en nuku. In the negative, every person uses the minä stem (weak in type 1)."),
    heading("Type 2 (-da / -dä)"),
    rule("How to conjugate", ["Remove -da/-dä: syödä → <strong>syö</strong>. Hän = just the stem: hän syö (no extra vowel)."]),
    verb_table("syödä"),
    tip("Two special ones with KPT: <strong>tehdä</strong> (teen, teet, tekee, teemme, teette, tekevät; en tee) and <strong>nähdä</strong> (näen, näet, näkee, näemme, näette, näkevät; en näe)."),
    heading("Type 3 (-la, -na, -ra, -sta)"),
    rule("How to conjugate", ["Remove the last 2 letters and add <strong>e</strong>: tulla → <strong>tule</strong>, mennä → <strong>mene</strong>, pestä → <strong>pese</strong>.",
                             "Special: <strong>juosta</strong> → juokse- (juoksen), and <strong>olla</strong> → hän on, he ovat."]),
    verb_table("opiskella"),
    heading("Type 4 (vowel + -ta / -tä)"),
    rule("How to conjugate", ["Remove -ta/-tä and add <strong>a/ä</strong>: haluta → <strong>halua</strong>, osata → <strong>osaa</strong>.",
                             "Hän: if the stem already ends in a long vowel, keep it (hän osaa); otherwise double the last vowel (hän haluaa).",
                             "KPT goes the other way in type 4: the stem gets the <strong>strong</strong> form: tykätä → tykkään, tavata → tapaan (also en tykkää)."]),
    verb_table("osata"),
    verb_table("haluta"),
    heading("Type 5 (-ita / -itä)"),
    rule("How to conjugate", ["Remove -ta/-tä and add <strong>tse</strong>: tarvita → <strong>tarvitse</strong>, valita → <strong>valitse</strong>."]),
    verb_table("tarvita"),
    {"type": "verbs"},  # list of course verbs with types (rendered by the app)
]
T.append(dict(
    id="verbs", icon="🔤", exam=True, title="Verbs: types 1–5", fi="Verbityypit 1–5",
    summary="Conjugate any verb in positive, negative and question form.",
    blocks=vt_blocks,
    practice=verb_practice({1, 2, 3, 4, 5}, n_write=22, n_type=10),
    links=[
        link("Which verb type?", "https://wordwall.net/fi/resource/63660776/suomi-toisena-kielen%c3%a4/verbityypit"),
        link("KPT in verb type 1", "https://wordwall.net/fi/resource/22716695/suomi-toisena-kielen%c3%a4/verbityyppi-1-kpt"),
        link("Conjugate verb types 1–5", "https://wordwall.net/fi/resource/66258330/suomi-toisena-kielen%c3%a4/verbityypit-1-5"),
        link("Verb types 1–3: write the answer", "https://wordwall.net/play/101859/833/946"),
        link("Verb types 4–5: write the answer", "https://wordwall.net/play/101901/305/828"),
        link("Which verb type 1–5?", "https://wordwall.net/fi/resource/12253976/mik%C3%A4-verbityyppi-1-5"),
    ]))

# 2. Negative + questions
neg_blocks = [
    text("A negative sentence uses the <strong>negative verb</strong> (en, et, ei…), which takes the person ending. The main verb has <strong>no ending</strong>: use the <strong>minä form without -n</strong> for every person (puhun → en puhu, luen → en lue, tykkään → en tykkää)."),
    table(["", "negative verb", "+ verb stem", "example"], [
        ["minä", "en", "minä form − n", "en puhu"], ["sinä", "et", "", "et puhu"], ["hän", "ei", "", "ei puhu"],
        ["me", "emme", "", "emme puhu"], ["te", "ette", "", "ette puhu"], ["he", "eivät", "", "eivät puhu"]], [3]),
    ex([("Minä en puhu ranskaa.", "I don't speak French."), ("Hän ei asu Espoossa.", "He/she doesn't live in Espoo."),
        ("Me emme juo kahvia.", "We don't drink coffee."), ("He eivät tule tänään.", "They aren't coming today.")]),
    heading("Yes/no questions: -ko / -kö"),
    text("Put the verb <strong>first</strong> and add <strong>-ko</strong> (back vowels a, o, u in the verb) or <strong>-kö</strong> (no a, o, u)."),
    ex([("Puhutko suomea?", "Do you speak Finnish?"), ("Asutko Helsingissä?", "Do you live in Helsinki?"),
        ("Etsitkö jotain?", "Are you looking for something?"), ("Onko tämä paikka vapaa?", "Is this seat free?"),
        ("Haluatko kahvia?", "Do you want coffee?"), ("Tuletko huomenna?", "Are you coming tomorrow?")]),
    heading("Answering"),
    text("Answer with the verb itself, not just “kyllä” or “ei”."),
    ex([("Puhutko suomea? – Puhun. / En puhu.", "Do you speak Finnish? – I do. / I don't."),
        ("Onko sinulla autoa? – On. / Ei ole.", "Do you have a car? – Yes. / No.")]),
]
neg_items = []
for inf in ["puhua", "asua", "syödä", "tulla", "haluta", "tarvita", "nukkua", "lukea", "mennä", "osata", "juoda", "ottaa"]:
    c = conj(inf); i = random.randrange(6)
    neg_items.append(write(f"Make it negative: {c['pos'][i]}", c["neg"][i], f"Negative verb for {PERSONS[i]} = {NEG[i]} + the minä form without -n → {c['neg'][i]}."))
for inf, i in [("puhua", 1), ("asua", 1), ("etsiä", 1), ("haluta", 1), ("tulla", 1), ("syödä", 2), ("kysyä", 2), ("tietää", 1)]:
    c = conj(inf)
    neg_items.append(write(f"Make a yes/no question: {PERSONS[i]} {c['pos'][i]}", c["q"][i],
                           f"Verb first + {h(inf,'-ko','-kö')} → {c['q'][i].capitalize()}?"))
neg_items += [
    mc("Puhut___ englantia?", ["-ko", "-kö"], "-ko", "puhua has u → -ko: Puhutko?"),
    mc("Etsit___ avaimia?", ["-ko", "-kö"], "-kö", "etsiä has no a/o/u → -kö: Etsitkö?"),
    mc("Syöt___ lihaa?", ["-ko", "-kö"], "-kö", "syödä: ö and ä only → -kö."),
    mc("Puhutko suomea? – Best short answer if YES:", ["Puhun.", "Kyllä on.", "Puhut.", "Joo puhuu."], "Puhun.", "Answer with the verb in the right person: Puhun."),
    mc("Onko sinulla lemmikkiä? – Best full short NO answer:", ["Ei ole.", "En ole.", "Ei olen.", "Ei on."], "Ei ole.", "On → Ei ole (the minulla on structure always uses ei)."),
]
T.append(dict(id="negative", icon="🚫", exam=True, title="Negative & yes/no questions", fi="Negatiivinen lause ja kysymys",
    summary="en, et, ei… and questions with -ko/-kö.", blocks=neg_blocks, practice=neg_items,
    links=[link("Make the verb negative", "https://wordwall.net/fi/resource/62936382/suomi-2/tee-negatiivinen-verbi"),
           link("Ko or kö?", "https://wordwall.net/fi/resource/10751340/ko-k%C3%B6-kysymys"),
           link("Make a ko/kö question", "https://wordwall.net/fi/resource/11774825/tee-ko-k%C3%B6-kysymys"),
           link("Say the negative form", "https://wordwall.net/fi/resource/100852390/s2/sano-negatiivinen-muoto")]))

# 3. Partitive
PART = [  # word, partitive, rule key, en
    ("talo", "taloa", "a", "house"), ("auto", "autoa", "a", "car"), ("kissa", "kissaa", "a", "cat"),
    ("koira", "koiraa", "a", "dog"), ("kirja", "kirjaa", "a", "book"), ("kahvi", "kahvia", "a", "coffee"),
    ("poika", "poikaa", "a", "boy"), ("tyttö", "tyttöä", "a", "girl"), ("pyörä", "pyörää", "a", "bicycle"),
    ("leipä", "leipää", "a", "bread"), ("kauppa", "kauppaa", "a", "shop"), ("omena", "omenaa", "a", "apple"),
    ("nopea", "nopeaa", "ea", "fast"), ("Italia", "Italiaa", "ea", "Italy"),
    ("maa", "maata", "ta", "country, land"), ("työ", "työtä", "ta", "work"), ("tee", "teetä", "ta", "tea"),
    ("puu", "puuta", "ta", "tree, wood"), ("kaunis", "kaunista", "ta", "beautiful"), ("tytär", "tytärtä", "ta", "daughter"),
    ("mies", "miestä", "ta", "man"), ("iloinen", "iloista", "nen", "happy"), ("nainen", "naista", "nen", "woman"),
    ("punainen", "punaista", "nen", "red"), ("suomalainen", "suomalaista", "nen", "Finnish (person)"),
    ("huone", "huonetta", "tta", "room"), ("perhe", "perhettä", "tta", "family"), ("kirje", "kirjettä", "tta", "letter"),
    ("vene", "venettä", "tta", "boat"), ("vesi", "vettä", "si", "water"), ("käsi", "kättä", "si", "hand"),
    ("uusi", "uutta", "si", "new"), ("vuosi", "vuotta", "si", "year"), ("kuukausi", "kuukautta", "si", "month"),
    ("viisi", "viittä", "si", "five"), ("kuusi", "kuutta", "si", "six"),
    ("lapsi", "lasta", "x", "child"), ("veli", "veljeä", "x", "brother"),
]
RULE_WHY = {
    "a": "Ends in one vowel → add -a/-ä. No KPT in the partitive.",
    "ea": "Ends in -ea/-eä/-ia → add -a/-ä.",
    "ta": "Ends in two vowels or a consonant → add -ta/-tä.",
    "nen": "-nen words: nen → s + ta/tä.",
    "tta": "Ends in -e → add -tta/-ttä.",
    "si": "Old Finnish -si word: special form with -tta/-ttä.",
    "x": "Irregular: learn it by heart.",
}
part_blocks = [
    heading("When do you need the partitive?"),
    table(["use", "example", "English"], [
        ["after numbers 0, 2, 3, 4…", "kaksi kahvia, kolme omenaa", "two coffees, three apples"],
        ["after partitive verbs", "Minä odotan bussia.", "I'm waiting for the bus."],
        ["the object of a negative sentence", "Minulla ei ole autoa.", "I don't have a car."],
        ["greetings and wishes", "Hyvää huomenta! Hauskaa viikonloppua!", "Good morning! Have a nice weekend!"],
        ["“some” food or drink (an unlimited amount)", "Haluan vettä. Ostan leipää.", "I want (some) water. I buy (some) bread."]], [1]),
    tip("Common partitive verbs: auttaa, etsiä, harrastaa, katsoa, odottaa, puhua (+ language), rakastaa, soittaa (+ instrument), ymmärtää, opiskella, pelata, juhlia, häiritä."),
    heading("How do you form it?"),
    rule("No KPT change in the partitive! (kauppa → kauppaa, leipä → leipää)", [
        "<strong>-a / -ä</strong>: the word ends in <strong>one vowel</strong> (not e): talo → taloa, tyttö → tyttöä. Also -ea/-eä/-ia words: nopea → nopeaa.",
        "<strong>-ta / -tä</strong>: the word ends in <strong>two vowels</strong> or a <strong>consonant</strong>: maa → maata, kaunis → kaunista.",
        "<strong>-nen</strong> words: nen → <strong>s</strong> + ta/tä: nainen → naista, iloinen → iloista.",
        "<strong>-tta / -ttä</strong>: the word ends in <strong>-e</strong>: huone → huonetta, perhe → perhettä.",
        "<strong>-tta / -ttä</strong> for the old <strong>-si</strong> words: vesi → vettä, käsi → kättä, uusi → uutta, vuosi → vuotta, kuukausi → kuukautta, viisi → viittä, kuusi → kuutta.",
        "Learn by heart: lapsi → lasta, veli → veljeä."]),
    table(["pronoun", "partitive"], [["minä", "minua"], ["sinä", "sinua"], ["hän", "häntä"], ["me", "meitä"], ["te", "teitä"], ["he", "heitä"]], [1]),
    {"type": "wordlist", "title": "Practice list", "items": [{"fi": w, "fi2": p, "en": e} for w, p, _, e in PART]},
]
RULE_HINT = {"a": "ending -a / -ä", "ea": "ending -a / -ä", "ta": "ending -ta / -tä", "nen": "nen → s + ta/tä", "tta": "ending -tta / -ttä", "si": "special -si word: -tta / -ttä", "x": "irregular"}
part_items = [write(f"Partitive of {w} ({e})", p, RULE_WHY[r], hint=RULE_HINT[r]) for w, p, r, e in PART]
part_items += [
    mc("Minulla on kaksi ___.", ["lasta", "lapsi", "lapsia", "lapsen"], "lasta", "After a number (2, 3…) → partitive: kaksi lasta."),
    mc("Minulla ei ole ___ (auto).", ["auto", "autoa", "autot", "auton"], "autoa", "Negative sentence → partitive: ei ole autoa."),
    mc("Minä odotan ___ (bussi).", ["bussi", "bussia", "bussin", "bussissa"], "bussia", "odottaa is a partitive verb → bussia."),
    mc("Hyvää ___ (huomen)!", ["huomenta", "huomen", "huomenna", "huomenia"], "huomenta", "Greetings use the partitive: hyvää huomenta."),
    mc("Haluan ___ (vesi).", ["vesi", "vettä", "veden", "vedestä"], "vettä", "“Some” water → partitive: vettä."),
    mc("Minulla on ___ (auto).", ["auto", "autoa", "auton", "autossa"], "auto", "Positive minulla on + one thing → basic form: minulla on auto."),
    mc("Hän rakastaa ___ (sinä).", ["sinä", "sinua", "sinun", "sinulla"], "sinua", "rakastaa is a partitive verb: sinä → sinua."),
    mc("Ostan kolme ___ (omena).", ["omena", "omenat", "omenaa", "omenan"], "omenaa", "After a number → partitive: kolme omenaa."),
    mc("Puhutko ___ (suomi)?", ["suomi", "suomea", "suomen", "suomessa"], "suomea", "puhua + language → partitive: suomea."),
    mc("Me pelaamme ___ (tennis).", ["tennis", "tennistä", "tenniksen"], "tennistä", "pelata is a partitive verb; consonant ending → -tä."),
]
T.append(dict(id="partitive", icon="🧩", exam=True, title="Partitive", fi="Partitiivi",
    summary="When to use it (5 cases) and how to form it (-a, -ta, -tta).", blocks=part_blocks, practice=part_items,
    links=[link("Partitive (1)", "https://wordwall.net/fi/resource/1945347/partitiivi"),
           link("Partitive (2)", "https://wordwall.net/fi/resource/32007188/partitiivi"),
           link("Partitive: A/Ä", "https://wordwall.net/play/100186/054/996"),
           link("Partitive: TA/TÄ", "https://wordwall.net/play/100187/627/347"),
           link("Partitive: TTA/TTÄ", "https://wordwall.net/play/100186/567/193"),
           link("Partitive multiple choice", "https://wordwall.net/fi/resource/13142494/partitiivi-monivalinta")]))

# 4. Minä olen vs minulla on
have_blocks = [
    text("Finnish has no verb “to have”. You say <strong>“at me is”</strong>: <strong>minulla on</strong>. Compare it with <strong>minä olen</strong> (I am)."),
    table(["I am (olla)", "I have (-lla/-llä + on)", "spoken"], [
        ["minä olen", "minulla on", "mulla on"], ["sinä olet", "sinulla on", "sulla on"], ["hän on", "hänellä on", "sillä on"],
        ["me olemme", "meillä on", "meillä on"], ["te olette", "teillä on", "teillä on"], ["he ovat", "heillä on", "niillä on"]], [0, 1]),
    tip("With “have”, the verb is <strong>always on</strong> (ei ole in the negative), for every person: minulla on, heillä on."),
    rule("The big difference", [
        "<strong>Minä olen</strong> + what you are: Minä olen opiskelija. Negative: Minä <strong>en ole</strong> opettaja. (basic form)",
        "<strong>Minulla on</strong> + what you have: Minulla on kissa. Negative: Minulla <strong>ei ole</strong> kissaa. (negative → <strong>partitive</strong>)",
        "Names work the same: Annalla on auto. Markilla on koira. Kenellä on kynä? (Who has a pen?)"]),
    ex([("Minä olen vietnamilainen.", "I am Vietnamese."), ("Minulla on kaksi siskoa.", "I have two sisters."),
        ("Minulla ei ole televisiota.", "I don't have a TV."), ("Onko sinulla auto tai pyörä?", "Do you have a car or a bike?"),
        ("Ei, minulla ei ole autoa, mutta minulla on pyörä.", "No, I don't have a car, but I have a bike."),
        ("Mitä sinulla on päällä? – Minulla on päällä sininen takki.", "What are you wearing? – I'm wearing a blue coat.")]),
]
have_items = [
    mc("___ olen opiskelija.", ["Minä", "Minulla"], "Minä", "“I am a student” → minä olen."),
    mc("___ on kissa.", ["Minä", "Minulla"], "Minulla", "“I have a cat” → minulla on."),
    mc("Minulla ei ole ___ (koira).", ["koira", "koiraa"], "koiraa", "Negative “have” → partitive."),
    mc("Hän ___ suomalainen.", ["on", "olla", "ovat", "hänellä on"], "on", "hän + olla → on."),
    mc("Sinulla ___ kaunis koti.", ["olet", "on", "ole", "olen"], "on", "With -lla the verb is always on."),
    mc("Me ___ Espoossa.", ["olemme", "meillä on", "olette", "on"], "olemme", "“We are in Espoo” → me olemme."),
    mc("___ on paljon työtä.", ["Me", "Meillä", "Meidän", "Meitä"], "Meillä", "“We have a lot of work” → meillä on."),
    mc("Onko ___ sisaruksia?", ["sinä", "sinulla", "sinun", "sinua"], "sinulla", "“Do you have siblings?” → onko sinulla."),
    mc("Minä en ___ väsynyt.", ["ole", "on", "olen", "ei ole"], "ole", "Negative of minä olen → en ole."),
    mc("Annalla ei ___ autoa.", ["ole", "on", "olen", "ei"], "ole", "Negative have → ei ole."),
    write("I have a bicycle. (pyörä)", ["minulla on pyörä", "mulla on pyörä", "minulla on polkupyörä"], "minulla on + basic form."),
    write("I don't have a bicycle. (pyörä)", ["minulla ei ole pyörää", "mulla ei oo pyörää", "mulla ei ole pyörää", "minulla ei oo pyörää"], "Negative → partitive pyörää."),
    write("Do you have a car? (sinä, auto)", ["onko sinulla autoa", "onko sinulla auto", "onks sulla autoa", "onks sulla auto"], "Onko sinulla autoa/auto? (both are used in questions)"),
    write("Hänellä ___ lapsia. (doesn't have)", ["ei ole"], "Negative have → ei ole."),
]
T.append(dict(id="have", icon="🎒", exam=True, title="Minä olen vs. minulla on", fi="Minä olen / minulla on",
    summary="“I am” vs “I have”, and the partitive in the negative.", blocks=have_blocks, practice=have_items,
    links=[link("Minä olen vai minulla on? (1)", "https://wordwall.net/fi/resource/45065348/min%C3%A4-olen-vai-minulla-on"),
           link("Minä olen vai minulla on? (2)", "https://wordwall.net/fi/resource/5224993/suomi-toisena-kielen%c3%a4/min%c3%a4-olen-vai-minulla-on"),
           link("Minulla on / minulla ei ole", "https://wordwall.net/fi/resource/5224890/suomi-toisena-kielen%c3%a4/minulla-on-vai-minulla-ei-ole")]))

# 5. KPT
kpt_rows = [["takki", "kk → k", "takissa", "takit"], ["lippu", "pp → p", "lipussa", "liput"], ["tyttö", "tt → t", "tytöllä", "tytöt"],
            ["katu", "t → d", "kadulla", "kadut"], ["leipä", "p → v", "leivässä", "leivät"], ["laki", "k → –", "laissa", "lait"],
            ["kaupunki", "nk → ng", "kaupungissa", "kaupungit"], ["rumpu", "mp → mm", "rummussa", "rummut"],
            ["silta", "lt → ll", "sillalla", "sillat"], ["hinta", "nt → nn", "hinnassa", "hinnat"], ["parta", "rt → rr", "parrassa", "parrat"]]
kpt_blocks = [
    text("K, P and T can change from <strong>strong</strong> to <strong>weak</strong> when you add an ending. Look at the <strong>second-last letter</strong> of the word: if it is K, P or T, the word changes."),
    rule("Nouns", [
        "Add a case ending (-ssa, -sta, -lla, -lle, -n, plural -t…) → use the <strong>weak</strong> form: kauppa → kaupa<strong>ssa</strong>, Helsinki → Helsingi<strong>ssä</strong>.",
        "<strong>Partitive: no change</strong> (kauppaa, leipää).",
        "<strong>No change</strong> after S (keskusta → keskustassa) and in the combinations <strong>tk, hk</strong> (matka → matkalla, vihko → vihkossa).",
        "Some words don't follow the rule, e.g. <strong>auto → autossa</strong> (not “audossa”)."]),
    table(["basic (strong)", "change", "-ssa / -lla (weak)", "plural -t (weak)"], kpt_rows, [0, 2, 3]),
    rule("Verbs (type 1)", [
        "Remove the last letter: auttaa → autta-. Is the second-last letter K, P or T?",
        "<strong>Positive</strong>: minä, sinä, me, te = weak (autan, autat, autamme, autatte); basic form, hän, he = strong (auttaa, auttavat).",
        "<strong>Negative</strong>: everything weak (en auta, ei auta, eivät auta)."]),
    ex([("Asun Helsingissä.", "I live in Helsinki."), ("Olen kaupassa.", "I'm at the shop."), ("Olen keskustassa.", "I'm in the city centre (no change after s)."),
        ("Minä nukun, hän nukkuu.", "I sleep, he/she sleeps."), ("Minä luen, hän lukee.", "I read, he/she reads.")]),
]
kpt_items = [write(f"Plural of {b} (+ t)", p, f"{ch}: {b} → {p}") for b, ch, _, p in kpt_rows]
kpt_items += [
    write("kauppa + ssa", "kaupassa", "pp → p: kaupassa."), write("Helsinki + ssä", "Helsingissä", "nk → ng: Helsingissä."),
    write("Turku + ssa", "Turussa", "k → –: Turussa."), write("pöytä + llä", "pöydällä", "t → d: pöydällä."),
    write("keskusta + ssa", "keskustassa", "t after s → no change."), write("matka + lla", "matkalla", "tk → no change."),
    write("pankki + ssa", "pankissa", "kk → k: pankissa."),
    write("minä + nukkua", "nukun", "Type 1, kk → k for minä: nukun."), write("hän + nukkua", "nukkuu", "hän stays strong: nukkuu."),
    write("minä + ottaa (negative)", "en ota", "Negative is always weak: en ota."), write("me + lukea", "luemme", "k → – for me: luemme."),
    write("he + tietää", "tietävät", "he stays strong: tietävät."), write("sinä + kirjoittaa", "kirjoitat", "tt → t: kirjoitat."),
    mc("Which word has NO KPT change when you add -ssa?", ["keskusta", "kauppa", "Helsinki", "katu"], "keskusta", "t after s → no change."),
    mc("Partitive of kauppa:", ["kauppaa", "kaupaa", "kaupassa"], "kauppaa", "No KPT in the partitive."),
]
T.append(dict(id="kpt", icon="🔀", exam=True, title="KPT change", fi="KPT-vaihtelu (astevaihtelu)",
    summary="Strong → weak k, p, t in nouns and verb type 1.", blocks=kpt_blocks, practice=kpt_items,
    links=[link("Plural + KPT", "https://wordwall.net/fi/resource/63463785/t-monikko-ja-k-p-t-vaihtelu"),
           link("KPT in verbs", "https://wordwall.net/fi/resource/54002889/k-p-t-verbeiss%C3%A4-a"),
           link("Say the plural (remember KPT)", "https://wordwall.net/fi/resource/86158157/sano-t-monikko-muista-kpt"),
           link("Verb type 1 with KPT", "https://wordwall.net/fi/resource/7711582/verbityyppi-1-kpt")]))

# 6. Vowel harmony
vh_pairs = [("koulu", "ssa", "koulussa"), ("metsä", "ssä", "metsässä"), ("Espoo", "ssa", "Espoossa"), ("Helsinki", "ssä", "Helsingissä"),
            ("kylä", "ssä", "kylässä"), ("kirjasto", "ssa", "kirjastossa"), ("Kerava", "lla", "Keravalla"), ("Pori", "ssa", "Porissa"),
            ("kesä", "llä", "kesällä"), ("talvi", "lla", "talvella"), ("pöytä", "llä", "pöydällä"), ("Vantaa", "lla", "Vantaalla")]
vh_blocks = [
    text("Finnish endings come in two versions: with <strong>a, o, u</strong> (back) or with <strong>ä, ö, y</strong> (front). The word decides which one."),
    rule("The rule", [
        "The word has <strong>a, o or u</strong> anywhere → ending <strong>without dots</strong>: -ssa, -sta, -lla, -ko, -vat. Koulu<strong>ssa</strong>, Espoo<strong>ssa</strong>, he asu<strong>vat</strong>, puhut<strong>ko</strong>.",
        "<strong>No a, o, u</strong> → ending <strong>with dots</strong>: -ssä, -stä, -llä, -kö, -vät. Metsä<strong>ssä</strong>, Helsingi<strong>ssä</strong>, he kysy<strong>vät</strong>, etsit<strong>kö</strong>.",
        "e and i are neutral: they don't decide. Words with only e/i take the dots: Helsinki → Helsingissä."]),
    tip("Memory trick from class: look for the <strong>“AUTO” vowels</strong> (a, o, u). Found one? No dots."),
    ex([("He laulavat ja he kysyvät.", "They sing and they ask."), ("Puhutko suomea? Etsitkö jotain?", "Do you speak Finnish? Are you looking for something?"),
        ("Asun Espoossa, mutta olen töissä Helsingissä.", "I live in Espoo, but I work in Helsinki.")]),
]
vh_items = []
for w, e, res in vh_pairs:
    other = res[:-1] + ("ä" if res[-1] == "a" else "a")
    vh_items.append(mc(f"in / on: {w} + {e[:-1]}_", [res, other], res, f"{w}: {'has a/o/u → no dots' if back(w) else 'no a/o/u → dots'}."))
for verb, form in [("asua", "asuvat"), ("kysyä", "kysyvät"), ("tehdä", "tekevät"), ("laulaa", "laulavat"), ("syödä", "syövät"), ("tulla", "tulevat")]:
    other = form[:-3] + ("vät" if form.endswith("vat") else "vat")
    vh_items.append(mc(f"he + {verb}", [form, other], form, f"{verb}: {'a/o/u → -vat' if back(verb) else 'no a/o/u → -vät'}."))
for q in ["Puhut", "Etsit", "Osaat", "Syöt", "Menet", "Ymmärrät"]:
    good = q + ("ko" if back(q) else "kö")
    vh_items.append(mc(f"{q}___ ?", [q + "ko", q + "kö"], good, f"{q}: {'a/o/u → -ko' if back(q) else 'no a/o/u → -kö'}."))
T.append(dict(id="harmony", icon="⚖️", exam=True, title="Vowel harmony", fi="Vokaaliharmonia",
    summary="-ssa or -ssä? -ko or -kö? -vat or -vät?", blocks=vh_blocks, practice=vh_items,
    links=[link("Vowel harmony (1)", "https://wordwall.net/fi/resource/3916390/vokaaliharmonia"),
           link("Vowel harmony (2)", "https://wordwall.net/fi/resource/96519955/vokaaliharmonia"),
           link("Ko or kö?", "https://wordwall.net/fi/resource/10751340/ko-k%C3%B6-kysymys")]))

# 7. Questions
qw = [("Kuka?", "who?", "Kuka sinä olet?"), ("Mikä?", "what? (thing, name)", "Mikä sinun nimi on?"),
      ("Mitä?", "what? (doing, partitive)", "Mitä sinä teet?"), ("Missä?", "where? (at)", "Missä sinä asut?"),
      ("Mistä?", "where from?", "Mistä sinä olet kotoisin?"), ("Mihin?", "where to?", "Mihin sinä menet?"),
      ("Milloin?", "when?", "Milloin kurssi alkaa?"), ("Mihin aikaan? / Monelta?", "at what time?", "Mihin aikaan koulu alkaa?"),
      ("Miksi?", "why?", "Miksi et juo kahvia?"), ("Miten? / Kuinka?", "how?", "Miten se kirjoitetaan?"),
      ("Millainen?", "what kind of?", "Millainen sää tänään on?"), ("Minkämaalainen?", "what nationality?", "Minkämaalainen sinä olet?"),
      ("Kuinka vanha?", "how old?", "Kuinka vanha sinä olet?"), ("Kuinka monta?", "how many?", "Kuinka monta sisarusta sinulla on?"),
      ("Kuinka paljon? / Paljonko?", "how much?", "Paljonko tämä maksaa?"), ("Minkänäköinen?", "what does … look like?", "Minkänäköinen sinun ystävä on?"),
      ("Minkävärinen?", "what colour?", "Minkävärinen banaani on?"), ("Kenen?", "whose?", "Kenen tämä takki on?"),
      ("Kenellä?", "who has?", "Kenellä on kynä?")]
q_blocks = [
    text("Put the question word <strong>first</strong>. The rest of the sentence often keeps normal word order."),
    table(["question word", "English", "example"], [[a, b, c] for a, b, c in qw], [0, 2]),
    tip("<strong>Mikä</strong> vs <strong>mitä</strong>: Mikä asks for a name or a thing (Mikä tämä on?). Mitä is used with most action verbs and set phrases (Mitä kuuluu? Mitä sinä teet? Mitä kello on? Mitä tämä maksaa?)."),
    {"type": "component", "name": "commonQuestions"},
]
q_answers = [("Asun Espoossa.", "Missä?"), ("Olen kotoisin Vietnamista.", "Mistä?"), ("Menen kauppaan.", "Mihin?"),
             ("Kurssi on tiistaina.", "Milloin?"), ("Koulu alkaa kello yhdeksältä.", "Mihin aikaan?"), ("Olen kaksikymmentäviisi vuotta vanha.", "Kuinka vanha?"),
             ("Minulla on kaksi veljeä.", "Kuinka monta?"), ("Se maksaa viisi euroa.", "Paljonko?"), ("Olen vietnamilainen.", "Minkämaalainen?"),
             ("Sää on kylmä ja tuulinen.", "Millainen?"), ("Se on Annan takki.", "Kenen?"), ("Hän on minun opettaja.", "Kuka?"),
             ("En juo kahvia, koska olen väsynyt.", "Miksi?"), ("Banaani on keltainen.", "Minkävärinen?"), ("Minun nimi on Linh.", "Mikä?"),
             ("Kirjoitan kirjettä.", "Mitä?")]
allq = sorted({a for _, a in q_answers})
q_items = []
AVOID = {"Hän on minun opettaja.": {"Kenen?"}, "Minulla on kaksi veljeä.": {"Paljonko?"}}
for ans, qword in q_answers:
    opts = [qword] + random.sample([x for x in allq if x != qword and x not in AVOID.get(ans, set())], 3)
    random.shuffle(opts)
    q_items.append(mc(f"Answer: “{ans}” → which question word?", opts, qword, f"{qword} … ? → {ans}"))
T.append(dict(id="questions", icon="❓", exam=True, title="Making questions", fi="Kysymyssanat",
    summary="Question words and common questions with answers.", blocks=q_blocks, practice=q_items,
    links=[link("Question words (1)", "https://wordwall.net/fi/resource/56326922/s2/kysymyssanat-2"),
           link("Question words (2)", "https://wordwall.net/fi/resource/56587377/s2/kysymyssanat"),
           link("Mikä, mitä ja kuka", "https://wordwall.net/fi/resource/52668795/suomi-toisena-kielen%c3%a4/mik%c3%a4-mit%c3%a4-ja-kuka"),
           link("Question words (3)", "https://wordwall.net/fi/resource/12214417/kysymyssanat")]))

# 8. Olla
olla_blocks = [
    text("<strong>Olla</strong> (to be) is the most important verb. It's irregular: learn it by heart."),
    table(["", "positive", "negative", "question", "spoken"], [
        ["minä", "olen", "en ole", "olenko", "mä oon"], ["sinä", "olet", "et ole", "oletko", "sä oot"], ["hän / se", "on", "ei ole", "onko", "se on"],
        ["me", "olemme", "emme ole", "olemmeko", "me ollaan"], ["te", "olette", "ette ole", "oletteko", "te ootte"], ["he / ne", "ovat", "eivät ole", "ovatko", "ne on"]], [1, 2, 3]),
    ex([("Minä olen opiskelija.", "I'm a student."), ("Hän ei ole kotona.", "He/she isn't at home."), ("Oletko sinä suomalainen?", "Are you Finnish?"),
        ("Me olemme kurssilla.", "We are at the course (in class).")]),
]
olla = IRREGULAR["olla"]["pos"]
olla_items = [write(f"{p} + olla", olla[i], f"{p} {olla[i]}") for i, p in enumerate(PERSONS)]
olla_items += [write(f"{p} + olla (negative)", f"{NEG[i]} ole", f"{p} {NEG[i]} ole") for i, p in enumerate(PERSONS)]
olla_items += [write("Are you (sinä) tired? Use: väsynyt", ["oletko väsynyt", "oletko sinä väsynyt"], "Oletko (sinä) väsynyt?"),
               write("Is this seat free? (tämä paikka, vapaa)", ["onko tämä paikka vapaa"], "Onko tämä paikka vapaa?")]
T.append(dict(id="olla", icon="🟢", exam=False, title="Olla (to be)", fi="Olla-verbi",
    summary="olen, olet, on… and en ole, et ole…", blocks=olla_blocks, practice=olla_items,
    links=[link("Olla positive: match", "https://wordwall.net/play/96489/406/557"), link("Olla negative: match", "https://wordwall.net/play/96504/204/450")]))

# 9. Genitive
gen_blocks = [
    text("The <strong>genitive</strong> shows who owns something. The ending is <strong>-n</strong> (with KPT change first, if needed)."),
    table(["person", "genitive", "example"], [
        ["minä", "minun (mun)", "Minun nimi on Linh."], ["sinä", "sinun (sun)", "Mikä sinun nimi on?"], ["hän", "hänen (sen)", "Hänen auto on punainen."],
        ["me", "meidän", "Meidän opettaja on Sari."], ["te", "teidän", "Teidän kirja on tässä."], ["he", "heidän (niiden)", "Tuo talo on heidän."]], [1, 2]),
    table(["word", "genitive", "why"], [["Anna", "Annan", "+ n"], ["koulu", "koulun", "+ n"], ["opettaja", "opettajan", "+ n"],
                                        ["Mikko", "Mikon", "KPT kk → k"], ["kauppa", "kaupan", "KPT pp → p"], ["perhe", "perheen", "-e words: + en"]], [1]),
    heading("With kanssa, lähellä, jälkeen"),
    text("These words come <strong>after</strong> a genitive: <strong>minun kanssa</strong> (with me), <strong>koulun lähellä</strong> (near the school), <strong>kolmen jälkeen</strong> (after three)."),
    ex([("Menen elokuviin ystävän kanssa.", "I'm going to the cinema with a friend."), ("Asun aseman lähellä.", "I live near the station."),
        ("Tavataan kurssin jälkeen.", "Let's meet after the course."), ("Kenen tämä puhelin on? – Se on Annan.", "Whose phone is this? – It's Anna's.")]),
    tip("Written (standard) Finnish adds a possessive ending: minun nimeni, sinun nimesi, hänen autonsa, minun kanssani. In everyday speech and in class: minun nimi, minun kanssa."),
]
gen_items = [write(f"Genitive of {a}", b, f"{a} → {b} ({c})") for a, b, c in [["Anna", "Annan", "+ n"], ["koulu", "koulun", "+ n"], ["opettaja", "opettajan", "+ n"], ["Mikko", "Mikon", "kk → k"], ["kauppa", "kaupan", "pp → p"], ["perhe", "perheen", "e → een"], ["ystävä", "ystävän", "+ n"], ["Helsinki", "Helsingin", "nk → ng"]]]
gen_items += [mc("Tuletko ___ kanssa? (minä)", ["minun", "minua", "minulla", "minä"], "minun", "kanssa takes the genitive: minun kanssa."),
              mc("Asun ___ lähellä. (asema)", ["aseman", "asemaa", "asemalla", "asema"], "aseman", "lähellä takes the genitive."),
              mc("___ tämä laukku on? (whose)", ["Kenen", "Kuka", "Kenellä", "Ketä"], "Kenen", "Whose → Kenen?"),
              mc("Mikä ___ osoite on? (sinä)", ["sinun", "sinulla", "sinua", "sinä"], "sinun", "your → sinun.")]
T.append(dict(id="genitive", icon="🔗", exam=False, title="Genitive & kanssa", fi="Genetiivi",
    summary="minun, sinun… Annan, kaupan; kanssa, lähellä, jälkeen.", blocks=gen_blocks, practice=gen_items, links=[]))

# 10. Two verbs + pitää
two_blocks = [
    text("When two verbs come together, the <strong>first is conjugated</strong> and the <strong>second stays in the infinitive</strong> (basic form)."),
    table(["first verb", "meaning", "example"], [
        ["haluta", "to want", "Haluan oppia suomea."], ["voida", "can, may (possible / allowed)", "Voitko auttaa minua?"],
        ["osata", "can, know how (a skill)", "Osaan puhua vähän suomea."], ["saada", "may, be allowed", "Saanko istua tässä?"],
        ["tykätä", "to like (doing)", "Tykkään tanssia."], ["täytyy", "must (never changes; the person is in the genitive: minun, sinun…)", "Minun täytyy lähteä."]], [2]),
    tip("<strong>voida</strong> vs <strong>osata</strong>: Voin laulaa = I'm able to / free to sing (now). Osaan laulaa = I know how to sing (a skill)."),
    heading("Pitää + -sta / -stä (to like something)"),
    text("<strong>Pitää</strong> (type 1, KPT t → d) needs <strong>-sta/-stä</strong> on the thing you like. <strong>Tykätä</strong> (type 4) works the same way (tykkään kahvista), and with an infinitive it means liking to <em>do</em> something (tykkään tanssia, everyday style)."),
    table(["", "pitää", "example"], [["minä", "pidän", "Minä pidän kesästä."], ["sinä", "pidät", "Pidätkö kahvista?"], ["hän", "pitää", "Hän pitää Helsingistä."],
                                    ["me", "pidämme", "Me pidämme teestä."], ["te", "pidätte", "Te pidätte musiikista."], ["he", "pitävät", "He pitävät jäätelöstä."]], [1, 2]),
    ex([("Mistä sinä pidät?", "What do you like?"), ("Minä en pidä kylmästä.", "I don't like the cold."), ("Hän tykkää nukkua.", "He/she likes to sleep.")]),
]
two_items = [
    mc("Haluan ___ (oppia) suomea.", ["oppia", "opin", "oppii", "oppimaan"], "oppia", "Second verb stays in the infinitive."),
    mc("___ uida? (sinä, know how)", ["Osaatko", "Voitko", "Saatko", "Haluaako"], "Osaatko", "A skill → osata: Osaatko uida?"),
    mc("___ auttaa minua? (sinä, are you able / would you)", ["Voitko", "Osaatko", "Pidätkö", "Tykkäätkö"], "Voitko", "Possible/able now → voida: Voitko auttaa?"),
    mc("Minä pidän ___ (kahvi).", ["kahvista", "kahvia", "kahvi", "kahvin"], "kahvista", "pitää + -sta: kahvista."),
    mc("Hän pitää ___ (Helsinki).", ["Helsingistä", "Helsinkistä", "Helsingissä", "Helsinkiä"], "Helsingistä", "-stä + KPT nk → ng: Helsingistä."),
    mc("Me ___ teestä. (pitää)", ["pidämme", "pitämme", "pitävät"], "pidämme", "me = weak: pidämme."),
    mc("I like to dance:", ["Tykkään tanssia.", "Pidän tanssia.", "Tykkään tanssii.", "Pidän tanssin."], "Tykkään tanssia.", "Liking to do something → tykätä + infinitive (pitää needs -sta: pidän tanssimisesta)."),
    write("minä + pitää", "pidän", "t → d for minä: pidän."), write("he + pitää", "pitävät", "he stays strong: pitävät."),
    write("I want to sleep. (haluta, nukkua)", ["haluan nukkua", "minä haluan nukkua"], "Haluan nukkua."),
    write("Can I (may I) come in? (saada, tulla sisään)", ["saanko tulla sisään"], "Saanko tulla sisään?"),
    write("I don't like fish. (pitää, kala)", ["en pidä kalasta", "minä en pidä kalasta"], "En pidä kalasta."),
]
T.append(dict(id="twoverbs", icon="➕", exam=False, title="Two verbs & pitää", fi="Kaksi verbiä, pitää + sta",
    summary="Haluan oppia… Osaan puhua… Pidän kahvista.", blocks=two_blocks, practice=two_items,
    links=[link("Osata, voida, tykätä, haluta", "https://wordwall.net/fi/resource/34457503/osata-voida-tyk%C3%A4t%C3%A4-haluta")]))

# 11. Milloin
mil_blocks = [
    text("To say <strong>when</strong>, Finnish uses different endings for days, months, seasons and parts of the day."),
    table(["what", "ending", "examples"], [
        ["day of the week (once)", "-na / -nä", "maanantaina, tiistaina, sunnuntaina"],
        ["day of the week (every)", "-sin", "maanantaisin (on Mondays), lauantaisin"],
        ["month", "-ssa", "tammikuussa, syyskuussa, joulukuussa"],
        ["season", "-lla / -llä", "keväällä, kesällä, syksyllä, talvella"],
        ["part of the day", "-lla / -llä", "aamulla, päivällä, illalla, yöllä"]], [2]),
    ex([("Milloin sinulla on suomen kurssi? – Tiistaisin ja torstaisin.", "When is your Finnish course? – On Tuesdays and Thursdays."),
        ("Milloin sinulla on syntymäpäivä? – Toukokuussa.", "When is your birthday? – In May."),
        ("Milloin sataa lunta? – Talvella.", "When does it snow? – In winter."),
        ("Milloin me nukumme? – Yöllä.", "When do we sleep? – At night.")]),
    tip("eilen = yesterday, tänään = today, huomenna = tomorrow."),
]
mil = [("maanantai", "on Monday", "maanantaina"), ("perjantai", "on Friday", "perjantaina"), ("lauantai", "on Saturdays", "lauantaisin"),
       ("tiistai", "on Tuesdays", "tiistaisin"), ("tammikuu", "in January", "tammikuussa"), ("heinäkuu", "in July", "heinäkuussa"),
       ("joulukuu", "in December", "joulukuussa"), ("kesä", "in summer", "kesällä"), ("talvi", "in winter", "talvella"),
       ("kevät", "in spring", "keväällä"), ("syksy", "in autumn", "syksyllä"), ("aamu", "in the morning", "aamulla"),
       ("ilta", "in the evening", "illalla"), ("yö", "at night", "yöllä")]
mil_items = [write(f"{b} ({a})", c, f"{a} → {c}") for a, b, c in mil]
T.append(dict(id="milloin", icon="📅", exam=False, title="Milloin? (when)", fi="Milloin?",
    summary="maanantaina, maanantaisin, tammikuussa, kesällä, aamulla.", blocks=mil_blocks, practice=mil_items,
    links=[link("Milloin? (1)", "https://wordwall.net/fi/resource/76628920/milloin"), link("Milloin? (2)", "https://wordwall.net/fi/resource/52572922/milloin")]))

# 12. Kello
hrs = ["yksi", "kaksi", "kolme", "neljä", "viisi", "kuusi", "seitsemän", "kahdeksan", "yhdeksän", "kymmenen", "yksitoista", "kaksitoista"]
abl = ["yhdeltä", "kahdelta", "kolmelta", "neljältä", "viideltä", "kuudelta", "seitsemältä", "kahdeksalta", "yhdeksältä", "kymmeneltä", "yhdeltätoista", "kahdeltatoista"]
kel_blocks = [
    heading("Mitä kello on? / Paljonko kello on? (What time is it?)"),
    table(["time", "Finnish"], [["8.00", "Kello on kahdeksan."], ["10.15", "Kello on varttia yli kymmenen."], ["10.30", "Kello on puoli yksitoista."],
                                ["10.45", "Kello on varttia vaille yksitoista."], ["10.20", "Kello on kaksikymmentä yli kymmenen."], ["10.50", "Kello on kymmentä vaille yksitoista."]], [1]),
    tip("<strong>puoli</strong> looks <strong>forward</strong>: 10.30 = puoli yksitoista (“half to eleven”). vartti = quarter, yli = past, vaille = to."),
    heading("Mihin aikaan? / Monelta? (At what time?)"),
    text("To say <strong>at</strong> a time, the number gets <strong>-lta / -ltä</strong>."),
    table(["hour", "at …"], [[str(i + 1), abl[i]] for i in range(12)], [1]),
    ex([("Mihin aikaan koulu alkaa? – Yhdeksältä.", "What time does school start? – At nine."), ("Monelta nähdään? – Puoli kuudelta.", "What time shall we meet? – At half past five."),
        ("Kurssi on kello 18–20.", "The course is from 6 to 8 pm.")]),
]
kel_items = [mc("10.30 → Kello on…", ["puoli yksitoista", "puoli kymmenen", "kymmenen ja puoli", "varttia yli kymmenen"], "puoli yksitoista", "puoli looks forward: half to eleven."),
             mc("7.15 → Kello on…", ["varttia yli seitsemän", "varttia vaille seitsemän", "puoli kahdeksan", "varttia vaille kahdeksan"], "varttia yli seitsemän", "15 past = varttia yli."),
             mc("8.45 → Kello on…", ["varttia vaille yhdeksän", "varttia yli kahdeksan", "puoli yhdeksän", "varttia vaille kahdeksan"], "varttia vaille yhdeksän", "15 to = varttia vaille + next hour."),
             mc("2.30 → Kello on…", ["puoli kolme", "puoli kaksi", "kaksi ja puoli", "varttia yli kaksi"], "puoli kolme", "puoli + next hour.")]
for i in [0, 2, 3, 6, 7, 8, 9, 10]:
    kel_items.append(write(f"at {i+1} o'clock (Monelta?)", [abl[i], "kello " + abl[i]], f"{hrs[i]} → {abl[i]}"))
T.append(dict(id="kello", icon="🕒", exam=False, title="Telling the time", fi="Mitä kello on? Mihin aikaan?",
    summary="Kello on puoli kolme. Kurssi alkaa yhdeksältä.", blocks=kel_blocks, practice=kel_items,
    links=[link("Mitä kello on? (1)", "https://wordwall.net/fi/resource/25469691/mit%C3%A4-kello-on"), link("Mitä kello on? (2)", "https://wordwall.net/fi/resource/12824909/mit%C3%A4-kello-on"),
           link("Mihin aikaan / monelta", "https://wordwall.net/fi/resource/15273177/mihin-aikaan-monelta")]))

# order: exam topics first, in the teacher's summary order
order = ["verbs", "negative", "partitive", "have", "kpt", "harmony", "questions", "olla", "genitive", "twoverbs", "milloin", "kello"]
T.sort(key=lambda t: order.index(t["id"]))

verbs_list = [{"inf": v[0], "type": v[1], "en": v[2], "forms": conj(v[0])} for v in VERBS] + \
             [{"inf": k, "type": d["type"], "en": d["en"], "forms": conj(k), "irregular": True} for k, d in IRREGULAR.items()]

# validate
for t in T:
    for it in t["practice"]:
        if it["type"] == "mc":
            assert 0 <= it["a"] < len(it["opts"]) and len(set(it["opts"])) == len(it["opts"]), (t["id"], it)
        else:
            assert it["answers"] and all(a.strip() for a in it["answers"]), (t["id"], it)
    assert len(t["practice"]) >= 8, t["id"]

data = {
    "_comment": "Generated by scripts/build_grammar.py. Grammar of the Finnish 1 course, explained in our own words with original examples. Wordwall links are the teacher's.",
    "exam": [t["id"] for t in T if t["exam"]],
    "topics": T,
    "verbs": verbs_list,
}
json.dump(data, open(OUT, "w"), ensure_ascii=False, indent=1)
print({t["id"]: len(t["practice"]) for t in T}, "verbs:", len(verbs_list))
