# Approved articles: news reports

Put articles here that you have already checked with the chat desk (`drafts/MASTER_PROMPT.md`) and approved.
They are published **word for word**, before any plain draft, one per publishing slot.

1. In the chat, wait for **READY FOR THE EDITOR**, read the article, and fix anything you want changed.
2. Here: **Add file → Create new file**, name it e.g. `nvidia-huang-reinstated.md`.
3. Paste the chat's code block (from `# Headline` to the end; the ``` lines can stay or go). **Commit changes.**
   Copy it with the code block's copy button and paste it **straight here**. Going through Google Docs or Word turns
   every line into a heading and adds backslashes; the site repairs that, but a straight paste is safest.

**The shape of the file** (the chat writes all of it; paste it as it is):

```
# Headline
type: closed
verdict: Not Delivered
then: The earlier promise, who made it and when ([Outlet](URL)).
now: What happened ([Outlet](URL)).
summary: One factual sentence for search results and social posts.

The article body...
```

The `verdict`, `then`, `now` and `summary` lines are optional (older files without them still work; the site then
writes them itself), but with them nothing on the page comes from anyone except you and the chat.

**Case work goes in `drafts/cases/` instead** (verdicts, updates, open cases, reopenings): see the README there.
This folder is for news reports. A draft in the wrong folder still publishes, in the right order.

**Want this one out before everything else?** Add `first: yes` on its own line under the headline. The next run
publishes it first, ahead of case work and past the one-report-a-day rule. The line is never published. Details:
`drafts/README.md`.

**Sourcing rule:** at least one official source (the company's own page, an SEC filing, a regulator) or articles
from two different newsrooms. Two TechCrunch articles count as one newsroom.

Before publishing, the site adds the page data and social posts, then checks the article once against your sources.
**It never changes your text.** Every link must be an accepted, readable source. If a line is wrong or missing in the
sources, nothing is published and a `<name>.NOTE.md` appears here with the line and what the source says. Correct it
and commit, or, if you opened the source and your line is right, add `checked: yes` under the headline. Details:
"When the check stops an article" in `drafts/README.md`.

Published articles carry the byline "Written and edited by Rishit K. with AI assistance".
