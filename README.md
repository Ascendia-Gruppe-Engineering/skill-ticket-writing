# Ticket writing

Turn notes into a GitHub issue or Jira ticket that describes one problem and
how to verify the result. The [skill](SKILL.md) also reviews existing tickets
for missing information, vague acceptance criteria, and unnecessary detail.

## Example

A team wants to turn these meeting notes into a technical task.

> The nightly cleanup job only covers invoices. Old exports fill the disk
> and block new exports. We agreed to delete export files older than 30 days
> each night and keep the rest. We could extend the invoice job or use a
> storage rule. It would also be nice to see disk usage on the dashboard.

The ticket keeps the agreed cutoff. It leaves the implementation open and
omits the separate dashboard request.

> **Delete old export files each night**
>
> **Problem**
>
> The cleanup job skips export files. Old exports fill the disk and block new exports.
>
> **Definition of done**
>
> - Each nightly cleanup deletes export files older than 30 days.
> - The cleanup keeps export files that are 30 days old or newer.

Compare the drafts and finished tickets for each tracker.

- **GitHub bug** · [Original report](samples/sample_before.txt) and
  [issue with reproduction steps and a checklist](samples/sample_after.txt)
- **Jira feature** · [Original request](samples/jira_before.txt) and
  [ticket with a check for missing tracking numbers](samples/jira_after.txt)

## Use the skill

Copy this repository into your agent's skills directory as `ticket-writing`,
or unpack the `ticket-writing` folder from a release archive there.
You can also paste [SKILL.md](SKILL.md) into a model's instructions.

Try one of these prompts with your notes or an existing issue.

- "Turn these notes into a GitHub bug report. Keep the reproduction steps short."
- "Rewrite this Jira ticket using our template. Keep the agreed scope."
- "Review this issue. Could we meet all the acceptance criteria and still have the bug?"

The skill follows the project's template when available. By default, it writes
a one-line title, one or two sentences about the problem, and one to three
checks. If a missing decision affects the checks, the skill asks about it.

## Optional language check

The bundled Python checker flags long sentences, passive voice, hype,
filler, and wordy phrases in English. It runs with Python 3.8 or later
and the standard library. The script and configuration keep their original
filenames for compatibility.

```sh
python3 scripts/strategy_language_eval.py samples/sample_after.txt
python3 scripts/strategy_language_eval.py --json - < samples/jira_after.txt
python3 scripts/strategy_language_eval.py --config config/strategy_language.config.json issue.txt
```

Exit code 0 means the text passes the configured thresholds. Exit code 1
means at least one check failed. On a short issue, a single sentence can
change the score substantially. Review flagged wording in context and check
the definition of done separately.

Use [the configuration file](config/strategy_language.config.json) to adjust
thresholds or word lists. Pass it with `--config` or put a copy named
`strategy_language.config.json` in the working directory for automatic loading.

For optional readability, grammar, and style checks, install
[the extra packages](requirements-optional.txt) and use `--textstat`,
`--nlp`, or `--proselint`. The spaCy check also needs
`python3 -m spacy download en_core_web_sm`.

## Tests and releases

Run `python3 -m unittest discover -s tests -v` from the repository root.
Both rough drafts should fail the language check and both rewrites should pass.

The [release workflow](.github/workflows/release.yml) packages the skill as
`ticket-writing-<version>.zip`. Manual runs upload an artifact. Version tags
matching `v*` also attach the archive to a GitHub release.

## License

MIT. See [LICENSE](LICENSE).

## Sources

The plain-language guidance draws on [ISO 24495-1:2023](https://www.iso.org/standard/78907.html), [Federal Plain Language Guidelines](https://www.plainlanguage.gov/guidelines/), [GOV.UK style guide](https://www.gov.uk/guidance/style-guide/a-to-z-of-gov-uk-style), [EC — How to Write Clearly](https://op.europa.eu/en/publication-detail/-/publication/725b7eb0-d92e-11e5-8fea-01aa75ed71a1), and the [International Plain Language Federation](https://www.iplfederation.org/plain-language/).

The lists of overused phrases draw on [Wikipedia — Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), [Pangram Labs](https://www.pangram.com/blog/walking-through-ai-phrases), and [PlusAI](https://plusai.com/blog/the-most-overused-chatgpt-words/).
