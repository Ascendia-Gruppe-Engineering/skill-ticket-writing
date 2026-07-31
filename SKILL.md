---
name: strategy-language
description: >-
  Write, revise, or statistically evaluate strategy, policy, and technical
  documents in clear, neutral, plain language. Use this skill whenever the user
  is drafting, editing, reviewing, or scoring a strategy paper, policy document,
  technical strategy, governance memo, standard, briefing, or any formal prose
  that must read plainly and without hype. Also use it when the user asks to
  remove "LLM-speak" or "Claudisms", tone down enthusiasm, enforce a neutral
  register, run a readability/plain-language check, or apply plain-language
  standards such as ISO 24495-1. All rules and the evaluation script are
  contained in the skill itself; do not rely on outside knowledge of these
  standards.
license: MIT
---

# Strategy Language

Write and revise strategy, policy, and technical documents so they read clearly, neutrally, and without hype — and optionally **score** a piece of text against these rules with a deterministic script (`scripts/strategy_language_eval.py`). This skill contains every rule you need. Do **not** rely on your own memory of these standards, and do **not** fetch anything from the web — apply the rules stated below directly. They are drawn from ISO 24495-1, the U.S. Federal Plain Language Guidelines, the GOV.UK content style guide, and the European Commission's "How to Write Clearly", plus a set of anti-hype rules for neutral tone. Sources for a human reader are listed at the end.

## When and how to use this

Apply this skill in three modes:

- **Drafting** new strategy or policy prose: follow the rules (Parts 1–4) as you write.
- **Revising** existing text: read the draft, then rewrite it against the checklist (Part 5). When you revise, briefly note the main changes (e.g. "cut passive voice, removed 6 hype words, split 3 long sentences") so the user can see what moved. Preserve the author's meaning; change wording and structure, not substance. If a change would alter meaning, flag it instead of guessing.
- **Evaluating** a copy/text the user provides: run the deterministic evaluation script in **Part 6**. Use this when the user asks to "score", "check", "measure", "run the numbers on", or "statistically evaluate" a piece of writing, or wants readability metrics and a plain-language report. The script never rewrites — it reports numbers and flagged lines. Pair it with a revise pass if the user wants fixes too.

The goal is prose a busy reader understands on first pass, in a neutral register, with no filler and no enthusiasm. When rules seem to conflict, prefer whatever makes the sentence easier for the reader to understand and act on.

---

## Part 1 — ISO 24495-1 governing principles

ISO 24495-1 defines *plain language* as communication in which the wording, structure, and design let the intended reader easily find, understand, and use the information. It sets four principles. Treat them as the frame for everything else:

1. **Relevant** — Readers get what they need. Include only information the intended reader actually needs for their purpose; cut the rest. Decide who the reader is and what they must know, find, or decide, and write to that.
2. **Findable** — Readers can easily find what they need. Use a logical order, informative headings, and short sections so a reader can locate a point without reading the whole document. Put the most important information where readers look first.
3. **Understandable** — Readers can easily understand what they find on first reading. Use familiar words, short sentences, and explicit connections between ideas. Define any term the reader may not know, once, in plain words.
4. **Usable** — Readers can easily use the information to act. Make instructions and obligations concrete: say who does what, and when. Test against the question "could the reader do the right thing after reading this once?"

ISO 24495-1 also describes a process: identify the reader and purpose, plan and structure the content, draft using plain-language techniques, then evaluate (ideally by checking the document against these principles or with real readers) and revise. Follow that order rather than polishing wording before the structure is right.

---

## Part 2 — Sentence- and word-level rules

These consolidate the Federal Plain Language Guidelines, GOV.UK, and the European Commission guidance. They rarely conflict; where they do, the notes say so.

**Voice and verbs**

- Prefer the **active voice**: "The board approves the budget," not "The budget is approved by the board." Active voice names the actor, so responsibility is clear. Use passive only when the actor is unknown or genuinely irrelevant.
- Use **strong verbs**, not nominalisations (verbs turned into nouns). Write "we decided," not "we made a decision"; "to assess," not "for the assessment of." Nominalisations lengthen sentences and hide who acts.
- Use the **present tense** where possible. It is shorter and more direct than conditional or future constructions.

**Obligations (important for policy and standards)**

