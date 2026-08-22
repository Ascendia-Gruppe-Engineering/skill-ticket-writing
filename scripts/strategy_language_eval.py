#!/usr/bin/env python3
"""
strategy_language_eval.py — deterministic statistical evaluator for the
"strategy-language" skill.

Scores a piece of prose against the plain-language and neutral-tone rules in
the strategy-language skill (ISO 24495-1, Federal Plain Language Guidelines,
GOV.UK, EC "How to Write Clearly"). Fully deterministic: the same text always
yields the same scorecard.

CORE (no external packages required):
  - readability formulas (Flesch Reading Ease, Flesch-Kincaid Grade, Gunning
    Fog, ARI, SMOG) implemented inline
  - sentence-length statistics
  - banned hype / filler / chatbot-tic word hits
  - plain-word swaps, redundant phrases, "shall" usage, obligation-word mix
  - regex-approximated passive voice and nominalisations
  - em-dash and exclamation-mark density, single-use acronyms

OPTIONAL (turned on with flags, better accuracy):
  --textstat    use the `textstat` library for readability if installed
  --nlp         use spaCy dependency parsing for passive voice (needs
                `spacy` + `en_core_web_sm`); far more accurate than regex
  --proselint   also run the `proselint` CLI and fold in its findings

USAGE:
  python strategy_language_eval.py mydoc.txt
  python strategy_language_eval.py mydoc.txt --nlp --textstat
  cat mydoc.txt | python strategy_language_eval.py -
  python strategy_language_eval.py mydoc.txt --json > report.json

Exit code is 0 if the document meets every threshold, 1 otherwise (useful in CI).
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter

# Config file auto-detected in the working directory if --config is not given.
DEFAULT_CONFIG_NAME = "strategy_language.config.json"

# ----------------------------------------------------------------------------
# Rule data — kept identical in spirit to the strategy-language skill (Part 4).
# ----------------------------------------------------------------------------

HYPE = [
    "robust", "seamless", "seamlessly", "cutting-edge", "cutting edge",
    "world-class", "world class", "best-in-class", "best in class",
    "game-changing", "game changing", "game-changer", "revolutionary",
    "transformative", "transform", "powerful", "comprehensive", "holistic",
    "synergy", "synergies", "leverage", "leveraging", "unlock", "unlocks",
    "supercharge", "turbocharge", "elevate", "empower", "empowers",
    "streamlined", "streamline", "next-generation", "next generation",
    "next-gen", "state-of-the-art", "state of the art", "exciting",
    "incredible", "amazing", "vibrant", "bold", "ambitious",
    # requested + common AI "inflation" markers
    "load-bearing", "load bearing", "boasts", "boast", "bolster",
    "bolstered", "bolstering", "pivotal", "innovative", "groundbreaking",
    "meticulous", "meticulously", "unwavering", "paramount", "compelling",
    "intricate", "multifaceted", "revolutionize", "revolutionise",
    "treasure trove", "unparalleled", "unrivalled", "unrivaled",
]

# Context-sensitive: flagged for review rather than counted as hard hits.
HYPE_REVIEW = [
    "rich", "key", "vital", "crucial", "essential", "significant",
    "realm", "landscape", "navigate", "resonate", "underpins", "foster",
    "harness", "align", "aligns",
]

FILLER = [
    "it's important to note", "it is important to note", "it's worth noting",
    "it is worth noting", "it should be noted", "needless to say",
    "as we all know", "at the end of the day", "when it comes to",
    "in today's fast-paced world", "in the ever-evolving landscape",
    "in the ever evolving landscape", "moreover", "furthermore",
    "that being said", "first and foremost",
    # transition / throat-clearing tells
    "notably", "arguably", "consequently", "in conclusion",
    "in today's digital age", "in the digital age", "when it comes down to it",
]

TICS = [
    "delve", "delve into", "delving", "tapestry", "a tapestry of",
    "testament to", "stands as a testament", "stands as",
    "navigate the complexities", "navigating the complexities",
    "on the one hand", "on the other hand", "not only", "certainly,",
    "indeed,", "importantly,",
    # phrase-shaped chatbot tells
    "dive in", "let's dive in", "embark on a journey", "embark",
    "paving the way", "paves the way", "push the boundaries",
    "underscore", "underscores", "underscoring", "showcase", "showcases",
    "showcasing", "surpass", "it's not about", "it is not about",
]

# plain word -> preferred replacement
PLAIN_SWAPS = {
    "utilise": "use", "utilize": "use", "utilisation": "use",
    "facilitate": "help", "regarding": "about", "in respect of": "about",
    "with regard to": "about", "purchase": "buy", "commence": "start",
    "terminate": "end", "sufficient": "enough", "demonstrate": "show",
    "pursuant to": "under", "prior to": "before", "subsequent to": "after",
    "in the absence of": "without", "endeavour": "try", "endeavor": "try",
    "ascertain": "find out", "aforementioned": "this", "notwithstanding": "despite",
    "aggregate": "total", "component": "part", "additional": "more",
    "approximately": "about", "expedite": "speed up", "utilising": "using",
}

# wordy phrase -> tighter replacement
REDUNDANT = {
    "in order to": "to", "at this point in time": "now",
    "at this moment in time": "now", "in the event that": "if",
    "in the event of": "if", "due to the fact that": "because",
    "for the purpose of": "to", "with the exception of": "except",
    "a number of": "some", "the majority of": "most",
    "in a timely manner": "promptly", "on a regular basis": "regularly",
    "in the near future": "soon", "has the ability to": "can",
    "is able to": "can", "in conjunction with": "with",
}

OBLIGATION_WORDS = ["must not", "must", "shall not", "shall", "should", "may", "will"]

# be-forms for the regex passive-voice approximation
BE_FORMS = r"(?:am|is|are|was|were|be|been|being|get|gets|got|gotten)"
# nominalisation pattern: weak verb + article + noun ending in a nominal suffix
NOMINAL_VERBS = r"(?:make|makes|made|conduct|conducts|conducted|perform|performs|" \
                r"performed|undertake|undertakes|undertook|provide|provides|" \
                r"carry out|carries out|carried out|give|gives|reach|reaches|" \
                r"achieve|achieves)"
NOMINAL_SUFFIX = r"\w+(?:tion|sion|ment|ance|ence|ability|isation|ization)"

# Irregular past participles that a simple -ed rule would miss.
IRREGULAR_PP = {
    "made", "done", "given", "taken", "seen", "shown", "written", "held",
    "built", "sent", "kept", "found", "brought", "chosen", "driven", "known",
    "drawn", "set", "put", "read", "led", "met", "paid", "left", "told",
    "understood", "approved",  # approved is regular but common in policy
}

# Default pass/fail thresholds (guidance, not law — tune for your audience).
THRESHOLDS = {
    "fk_grade_max": 14.0,           # Flesch-Kincaid grade level ceiling
    "long_sentence_pct_max": 15.0,  # % of sentences over 25 words
    "passive_pct_max": 15.0,        # % of sentences with passive voice
    "hype_per_1000_max": 1.0,       # banned hype hits per 1,000 words
    "filler_per_1000_max": 1.0,     # banned filler hits per 1,000 words
}
LONG_SENTENCE_WORDS = 25


# ----------------------------------------------------------------------------
# Config file: tune thresholds and word lists without editing the code.
# ----------------------------------------------------------------------------

def _extend_unique(base, additions):
    for item in additions:
        if item not in base:
            base.append(item)


def apply_config(cfg):
    """Merge a config dict into the module-level rule data (in place).

    Recognised keys (all optional):
      thresholds          object merged into THRESHOLDS
      long_sentence_words integer, overrides the 25-word ceiling
      hype_add / hype_remove             list of words
      filler_add / filler_remove         list of phrases
      tics_add / tics_remove             list of phrases
      plain_swaps_add                    {term: replacement}
      plain_swaps_remove                 list of terms
      redundant_add                      {phrase: replacement}
      redundant_remove                   list of phrases
    """
    global LONG_SENTENCE_WORDS
    if not isinstance(cfg, dict):
        return
    THRESHOLDS.update(cfg.get("thresholds", {}) or {})
    if "long_sentence_words" in cfg:
        LONG_SENTENCE_WORDS = int(cfg["long_sentence_words"])
    _extend_unique(HYPE, cfg.get("hype_add", []) or [])
    for w in cfg.get("hype_remove", []) or []:
        if w in HYPE:
            HYPE.remove(w)
    _extend_unique(FILLER, cfg.get("filler_add", []) or [])
    for w in cfg.get("filler_remove", []) or []:
        if w in FILLER:
            FILLER.remove(w)
    _extend_unique(TICS, cfg.get("tics_add", []) or [])
    for w in cfg.get("tics_remove", []) or []:
        if w in TICS:
            TICS.remove(w)
    PLAIN_SWAPS.update(cfg.get("plain_swaps_add", {}) or {})
    for w in cfg.get("plain_swaps_remove", []) or []:
        PLAIN_SWAPS.pop(w, None)
    REDUNDANT.update(cfg.get("redundant_add", {}) or {})
    for w in cfg.get("redundant_remove", []) or []:
        REDUNDANT.pop(w, None)


def load_config(path=None):
    """Return (config_dict, source_path) or ({}, None). If path is None, look
    for DEFAULT_CONFIG_NAME in the current directory."""
    if path is None:
        candidate = os.path.join(os.getcwd(), DEFAULT_CONFIG_NAME)
        path = candidate if os.path.isfile(candidate) else None
    if not path:
        return {}, None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh), path


# ----------------------------------------------------------------------------
# Tokenisation and readability (inline, dependency-free)
# ----------------------------------------------------------------------------

# Lines that are structural, not prose sentences: markdown/plain list items,
# numbered items, headings and blockquotes. These usually have no terminal
# punctuation, so treating them as prose would glue a whole list onto the
# paragraph above it and report one giant run-on "sentence".
LIST_MARKER = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|#{1,6}\s+|>\s+)")

# A table row is structural too, but each cell is its own scrap of prose. A row
# read as one unit reports a 30-word "sentence" that nobody wrote.
TABLE_ROW = re.compile(r"^\s*\|")
TABLE_SEPARATOR = re.compile(r"^\s*\|[\s:|+-]*\|?\s*$")

# Fenced code carries no prose at all.
CODE_FENCE = re.compile(r"^\s*(?:```|~~~)")
INDENTED_CODE = re.compile(r"^ {4,}\S")

# Emphasis and closing punctuation may sit between the full stop and the space:
#
#     ...and its size is the decision.** We tested eight other variables...
#
# Without allowing for them the lookbehind sees `*`, declines to split, and
# fuses two ordinary sentences into one long one. Markdown that leads a
# paragraph with a bold clause trips this on almost every paragraph.
_CLOSERS = r"[*_`\"')\]]*"
_OPENERS = r"[\"'(\[*_`]*"
_SENT_SPLIT = rf"(?<=[.!?]){_CLOSERS}\s+(?={_OPENERS}[A-Z0-9])"


def _split_prose(chunk):
    return [p.strip() for p in re.split(_SENT_SPLIT, chunk.strip()) if p.strip()]


def split_sentences(text):
    """Deterministic, structure-aware splitter.

    Blank lines and structural lines (list items, headings, table rows) end a
    unit. Consecutive plain prose lines are joined first, so hard-wrapped
    paragraphs are not over-split, then divided on sentence-ending punctuation.
    Each list item is its own unit even without a full stop, which stops a
    bulleted list from being counted as one long, passive sentence.

    Code carries no prose, so fenced blocks are skipped outright and so is an
    indented block that starts at a paragraph boundary. A table row is split
    per cell rather than read as one long sentence, and its `| --- |` separator
    is dropped.
    """
    segments, buffer = [], []
    in_fence = False

    def flush():
        if buffer:
            segments.extend(_split_prose(" ".join(buffer)))
            buffer.clear()

    for raw in text.splitlines():
        line = raw.strip()

        if CODE_FENCE.match(raw):
            flush()
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        if not line:
            flush()
            continue

        # An indented block only reads as code at a paragraph boundary. Inside
        # a wrapped paragraph the same indentation is continuation prose.
        if INDENTED_CODE.match(raw) and not buffer:
            continue

        if TABLE_ROW.match(raw):
            flush()
            if TABLE_SEPARATOR.match(raw):
                continue
            for cell in line.strip("|").split("|"):
                segments.extend(_split_prose(cell))
            continue

        if LIST_MARKER.match(raw):
            flush()
            content = LIST_MARKER.sub("", raw, count=1).strip()
            segments.extend(_split_prose(content))
        else:
            buffer.append(line)
    flush()
    return segments


def words_of(text):
    return re.findall(r"[A-Za-z']+", text)


def count_syllables(word):
    word = word.lower()
    if not word:
        return 0
    vowels = "aeiouy"
    count, prev_vowel = 0, False
    for ch in word:
        is_vowel = ch in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel
    if word.endswith("e") and count > 1:
        count -= 1
    return max(count, 1)


def readability_inline(text):
    sentences = split_sentences(text)
    words = words_of(text)
    n_sent = max(len(sentences), 1)
    n_words = max(len(words), 1)
    syllables = sum(count_syllables(w) for w in words)
    complex_words = sum(1 for w in words if count_syllables(w) >= 3)
    chars = sum(len(w) for w in words)

    asl = n_words / n_sent            # avg sentence length (words)
    asw = syllables / n_words         # avg syllables per word

    flesch = 206.835 - 1.015 * asl - 84.6 * asw
    fk_grade = 0.39 * asl + 11.8 * asw - 15.59
    gunning_fog = 0.4 * (asl + 100 * (complex_words / n_words))
    ari = 4.71 * (chars / n_words) + 0.5 * asl - 21.43
    smog = 1.0430 * ((complex_words * (30 / n_sent)) ** 0.5) + 3.1291

    return {
        "flesch_reading_ease": round(flesch, 1),
        "flesch_kincaid_grade": round(fk_grade, 1),
        "gunning_fog": round(gunning_fog, 1),
        "automated_readability_index": round(ari, 1),
        "smog_index": round(smog, 1),
        "source": "inline",
    }


def readability_textstat(text):
    try:
        import textstat
    except ImportError:
        return None
    return {
        "flesch_reading_ease": round(textstat.flesch_reading_ease(text), 1),
        "flesch_kincaid_grade": round(textstat.flesch_kincaid_grade(text), 1),
        "gunning_fog": round(textstat.gunning_fog(text), 1),
        "automated_readability_index": round(textstat.automated_readability_index(text), 1),
        "smog_index": round(textstat.smog_index(text), 1),
        "source": "textstat",
    }


# ----------------------------------------------------------------------------
# Passive voice
# ----------------------------------------------------------------------------

def passive_sentences_regex(sentences):
    """Approximate: be-form followed within 3 tokens by a past participle."""
    flagged = []
    pat = re.compile(
        r"\b" + BE_FORMS + r"\b(?:\s+\w+){0,2}\s+(\w+ed|\w+en)\b", re.IGNORECASE
    )
    for i, s in enumerate(sentences):
        if pat.search(s):
            flagged.append(i)
            continue
        # catch irregular participles after a be-form
        toks = words_of(s.lower())
        for j, t in enumerate(toks[:-1]):
            if re.fullmatch(BE_FORMS, t) and any(
                toks[k] in IRREGULAR_PP for k in range(j + 1, min(j + 4, len(toks)))
            ):
                flagged.append(i)
                break
    return sorted(set(flagged))


def passive_sentences_spacy(sentences):
    try:
        import spacy
    except ImportError:
        return None
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        return None
    flagged = []
    for i, s in enumerate(sentences):
        doc = nlp(s)
        if any(tok.dep_ in ("nsubjpass", "auxpass", "csubjpass") for tok in doc):
            flagged.append(i)
    return sorted(set(flagged))


# ----------------------------------------------------------------------------
# Lexical / phrase scans
# ----------------------------------------------------------------------------

def find_terms(text_lower, terms):
    """Return Counter of hits for a list of literal terms (word-boundary aware)."""
    hits = Counter()
    for term in terms:
        if re.search(r"\w$", term) and re.search(r"^\w", term):
            pat = r"\b" + re.escape(term) + r"\b"
        else:
            pat = re.escape(term)
        n = len(re.findall(pat, text_lower))
        if n:
            hits[term] = n
    return hits


def find_map(text_lower, mapping):
    hits = {}
    for term, repl in mapping.items():
        pat = r"\b" + re.escape(term) + r"\b"
        n = len(re.findall(pat, text_lower))
        if n:
            hits[term] = (n, repl)
    return hits


def find_nominalisations(text):
    pat = re.compile(
        NOMINAL_VERBS + r"\s+(?:a|an|the)\s+(" + NOMINAL_SUFFIX + r")\b",
        re.IGNORECASE,
    )
    return [m.group(0) for m in pat.finditer(text)]


def find_single_use_acronyms(text):
    acronyms = re.findall(r"\b[A-Z]{2,6}s?\b", text)
    counts = Counter(a.rstrip("s") for a in acronyms)
    return sorted(a for a, c in counts.items() if c == 1)


# ----------------------------------------------------------------------------
# proselint (optional)
# ----------------------------------------------------------------------------

def run_proselint(text):
    if shutil.which("proselint") is None:
        return None
    try:
        proc = subprocess.run(
            ["proselint", "--json", "-"], input=text, capture_output=True,
            text=True, timeout=60,
        )
        data = json.loads(proc.stdout or "{}")
        return data.get("data", {}).get("errors", [])
    except Exception:
        return None


# ----------------------------------------------------------------------------
# Line lookup for flagged output
# ----------------------------------------------------------------------------

def line_index(text):
    """Map a character offset to a 1-based line number."""
    starts, pos = [], 0
    for line in text.splitlines(keepends=True):
        starts.append(pos)
        pos += len(line)
    def lookup(offset):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= offset:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1
    return lookup


# ----------------------------------------------------------------------------
# Main evaluation
# ----------------------------------------------------------------------------

def evaluate(text, use_textstat=False, use_nlp=False, use_proselint=False):
    tl = text.lower()
    sentences = split_sentences(text)
    words = words_of(text)
    n_words = max(len(words), 1)
    n_sent = max(len(sentences), 1)
    per1000 = lambda n: round(n / n_words * 1000, 2)

    # readability
    read = None
    if use_textstat:
        read = readability_textstat(text)
    if read is None:
        read = readability_inline(text)

    # sentence length
    lengths = [len(words_of(s)) for s in sentences]
    long_sents = [(i, lengths[i]) for i in range(n_sent) if lengths[i] > LONG_SENTENCE_WORDS]
    avg_len = round(sum(lengths) / n_sent, 1)
    max_len = max(lengths) if lengths else 0
    long_pct = round(len(long_sents) / n_sent * 100, 1)

    # passive
    passive_method = "regex-approx"
    passive = None
    if use_nlp:
        passive = passive_sentences_spacy(sentences)
        if passive is not None:
            passive_method = "spacy"
    if passive is None:
        passive = passive_sentences_regex(sentences)
    passive_pct = round(len(passive) / n_sent * 100, 1)

    # lexical scans
    hype = find_terms(tl, HYPE)
    hype_review = find_terms(tl, HYPE_REVIEW)
    filler = find_terms(tl, FILLER)
    tics = find_terms(tl, TICS)
    swaps = find_map(tl, PLAIN_SWAPS)
    redundant = find_map(tl, REDUNDANT)
    nominal = find_nominalisations(text)
    single_acronyms = find_single_use_acronyms(text)

    hype_total = sum(hype.values())
    filler_total = sum(filler.values())
    tics_total = sum(tics.values())

    # obligation words
    oblig = {}
    for w in OBLIGATION_WORDS:
        oblig[w] = len(re.findall(r"\b" + re.escape(w) + r"\b", tl))
    # de-double-count: "must not" already counted separately from "must"
    oblig["must"] = max(oblig["must"] - oblig["must not"], 0)
    oblig["shall"] = max(oblig["shall"] - oblig["shall not"], 0)
    shall_total = oblig["shall"] + oblig["shall not"]

    em_dashes = text.count("—")
    exclamations = text.count("!")

    proselint_errors = run_proselint(text) if use_proselint else None

    # ---- pass/fail ----
    checks = {
        "flesch_kincaid_grade <= %.0f" % THRESHOLDS["fk_grade_max"]:
            read["flesch_kincaid_grade"] <= THRESHOLDS["fk_grade_max"],
        "long_sentences <= %.0f%%" % THRESHOLDS["long_sentence_pct_max"]:
            long_pct <= THRESHOLDS["long_sentence_pct_max"],
        "passive <= %.0f%%" % THRESHOLDS["passive_pct_max"]:
            passive_pct <= THRESHOLDS["passive_pct_max"],
        "hype per 1000 <= %.1f" % THRESHOLDS["hype_per_1000_max"]:
            per1000(hype_total) <= THRESHOLDS["hype_per_1000_max"],
        "filler per 1000 <= %.1f" % THRESHOLDS["filler_per_1000_max"]:
            per1000(filler_total) <= THRESHOLDS["filler_per_1000_max"],
        "no 'shall'": shall_total == 0,
    }
    passed = all(checks.values())

    return {
        "summary": {
            "words": n_words, "sentences": n_sent,
            "avg_sentence_length": avg_len, "max_sentence_length": max_len,
            "long_sentence_pct": long_pct,
            "passive_pct": passive_pct, "passive_method": passive_method,
            "hype_per_1000": per1000(hype_total),
            "filler_per_1000": per1000(filler_total),
            "tics_per_1000": per1000(tics_total),
            "em_dashes": em_dashes, "exclamations": exclamations,
        },
        "readability": read,
        "obligation_words": oblig,
        "counts": {
            "hype": hype_total, "filler": filler_total, "tics": tics_total,
            "plain_word_swaps": sum(v[0] for v in swaps.values()),
            "redundant_phrases": sum(v[0] for v in redundant.values()),
            "nominalisations": len(nominal),
            "single_use_acronyms": len(single_acronyms),
        },
        "details": {
            "hype": dict(hype), "hype_review": dict(hype_review),
            "filler": dict(filler), "tics": dict(tics),
            "plain_word_swaps": {k: {"count": v[0], "use": v[1]} for k, v in swaps.items()},
            "redundant_phrases": {k: {"count": v[0], "use": v[1]} for k, v in redundant.items()},
            "nominalisations": nominal, "single_use_acronyms": single_acronyms,
            "long_sentences": [{"index": i, "words": w} for i, w in long_sents],
            "passive_sentence_indices": passive,
        },
        "sentences": sentences,
        "checks": checks,
        "passed": passed,
        "proselint": proselint_errors,
    }


# ----------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------

def bar(label, value, target, worse_is_high=True):
    ok = value <= target if worse_is_high else value >= target
    mark = "PASS" if ok else "FLAG"
    return "  [%s] %-34s %8s   (target %s %s)" % (
        mark, label, value, "<=" if worse_is_high else ">=", target
    )


def render_text(r):
    s, rd, c = r["summary"], r["readability"], r["counts"]
    out = []
    out.append("=" * 68)
    out.append("STRATEGY-LANGUAGE EVALUATION  —  %s" % ("PASS" if r["passed"] else "NEEDS WORK"))
    out.append("=" * 68)

    out.append("\nREADABILITY (%s)" % rd["source"])
    out.append("  Flesch Reading Ease .......... %s  (higher = easier; 60+ plain)" % rd["flesch_reading_ease"])
    out.append("  Flesch-Kincaid Grade ......... %s  (US school grade)" % rd["flesch_kincaid_grade"])
    out.append("  Gunning Fog .................. %s" % rd["gunning_fog"])
    out.append("  SMOG ......................... %s" % rd["smog_index"])
    out.append("  Automated Readability Index .. %s" % rd["automated_readability_index"])

    out.append("\nSTRUCTURE")
    out.append("  Words / Sentences ............ %s / %s" % (s["words"], s["sentences"]))
    out.append("  Avg / Max sentence length .... %s / %s words" % (s["avg_sentence_length"], s["max_sentence_length"]))
    out.append("  Sentences over %d words ....... %s%%" % (LONG_SENTENCE_WORDS, s["long_sentence_pct"]))
    out.append("  Passive voice (%s) .......... %s%% of sentences" % (s["passive_method"], s["passive_pct"]))

    out.append("\nTONE / WORD CHOICE  (raw count | per 1,000 words)")
    out.append("  Hype words ................... %s | %s" % (c["hype"], s["hype_per_1000"]))
    out.append("  Filler / throat-clearing ..... %s | %s" % (c["filler"], s["filler_per_1000"]))
    out.append("  Chatbot tics ................. %s | %s" % (c["tics"], s["tics_per_1000"]))
    out.append("  Nominalisations .............. %s" % c["nominalisations"])
    out.append("  Plain-word swaps available ... %s" % c["plain_word_swaps"])
    out.append("  Redundant phrases ............ %s" % c["redundant_phrases"])
    out.append("  Single-use acronyms .......... %s" % c["single_use_acronyms"])
    out.append("  Em-dashes / Exclamations ..... %s / %s" % (s["em_dashes"], s["exclamations"]))

    oblig = r["obligation_words"]
    out.append("\nOBLIGATION WORDS  (must=requirement, should=recommendation, may=optional)")
    out.append("  must=%d  must not=%d  should=%d  may=%d  will=%d  shall=%d  shall not=%d"
               % (oblig["must"], oblig["must not"], oblig["should"], oblig["may"],
                  oblig["will"], oblig["shall"], oblig["shall not"]))

    out.append("\nCHECKS")
    for label, ok in r["checks"].items():
        out.append("  [%s] %s" % ("PASS" if ok else "FLAG", label))

    # flagged lines
    out.append("\nFLAGGED LINES")
    flagged = []
    d = r["details"]
    for term, n in sorted(d["hype"].items()):
        flagged.append(("hype", "%r x%d — delete or state the fact plainly" % (term, n)))
    for term, n in sorted(d["filler"].items()):
        flagged.append(("filler", "%r x%d — cut; say the point directly" % (term, n)))
    for term, n in sorted(d["tics"].items()):
        flagged.append(("tic", "%r x%d" % (term, n)))
    for term, info in sorted(d["plain_word_swaps"].items()):
        flagged.append(("word", "%r x%d -> use %r" % (term, info["count"], info["use"])))
    for term, info in sorted(d["redundant_phrases"].items()):
        flagged.append(("wordy", "%r x%d -> %r" % (term, info["count"], info["use"])))
    for nz in d["nominalisations"]:
        flagged.append(("nominal", "%r -> use a verb (e.g. 'decide', 'assess')" % nz))
    for term in d["hype_review"]:
        flagged.append(("review", "%r — keep only if literally true" % term))
    for term in d["single_use_acronyms"]:
        flagged.append(("acronym", "%r used once — spell it out instead" % term))
    for item in d["long_sentences"]:
        snippet = r["sentences"][item["index"]]
        snippet = (snippet[:80] + "...") if len(snippet) > 80 else snippet
        flagged.append(("long", "%d words: %s" % (item["words"], snippet)))
    for i in d["passive_sentence_indices"]:
        snippet = r["sentences"][i]
        snippet = (snippet[:80] + "...") if len(snippet) > 80 else snippet
        flagged.append(("passive", snippet))

    if flagged:
        for kind, msg in flagged:
            out.append("  - [%-8s] %s" % (kind, msg))
    else:
        out.append("  (none)")

    if r.get("proselint"):
        out.append("\nPROSELINT")
        for e in r["proselint"][:40]:
            out.append("  - L%s: %s (%s)" % (e.get("line"), e.get("message"), e.get("check")))

    out.append("\n" + "=" * 68)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Deterministic plain-language evaluator for strategy/policy prose.")
    ap.add_argument("path", help="text file to evaluate, or '-' for stdin")
    ap.add_argument("--textstat", action="store_true", help="use textstat library for readability if installed")
    ap.add_argument("--nlp", action="store_true", help="use spaCy for accurate passive-voice detection if installed")
    ap.add_argument("--proselint", action="store_true", help="also run the proselint CLI if installed")
    ap.add_argument("--config", metavar="FILE", help="JSON config to tune thresholds and word lists "
                    "(default: auto-detect %s in the working directory)" % DEFAULT_CONFIG_NAME)
    ap.add_argument("--json", action="store_true", help="emit JSON instead of the text scorecard")
    args = ap.parse_args()

    try:
        cfg, cfg_source = load_config(args.config)
    except (OSError, ValueError) as exc:
        print("Config error: %s" % exc, file=sys.stderr)
        sys.exit(2)
    apply_config(cfg)

    text = sys.stdin.read() if args.path == "-" else open(args.path, encoding="utf-8").read()
    if not text.strip():
        print("No text provided.", file=sys.stderr)
        sys.exit(2)

    r = evaluate(text, use_textstat=args.textstat, use_nlp=args.nlp, use_proselint=args.proselint)
    r["config_source"] = cfg_source

    if args.json:
        r.pop("sentences", None)  # keep JSON compact
        print(json.dumps(r, indent=2))
    else:
        print(render_text(r))
        print("Config: %s" % (cfg_source if cfg_source else "built-in defaults"))

    sys.exit(0 if r["passed"] else 1)


if __name__ == "__main__":
    main()
