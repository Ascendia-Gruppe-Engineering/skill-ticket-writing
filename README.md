# strategy-language

A Claude skill for writing, revising, and **statistically evaluating** strategy, policy, and technical documents in clear, neutral, plain language — and for stripping out hype and "LLM-speak" / "Claudisms".

The skill bundles:

- **A rule set** (`SKILL.md`) distilled from ISO 24495-1, the U.S. Federal Plain Language Guidelines, the GOV.UK content style guide, and the European Commission's *How to Write Clearly*, plus a neutral-tone / anti-hype layer. Every rule is stated inline, so the skill works without web access or a large model's prior knowledge.
- **A deterministic evaluator** (`scripts/strategy_language_eval.py`) that scores a piece of text against those rules and prints a scorecard plus specific flagged lines.

## Repository layout

```
strategy-language/
├── SKILL.md                         # the skill: rules + how to use the evaluator
├── scripts/
│   └── strategy_language_eval.py    # deterministic evaluator (stdlib-only core)
├── config/
│   └── strategy_language.config.json# tune thresholds and word lists, no code edits
├── samples/
│   ├── sample_before.txt            # rule-breaking fixture (should FAIL)
│   └── sample_after.txt             # clean rewrite (should PASS)
├── tests/
│   └── test_eval.py                 # unittest suite over the evaluator
├── .github/workflows/test.yml       # CI: runs the tests on push / PR
├── requirements-optional.txt        # optional accuracy add-ons
├── LICENSE
└── README.md
```

## Quick start

The evaluator needs only Python 3.8+ (standard library) for its core:

```bash
# score a document
python scripts/strategy_language_eval.py samples/sample_before.txt

# machine-readable output
python scripts/strategy_language_eval.py samples/sample_before.txt --json

# read from stdin
cat mydoc.txt | python scripts/strategy_language_eval.py -
```

The exit code is `0` when every threshold passes and `1` otherwise, so it drops straight into CI or a pre-commit hook.

### Example

```
$ python scripts/strategy_language_eval.py samples/sample_after.txt
====================================================================
STRATEGY-LANGUAGE EVALUATION  -  PASS
====================================================================
READABILITY (inline)
  Flesch Reading Ease .......... 56.7  (higher = easier; 60+ plain)
  Flesch-Kincaid Grade ......... 7.3   (US school grade)
  ...
CHECKS
  [PASS] flesch_kincaid_grade <= 14
  [PASS] no 'shall'
  ...
```

## Optional accuracy add-ons

The core runs with zero dependencies. Install any of these to upgrade specific checks; the script auto-detects them and falls back silently when absent:

```bash
pip install -r requirements-optional.txt
python -m spacy download en_core_web_sm   # only needed for --nlp
```

- `--textstat` — readability via the [`textstat`](https://pypi.org/project/textstat/) library instead of the inline formulas.
- `--nlp` — accurate passive-voice detection via [spaCy](https://spacy.io/) dependency parsing (`nsubjpass` / `auxpass` / `csubjpass`) instead of a regex approximation.
- `--proselint` — folds in findings from the [`proselint`](https://github.com/amperser/proselint) CLI.

## Tuning

Thresholds and banned-word lists are data, not code. Edit `config/strategy_language.config.json` (auto-loaded from the working directory, or pass `--config PATH`). Every key is optional:

```json
{
  "thresholds": { "fk_grade_max": 12.0 },
  "long_sentence_words": 20,
  "hype_add": ["best-of-breed"],
  "tics_add": ["moving forward"]
}
```

`*_add` extends a list; `*_remove` deletes an entry. Raise `fk_grade_max` for expert audiences, lower it for the general public. Add new "Claudisms" to `tics_add` or `hype_add` as you spot them.

## What it checks

| Area | Signals |
| --- | --- |
| Readability | Flesch Reading Ease, Flesch-Kincaid grade, Gunning Fog, SMOG, ARI |
| Structure | avg / max sentence length, % of sentences over 25 words |
| Voice | passive-voice share (regex approximation, or spaCy with `--nlp`) |
| Tone | hype words, filler/throat-clearing, chatbot tics / Claudisms (raw and per 1,000 words) |
| Word choice | plain-word swaps, redundant phrases, nominalisations |
| Policy register | `shall` usage, must/should/may mix |
| Misc | em-dash and exclamation density, single-use acronyms |

## Caveats

- Readability formulas and word lists are heuristics. Treat the scorecard as a prompt for judgment, not a verdict.
- Without `--nlp`, passive-voice detection is a regex approximation that will over- and under-flag some sentences.
- Some words (e.g. "align", "landscape") have legitimate uses in policy prose and are in a soft "review" bucket that is flagged but does not fail the run. Move them to `hype_add` / `tics_add` if you want hard failures.

## Running the tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).

## Sources

Plain-language standards: [ISO 24495-1:2023](https://www.iso.org/standard/78907.html), [Federal Plain Language Guidelines](https://www.plainlanguage.gov/guidelines/), [GOV.UK style guide](https://www.gov.uk/guidance/style-guide/a-to-z-of-gov-uk-style), [EC — How to Write Clearly](https://op.europa.eu/en/publication-detail/-/publication/725b7eb0-d92e-11e5-8fea-01aa75ed71a1), [International Plain Language Federation](https://www.iplfederation.org/plain-language/).

AI-writing tells: [Wikipedia — Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [Pangram Labs](https://www.pangram.com/blog/walking-through-ai-phrases), [PlusAI](https://plusai.com/blog/the-most-overused-chatgpt-words/).