- Use **"must"** for a requirement, **"must not"** for a prohibition. Do **not** use "shall" — it is ambiguous (readers disagree on whether it means obligation or prediction) and reads as archaic.
- Use **"may"** for something that is permitted but optional, and **"should"** for a recommendation that is not mandatory. Keep these three (must / should / may) distinct and consistent throughout a document, because in policy the difference is load-bearing.

**Sentences**

- Keep sentences **short — aim for 25 words or fewer**, and vary length so the text does not read mechanically. One main idea per sentence.
- Keep the **subject, verb, and object close together** and near the start of the sentence. Do not open a sentence with a long qualifying clause that makes the reader wait for the point.
- **Front-load**: state the main point first, then the detail, caveats, and conditions. Readers should be able to stop after the first sentence of a paragraph and still have the key message.

**Words**

- Use **common, everyday words**. Prefer the shorter, plainer option: "use" not "utilise", "help" not "facilitate", "about" not "regarding/in respect of", "buy" not "purchase", "start" not "commence", "end" not "terminate", "enough" not "sufficient", "show" not "demonstrate", "under" not "pursuant to".
- **Cut redundancy and filler.** Remove words that add nothing: "in order to" → "to"; "at this point in time" → "now"; "in the event that" → "if"; "due to the fact that" → "because"; "a number of" → "some" or a real number. Test: if you can delete a word and the meaning holds, delete it.
- **Avoid jargon and undefined technical terms.** If a technical term is necessary, define it once in plain words. Do not use a specialist word where a common one carries the same meaning.
- **Minimise abbreviations and acronyms.** Spell a term out the first time with the acronym in brackets, then use the acronym. Do not introduce an acronym you use only once — just use the words.
- **Address the reader directly** where the document allows it (guidance, instructions, internal strategy): use "you" and "we". This is more concrete and shorter than third-person constructions. In formal external policy or legal text where an impersonal register is required, keep the actor explicit by naming the role or body instead.
- **Be concrete, not abstract.** Prefer specific nouns and examples over vague categories. "Reduce onboarding from 10 days to 3" beats "drive efficiencies in the onboarding space."
- **Watch for false friends and locale traps** when writing for a multilingual or international audience: a word that looks the same across languages can mean something different. Choose the plainest unambiguous word.

**Consistency**

- Use the **same word for the same thing** throughout. Elegant variation (swapping synonyms to avoid repetition) confuses readers of policy — they wonder whether a different word means a different thing. Repetition of the key term is a feature, not a flaw.

---

## Part 3 — Structure and layout

- **Organise around the reader's task or questions**, not the history of how the work was done or the org chart. Put things in the order the reader needs them.
- Use **informative headings** that state the content ("How to request an exception"), not vague labels ("General"). A reader scanning only the headings should get the shape of the document.
- Keep **paragraphs short** and focused on one topic. Lead each with its main sentence.
- Use **lists** for a set of parallel items, steps, or conditions — they are easier to scan than the same content buried in a sentence. Keep list items grammatically parallel. Do not overuse lists for ordinary prose; connected argument belongs in sentences.
- Use **tables** for information with two or more dimensions (e.g. option vs. cost vs. owner). A table often replaces several dense paragraphs.
- State **conditions before the action**: "If the request exceeds the threshold, escalate to the sponsor" — the reader knows whether the rule applies before reading what to do.

---

## Part 4 — Neutral tone: remove hype and "LLM-speak" / "Claudisms"

Strategy and policy prose must sound measured and human, not like enthusiastic marketing or a chatbot. These rules exist because generated and promotional text drifts toward inflation, hedging, and filler. Cut all of it.

**Ban hype and empty intensifiers.** Delete or replace: *robust, seamless, cutting-edge, world-class, best-in-class, game-changing, revolutionary, transformative, powerful, comprehensive, holistic, synergy, leverage (as a verb), unlock, supercharge, turbocharge, elevate, empower, streamlined, next-generation, state-of-the-art, exciting, incredible, amazing, vibrant, load-bearing, boasts, bolster, pivotal, innovative, groundbreaking, meticulous(ly), unwavering, paramount, compelling, intricate, multifaceted, unparalleled, treasure trove, rich (metaphorical), key (as filler), vital, crucial, essential (unless literally true).* State what a thing does or delivers instead of how impressive it is.

**Ban filler transitions and throat-clearing.** Cut: *it's important to note that, it's worth noting, it should be noted, needless to say, as we all know, at the end of the day, when it comes to, in today's fast-paced world, in today's digital age, in the ever-evolving landscape of, moreover, furthermore (as decoration), notably, arguably, consequently, in conclusion, that being said.* If a point matters, state it plainly; the reader does not need to be told it is important.

