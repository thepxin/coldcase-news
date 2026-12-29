# Approved case work

Put case work here once the chat desk ends with **READY FOR THE EDITOR**: verdicts, updates, new open cases and
reopenings. News reports go in `drafts/ready/`. Paste it exactly as in `drafts/ready/README.md` (**Add file →
Create new file**, paste the code block straight from the chat, **Commit changes**).

**The order each run** (the type line and the case: line decide it, so a draft in the wrong folder still goes in the
right order):

1. **Updates** to our open cases. They never take a publishing slot (up to 2 per run).
2. **Verdicts** on our cases.
3. **Reopenings** and **new open cases**.
4. **Verdicts** on promises we never covered.
5. **News reports** from `drafts/ready/`: one a day while case work is waiting, more when nothing else waits.

**Want this one out before everything else?** Add `first: yes` on its own line under the headline. The next run
publishes it first, ahead of case work and past the one-report-a-day rule. The line is never published. Details:
`drafts/README.md`.

**One of our own cases? Add a `case:` line** (the case number from the case page, or the page's address):

```
# Apple now says the OLED iPad mini arrives by March 2027
type: update
case: CC-0018
now: Apple says the OLED iPad mini is now expected by March 2027 ([Apple](URL)).
due: by March 2027
due date: 2027-03-31

Two to four sourced sentences.
```

- `type: closed` + `case:` = **the verdict**. A new article; the original case closes with a dated note linking to
  it, and readers who asked for the verdict get their email.
- `type: update` + `case:` = **an update**. Not a new article and no publishing slot: it is added to the case page
  as a dated update (up to 2 per run). `due:` and `due date:` only when the date moved.
- `type: open` + `case:` = **reopening** a case that has a verdict (only with an official source dated after it).

Every open case and verdict, with its number and days overdue: https://coldcasetech.com/cases.json

**The check never changes your text.** A wrong or missing fact holds the draft with a `.NOTE.md`; correct it, or add
`checked: yes` under the headline if you opened the source and your line is right. Details: `drafts/README.md`.

**Who can say what** (the site checks these before anything else; if one fails, a `.NOTE.md` says why):

- The promise: only the company's or an official body's own page. A news report about a promise does not open a case.
- Delivered: an official source dated after the promise must show it arrived.
- Not Delivered / Partially Delivered: a listed newsroom is fine when it reports what it saw or what the company told
  it on the record. Never "people familiar with the matter".
- Nothing announced since the due date is not an outcome: the case shows "Overdue" and waits.
