# Your drafts

**Two ways to publish your own articles:**
- **Chat desk (recommended):** check and polish your draft in a Claude chat with `MASTER_PROMPT.md`, approve it,
  then put it in `drafts/cases/` (verdicts, updates, open cases, reopenings) or `drafts/ready/` (news reports);
  see the README in each. Published word for word, byline "Written and edited by
  Rishit K. with AI assistance". The check normally runs on Gemini's free requests.
- **Plain draft (below):** put your draft here and the pipeline polishes it for you, byline "Written by Rishit K. ·
  edited with AI assistance". Approved articles in `drafts/cases/` and `drafts/ready/` always go first.

Put the articles you write here, one file per article. Each daily run publishes your oldest waiting draft first,
one per publishing slot (five a day: 8:11, 11:11, 14:11, 17:11 and 20:11 IST, plus the 23:17 catch-up). When no draft is waiting, the AI
finds a story as before.

## How to add a draft (phone or computer)

1. Open this folder on GitHub and tap **Add file → Create new file**.
2. Name it anything ending in `.md`, for example `nvidia-ceo.md`.
3. Write it like this:

```
Jensen Huang resigns as Nvidia CEO; Colette Kress steps in

Write the story in your own words: what happened, who said it, when, and why it matters to readers.
Plain notes are fine. The pipeline turns it into the ColdCaseTech voice and format.

Paste the link to every source you used, anywhere in the text:
https://nvidianews.nvidia.com/...
https://www.reuters.com/...
```

4. Tap **Commit changes**.

## The rules your draft must meet

- **First line = the title.** At least 60 words below it.
- **Links:** at least one link to the company's own announcement or an official body, **or** links to two different
  newsrooms. Accepted: the approved list (`data/sources.json`) plus the newsroom list for your drafts
  (`data/draft_sources.json`: The Guardian, BBC, CNBC, Bloomberg, NYT, Times of India and more). Other links are
  ignored. Up to 15 links are read, in the order they appear.
- **Price tables** (Stock Analysis, Nasdaq) can back share prices and percentage changes only.
- **Paywalls:** the checker can't read most paywalled pages (Bloomberg, NYT, WSJ, FT). A line that rests only on one
  is held, so give each line a readable source too.
- **Official page won't open for the robot?** Some official sites block GitHub's servers (nhtsa.gov,
  news.samsung.com/global) or build the page by script (binance.com). The robot then reads the Internet Archive's
  copy of that same page (up to 3 a run; official pages only, never a newsroom). The article still cites the
  original page. If the Archive has no readable copy either, the note says so: add another official source or two
  of the editor's newsrooms.
- **Every fact must be in one of your linked sources.** Names, numbers, dates, quotes, who said what.
- **No opinions, advice or predictions.** ColdCaseTech reports what sources state.

## What happens next

- **Published:** the article goes live with your byline ("Written by Rishit K. · edited with AI assistance"), and the
  draft moves to `drafts/published/`.
- **Held:** nothing is published. A file named `<your-draft>.NOTE.md` appears next to your draft, listing exactly
  which lines to fix. Edit your draft and commit; the next run tries it again. (A held draft you don't change is
  never retried, so it costs nothing.)

To publish a draft right away instead of waiting for the next slot: **Actions → Daily Cold-Case News Generator →
Run workflow**, set "What to run" to **tech**, then **Run workflow**. This publishes one extra article, using your
oldest waiting draft.

## Want one draft out before all the others?

Add this line on its own, just under the title (any draft, in any of the three folders):

```
first: yes
```

The next run publishes it ahead of everything else, case work included, even if today's report slot is used. The
line itself is never published, and it is used up when the draft is published (the draft moves to
`drafts/published/`). Several drafts with `first: yes` go oldest first. It does not get past the five-a-day limit:
when today's five are out, it goes first tomorrow (or use **Run workflow → tech** above to publish it now).

## When the check stops an article

The check **never changes your text**. It reads your article against your sources once and points at lines:

- **Wrong or missing in the source** (a different number, date, name or status, or a fact no source states): the
  article is held. `<name>.NOTE.md` lists each line and what the source says instead.
- **Small remarks** (wording, tone): the article is published as you wrote it. The remarks are in
  `drafts/published/<name>.CHECK.md`. Read them if you like; nothing has to be done.

**You opened the source and your line is right?** When the note offers it, add this line on its own under the headline
and commit. The article then goes out exactly as you wrote it:

```
checked: yes
```

Use it only after opening the source yourself: our About page tells readers that you did. The line is never published.
It does not work for a source that is missing, unreadable or not on our lists, for a sentence without a link, or for
"Not Delivered" and "Partially Delivered" verdicts the sources do not support. Saying a company failed always needs a
source that says so.