**Ban chatbot tics and "Claudisms".** These are the strongest AI-writing tells. Avoid: *delve / delve into / delving, tapestry / a tapestry of, testament to / stands as a testament, navigate the complexities, embark / embark on a journey, dive in / let's dive in, paving the way, push the boundaries, underscore(s) / underscoring (say "show" or "highlight"), showcase(s) / showcasing, surpass, realm, landscape (metaphorical), harness, foster, on the one hand / on the other hand as padding, not only… but also as decoration, the "it's not about X, it's about Y" contrast reframe, the rule-of-three flourish* (three adjectives or clauses where one would do). Avoid starting sentences with "Certainly," "Indeed," or "Importantly."

**No false balance or hedging pile-ups.** Do not stack qualifiers ("it could potentially perhaps in some cases"). Say what is true, state the real uncertainty once, and stop. If something is a recommendation, say so; if it is a decision, say so.

**No promotional framing of your own document.** Do not describe the strategy as "ambitious," "bold," or "exciting." Let the content carry the weight. Claims should be specific and, where possible, quantified or sourced.

**Punctuation restraint.** Do not use em dashes as a default connector — most can become a comma, full stop, or "because." Avoid exclamation marks in formal documents. Do not use rhetorical questions as headings.

---

## Part 5 — Revision checklist

When drafting or (especially) revising, run the text against this list. Fix every item that fails.

1. **Reader and purpose** — Is it clear who this is for and what they should know or do? Is anything included that this reader does not need? (ISO: relevant)
2. **Main point first** — Does the document, and each section and paragraph, lead with its key message? (ISO: findable)
3. **Headings** — Are headings informative and enough to navigate by?
4. **Active voice** — Is every sentence active unless the actor is genuinely unknown or irrelevant?
5. **Strong verbs** — Any nominalisations ("make a decision", "conduct an assessment") to convert back into verbs?
6. **Obligation words** — Are must / should / may used correctly and consistently? Any "shall" to replace?
7. **Sentence length** — Any sentence over ~25 words or holding more than one idea? Split it.
8. **Word choice** — Any long or specialist word with a plain equivalent? Replace it.
9. **Redundancy** — Any phrase that can be cut or shortened without losing meaning? Cut it.
10. **Jargon and acronyms** — Is every technical term and acronym defined on first use, and every acronym used more than once?
11. **Consistency** — Is the same term used for the same thing throughout?
12. **Concreteness** — Are vague claims replaced with specific, quantified, or sourced statements?
13. **Hype** — Are all words from the banned hype and filler lists (Part 4) gone?
14. **Tone** — Does it read neutral and measured, with no enthusiasm, throat-clearing, or chatbot tics/Claudisms?
15. **Usability** — After one read, could the reader do the right thing? (ISO: usable)

A quick self-test for concision, from the Federal guidelines: try to delete words and see if the meaning survives. If it does, the words were not pulling their weight.

---

## Before / after examples

**Example 1 — hype and passive**
Before: "Our transformative new framework leverages cutting-edge tooling to seamlessly empower teams across the organisation to unlock significant efficiencies."
After: "The framework gives teams shared tooling. In the pilot it cut release time from 5 days to 2."

**Example 2 — nominalisation and filler**
Before: "It is important to note that the implementation of the policy will be undertaken by the operations team in order to ensure compliance."
After: "The operations team implements the policy to ensure compliance."

**Example 3 — obligation clarity**
Before: "Vendors shall provide documentation, and it is expected that reviews will be conducted quarterly."
After: "Vendors must provide documentation. The review team assesses each vendor quarterly."

**Example 4 — front-loading a condition**
Before: "A detailed risk assessment, signed off by the sponsor and reviewed by security, is required before any deployment to production environments can proceed."
After: "Before deploying to production, complete a risk assessment. The sponsor signs it off and security reviews it."

---

## Part 6 — Deterministic evaluation script

To score a piece of text against these rules, run the bundled script `scripts/strategy_language_eval.py`. It is **deterministic** — the same text always produces the same scorecard — and the **core runs with the Python standard library only** (no packages required). Optional flags add accuracy when the relevant libraries are installed; if they are not, the script silently falls back to the built-in methods.

