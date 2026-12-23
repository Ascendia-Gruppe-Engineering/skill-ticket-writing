---
name: ticket-writing
description: >-
  Draft, shorten, or review GitHub issues and Jira tickets. Turn notes, bug
  reports, feature requests, and technical tasks into one clear problem and
  a verifiable definition of done. Use for writing acceptance criteria or
  checking an issue for plain language.
license: MIT
---

# Ticket writing

Write one issue for one problem. After one read, the person doing the work
should know what needs to change and how to verify it.

## Choose the scope

Find the gap between what happens today and what the user needs. If two
changes can ship and close independently, suggest separate issues. Keep
related failure cases with the behaviour they test.

Keep agreed constraints, exact error messages, identifiers, and interface
labels. Link to longer discussions. Drop project history and rejected options.
Keep suggested fixes out of the acceptance criteria unless the team has
agreed on a specific approach.

If a missing decision changes what counts as done, ask one specific question.
For example, "Should the export include the current page or all matching
orders?" If the user wants a draft now, flag the gap outside the issue.
Never invent a cause, target, or edge case.

## Draft the issue

Follow the user's format or the project's template. Otherwise, write a
one-line title and two short sections.

**Title**

Name the change in words people will search for. Replace "Fix filtering"
with "Keep the Paid filter when changing invoice pages".

**Problem**

Describe the current behaviour and its effect in one or two sentences.
Include only the details that apply.

- For a bug, give the shortest known steps to reproduce it and the actual result.
- For a feature, say who needs it and what they cannot do today.
- For a technical task, name the affected component and the failure or risk.
- For an investigation, state the question and why the answer matters.

**Definition of done**

Write one check per required outcome. Most issues need one to three checks.
Give the condition, action, and observable result in plain words. A reviewer
should be able to mark each check pass or fail without asking the author.

"Update the filter logic" describes work. "Filtering works" leaves the result
unclear. Write "With Paid selected, each page shows only paid invoices."

For an investigation, specify what evidence and conclusion to record.
Leave the answer open.

## Use plain, neutral language

- Lead with the main point. Keep each paragraph on one topic. Put short
  conditions before actions. Number longer sequences of steps. Use parallel
  wording for checks.
- Prefer active voice, present tense, and strong verbs. Name the actor unless
  unknown or irrelevant. Address the reader directly in instructions.
  Shorten "Make a selection of Paid" to "Select Paid".
- Keep the subject, verb, and object close together. Aim for one idea and
  at most 25 words per sentence. Vary sentence length naturally.
- Choose familiar words that readers across regions will understand. Use
  one term for each thing. Explain unfamiliar technical terms once. Spell
  out acronyms on first use and omit the acronym if it occurs only once.
- Use "must" for requirements, "must not" for prohibitions, "should" for
  recommendations, and "may" for permission. Avoid "shall". State expected
  behaviour directly in checks.
- Replace vague claims with facts or examples. Use figures when the source
  provides them. State uncertainty once and distinguish assumptions from
  observations.
- Cut hype ("robust", "seamless"), filler ("it is important to note"),
  chatbot phrases ("let's dive in"), and decorative contrasts. Avoid
  rhetorical headings, exclamation marks, and habitual em dashes.
- Delete words that add no meaning. Keep any detail that changes which
  outcomes a reviewer would accept.

## Check the result

- Could every check pass while the problem persists? The filter can still
  say Paid while the list shows unpaid invoices. Check both the label and
  the records.
- Does each check follow from the request? Remove extra requirements and
  generic process checks such as "Code reviewed" unless the template requires them.
- Does each sentence help someone understand, reproduce, implement, or
  verify the change? Cut the rest.

For drafts and rewrites, return only the requested issue text. Preserve the
author's meaning. Omit empty sections and avoid repeating the same outcome
in multiple fields. For reviews, identify specific gaps and suggest the
smallest corrections.

- [GitHub bug](samples/sample_after.txt). Put the title on its own line.
  Use Markdown headings and unchecked task items in the body.
- [Jira feature](samples/jira_after.txt). Use the title as the Summary.
  Put the problem and bulleted checks in the Description. If the project
  has an Acceptance Criteria field, put the checks there once.

If the user requests language metrics, run `python3 scripts/strategy_language_eval.py -`
from the skill directory and pass the issue on standard input. Report the
score and flagged wording separately. Readability scores vary sharply on short
text. The checker cannot tell whether the checks prove the problem is solved.
