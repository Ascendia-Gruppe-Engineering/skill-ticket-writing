# strategy-language

A portable toolkit for writing, revising, and **statistically evaluating** strategy, policy, and technical documents in clear, neutral, plain language — and for stripping out hype and "LLM-speak" / "Claudisms".

It is deliberately **harness- and model-agnostic**. Use it as a skill inside an agent harness, as a rule set you paste into any model's system prompt, or as a standalone command-line checker that needs no model at all.

The package has two parts:

- **A rule set** (`SKILL.md`) distilled from ISO 24495-1, the U.S. Federal Plain Language Guidelines, the GOV.UK content style guide, and the European Commission's *How to Write Clearly*, plus a neutral-tone / anti-hype layer. Every rule is stated inline, so it works without web access and without relying on a model's prior knowledge of these standards. That makes it usable by small local models as readily as by large hosted ones.
- **A deterministic evaluator** (`scripts/strategy_language_eval.py`) that scores text against those rules and prints a scorecard plus specific flagged lines. It is plain Python with a standard-library-only core, so it runs anywhere and produces identical output regardless of which model (if any) is in the loop.

## Repository layout

```
strategy-language/
├── SKILL.md                          # the rule set + how to use the evaluator
├── scripts/
│   └── strategy_language_eval.py     # deterministic evaluator (stdlib-only core)
├── config/
│   └── strategy_language.config.json # tune thresholds and word lists, no code edits
├── samples/
│   ├── sample_before.txt             # rule-breaking fixture (should FAIL)
│   └── sample_after.txt              # clean rewrite (should PASS)
├── tests/
│   └── test_eval.py                  # unittest suite over the evaluator
├── .github/workflows/
│   ├── test.yml                      # CI: runs tests on push / PR
│   └── release.yml                   # builds and publishes a downloadable .zip
├── requirements-optional.txt         # optional accuracy add-ons
├── LICENSE
└── README.md
```

## Installation

Pick whichever path matches how you work. Only Python 3.8+ is required for the evaluator; nothing else is mandatory.

### 1. Get the files

Clone the repository:

```bash
git clone https://github.com/<your-account>/strategy-language.git
cd strategy-language
```

Or download a prebuilt package from the repository's **Releases** page (`strategy-language-<version>.zip`, produced by the release pipeline described below) and unzip it.

### 2. Use it as a document rule set with any model

The rules in `SKILL.md` (Parts 1–5) are self-contained plain text. To make any chat model write and revise in this style, load them into its instructions:

- **Agent harnesses that read a `SKILL.md`** (for example Claude Code, the Claude Agent SDK, Cowork, or any tool that supports the skill folder convention): copy the `strategy-language/` folder into that tool's skills directory. The harness picks it up from the `name`/`description` frontmatter and loads the body when a drafting, editing, or evaluation task matches.
- **Any other assistant** (a hosted chat model, an IDE assistant, or a local model): paste the contents of `SKILL.md` into the system prompt, a project/custom-instructions field, or a context file. Because the rules do not depend on the model recognising the source standards, the behaviour is consistent across models.

### 3. Use the evaluator as a standalone CLI (no model needed)

The scorer is a normal Python script:

```bash
python scripts/strategy_language_eval.py samples/sample_before.txt
```

Add it to a pre-commit hook or a CI job to gate documents on the plain-language checks. It exits `0` when every threshold passes and `1` otherwise.

### 4. (Optional) Install the accuracy add-ons

The core needs no third-party packages. Install any of these to upgrade specific checks; the script auto-detects them and falls back silently when they are absent:

```bash
pip install -r requirements-optional.txt
python -m spacy download en_core_web_sm   # only needed for --nlp
```

## Quick start

```bash
# score a document
python scripts/strategy_language_eval.py mydoc.txt

# machine-readable output for other tools
python scripts/strategy_language_eval.py mydoc.txt --json

# read from stdin
cat mydoc.txt | python scripts/strategy_language_eval.py -
```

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

The tokeniser is structure-aware. List items, headings and blockquotes are separated from surrounding prose, and hard-wrapped lines are rejoined, so a paragraph followed by a bullet list is not miscounted as one long run-on sentence. A table row is split per cell rather than read as one sentence, and its `| --- |` separator is dropped. Fenced code blocks are skipped, as is an indented block that starts at a paragraph boundary. Sentence splitting also allows for emphasis and closing punctuation between the full stop and the space, so a bold lead-in — `**...the decision.** We tested...` — does not fuse two sentences into one.

## Caveats

- Readability formulas and word lists are heuristics. Treat the scorecard as a prompt for judgment, not a verdict.
- Without `--nlp`, passive-voice detection is a regex approximation that will over- and under-flag some sentences.
- Some words (for example "align", "landscape") have legitimate uses in policy prose and sit in a soft "review" bucket that is flagged but does not fail the run. Move them to `hype_add` / `tics_add` if you want hard failures.

## Running the tests

```bash
python -m unittest discover -s tests -v
```

## Releasing a downloadable package

A GitHub Actions pipeline (`.github/workflows/release.yml`) builds a versioned `strategy-language-<version>.zip` and publishes it two ways:

- **As a GitHub Release asset** — push a version tag and the workflow attaches the zip to a Release, giving a stable public download URL:

  ```bash
  git tag v1.0.0
  git push origin v1.0.0
  ```

- **As a workflow artifact** — every tag build, and any manual run from the Actions tab ("Run workflow"), also uploads the zip as a downloadable artifact for that run.

The `test.yml` workflow runs the unit tests and the sample sanity check on every push and pull request across Python 3.8, 3.11, and 3.12.

## License

MIT — see [LICENSE](LICENSE).

## Sources

Plain-language standards: [ISO 24495-1:2023](https://www.iso.org/standard/78907.html), [Federal Plain Language Guidelines](https://www.plainlanguage.gov/guidelines/), [GOV.UK style guide](https://www.gov.uk/guidance/style-guide/a-to-z-of-gov-uk-style), [EC — How to Write Clearly](https://op.europa.eu/en/publication-detail/-/publication/725b7eb0-d92e-11e5-8fea-01aa75ed71a1), [International Plain Language Federation](https://www.iplfederation.org/plain-language/).

AI-writing tells: [Wikipedia — Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [Pangram Labs](https://www.pangram.com/blog/walking-through-ai-phrases), [PlusAI](https://plusai.com/blog/the-most-overused-chatgpt-words/).