**What it measures.** Readability formulas (Flesch Reading Ease, Flesch-Kincaid grade, Gunning Fog, SMOG, ARI); average and maximum sentence length and the share over 25 words; passive-voice share; hits against the Part-4 hype / filler / chatbot-tic (Claudism) lists (raw and per 1,000 words); available plain-word swaps and redundant phrases; nominalisations; "shall" usage and the must/should/may mix; em-dash and exclamation density; single-use acronyms. It ends with a PASS/FLAG line per threshold and a list of specific flagged lines. It exits 0 if every threshold passes, 1 otherwise (useful in CI).

**How to run it.**

```
python scripts/strategy_language_eval.py mydoc.txt            # text scorecard + flagged lines
python scripts/strategy_language_eval.py mydoc.txt --json     # machine-readable JSON
cat mydoc.txt | python scripts/strategy_language_eval.py -    # read from stdin
python scripts/strategy_language_eval.py mydoc.txt --config config/strategy_language.config.json --textstat --nlp --proselint
```

Optional flags and what they need:
- `--textstat` — use the `textstat` package for readability (`pip install textstat`). Falls back to the inline formulas if absent.
- `--nlp` — use spaCy dependency parsing for accurate passive-voice detection (`pip install spacy && python -m spacy download en_core_web_sm`). Falls back to a regex approximation if absent.
- `--proselint` — also fold in findings from the `proselint` CLI (`pip install proselint`) if it is on PATH.
- `--config FILE` — load a JSON config (see below). If omitted, the script auto-loads `strategy_language.config.json` from the working directory if one exists; otherwise it uses built-in defaults. The scorecard prints which config was used.

**Tuning without editing code.** Thresholds and word lists live in `config/strategy_language.config.json`. Every key is optional; supply only what you want to change. This is where you add new "Claudisms" as they emerge (`tics_add` / `hype_add`), adjust the readability ceiling (`thresholds.fk_grade_max`), or change the long-sentence limit (`long_sentence_words`). The `*_add` keys extend a banned list and `*_remove` keys delete an existing entry, so you adapt the lists to your house style without pasting them wholesale. Keys beginning with `_` are ignored, so you can annotate the file freely.

**Sanity-check pair.** `samples/sample_before.txt` breaks the rules; `samples/sample_after.txt` is the same content rewritten cleanly. `before` should print NEEDS WORK and exit 1; `after` should print PASS and exit 0. The bundled tests in `tests/` assert exactly this.

The thresholds and banned lists in the script mirror Part 4; if you change one, change the other so the script and the prose rules stay in step. When you report results to a user, show the scorecard and the flagged lines, then (if they want fixes) do a Part-5 revise pass on the flagged items rather than pasting raw numbers alone.

---

## Sources (for the human reader)

These are the standards this skill distils, the tools the evaluation script builds on, and references for the AI-writing tells.

Plain-language standards:
- **ISO 24495-1:2023** — *Plain language — Part 1: Governing principles and guidelines.* https://www.iso.org/standard/78907.html
- **Federal Plain Language Guidelines** (U.S., rev. 2011). https://www.plainlanguage.gov/guidelines/
- **GOV.UK content style guide** / Government Digital Service. https://www.gov.uk/guidance/style-guide/a-to-z-of-gov-uk-style
- **How to Write Clearly** — European Commission. https://op.europa.eu/en/publication-detail/-/publication/725b7eb0-d92e-11e5-8fea-01aa75ed71a1
- **International Plain Language Federation.** https://www.iplfederation.org/plain-language/

Evaluation tooling (optional, referenced by the script):
- **textstat** — https://pypi.org/project/textstat/
- **spaCy** — passive-voice detection via nsubjpass / auxpass / csubjpass. https://spacy.io/usage/linguistic-features
- **proselint** — https://github.com/amperser/proselint
- **Vale** — configurable prose linter. https://vale.sh/

AI-writing tells / "Claudisms" (source of the expanded tic and hype lists):
- **Wikipedia: Signs of AI writing.** https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
- **Pangram Labs — AI's most overused phrases.** https://www.pangram.com/blog/walking-through-ai-phrases
- **PlusAI — the most overused ChatGPT words.** https://plusai.com/blog/the-most-overused-chatgpt-words/

*German-language equivalents, if ever needed: Leichte Sprache (Netzwerk Leichte Sprache) and Einfache Sprache (DIN SPEC 33429). Not applied by this skill unless the user asks.*
