---
title: "npm now targets February 28, 2027, not January 2027, to end bypass-token direct publishing"
date: "2026-12-15T14:53:19Z"
description: "npm targets February 28, 2027, to end direct publishing with granular access tokens that bypass two-factor authentication, GitHub states."
tags: ["Tech", "Software"]
desk: "tech"
case_id: "CC-0184"
verdict: ""
status: "open"
due: "February 28, 2027"
due_by: "2027-02-28"
then: "GitHub stated on July 31, 2026 that npm tokens configured to bypass two-factor authentication would lose direct publish, targeting January 2027 ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/))."
now: "GitHub stated on December 14, 2026 that npm is targeting February 28, 2027, to end direct publishing with tokens that bypass two-factor authentication ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/))."
verified: "2026-12-15"
toolkit: "general"
checked: "2026-12-15"
sourcing: "approved"
models: ["claude-haiku-5-5", "claude-sonnet-5-5"]
byline: "Rishit K."
origin: "editor"
products: ["npm"]
product_kind: "devices"

sources:
  - outlet: "GitHub"
    tier: "A"
    kind: "official"
    date: "2026-07-31"
    title: "Restricting npm bypass-2FA granular access tokens"
    url: "https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/"
  - outlet: "GitHub"
    tier: "A"
    kind: "official"
    date: "2026-12-14"
    title: "npm to end direct publishing with bypass-2FA tokens"
    url: "https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/"
social:
  hook: "npm targets February 28, 2027, to end direct publishing with bypass tokens. Those tokens will then expire automatically."
  x: "npm targets February 28, 2027, to end direct publishing with bypass tokens. Those tokens will then expire automatically.\n\nOpen case: due February 28, 2027. We check every day.\n\nEvery line sourced: https://coldcasetech.com/posts/2026-12-15-npm-bypass-token-direct-publishing-deadline/\n\n#Software #TechNews"
  instagram: "npm targets February 28, 2027, to end direct publishing with bypass tokens. Those tokens will then expire automatically.\n\nnpm targets February 28, 2027, to end direct publishing with granular access tokens that bypass two-factor authentication, GitHub states.\n\nOpen case: due February 28, 2027. We check every day.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #software #technews #tech"
  tags: []
  replies: ["GitHub's changelog dated December 14, 2026 says npm is targeting February 28, 2027, to end direct publishing with bypass tokens.", "The July 31, 2026 changelog had set January 2027 for the same update. The clock now points to February 28, 2027.", "Direct publishing with two-factor authentication remains available. Will your workflow move to trusted publishing before that date?"]
  reel: ["GitHub says npm targets February 28, 2027, to end bypass token publishing.", "Scheduled, with no source yet stating that the change has taken effect.", "Existing bypass tokens with direct publishing access will expire automatically."]
snapshots:
  - date: "2026-12-15"
    url: "https://web.archive.org/web/20261215145421/https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/"
cover:
  image: "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&w=1200&q=80"
  alt: "npm now targets February 28, 2027, not January 2027, to end bypass-token direct publishing"
  relative: false
draft: false
---

npm is targeting February 28, 2027, to end direct publishing with granular access tokens that bypass two-factor authentication, according to a GitHub changelog post dated December 14, 2026 ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)). When the change takes effect, npm will automatically expire all such tokens that have direct-publishing access, the post states ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

In a changelog post dated July 31, 2026, GitHub stated that these tokens would also lose direct publish and that npm was targeting January 2027 for that update ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)). Their publishing surface would reduce to reading private packages and staging a publish, which a maintainer approves with two-factor authentication, according to that post ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).

The December post directs anyone whose workflow uses one of these tokens to switch to trusted publishing to keep publishing directly from continuous integration ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)). Alternatively, a workflow can use a new bypass token for staged publishing, in which a maintainer approves each release with two-factor authentication ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)). Direct publishing with two-factor authentication remains available, the post adds ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

The July post also stated that tokens configured to bypass two-factor authentication can no longer perform sensitive account, organisation and package management actions, which now require an interactive challenge ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)). GitHub described that step as closing "one of the largest credential-based attack surfaces on the registry" ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)). Previously, an attacker could use a leaked bypass token to take over an account, mint new tokens and add a maintainer, according to the same post ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| End of direct publishing with bypass tokens | Targeted for February 28, 2027 | Targeted by npm | [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |
| Target stated in July | January 2027 | December post states February 28, 2027 | [GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/), [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |
| Existing bypass tokens with direct-publishing access | Expired automatically when the change takes effect | Stated by GitHub | [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |
| Direct publishing with two-factor authentication | Remains available | Stated by GitHub | [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |

## Timeline

- **2026-07-08**: GitHub stated that it announced the deprecation that the July 31 changelog post says it continues ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
- **2026-07-31**: GitHub stated that bypass tokens can no longer perform sensitive account actions and set a January 2027 target for ending their direct publishing ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
- **2026-12-14**: GitHub stated that npm is targeting February 28, 2027, for the change ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).
- **2027-02-28**: The date npm is targeting to end direct publishing with bypass tokens ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

## Details (as Reported)

- The July post states that the change affects only npm granular access tokens, not GitHub personal access tokens, GitHub App tokens or GITHUB_TOKEN in Actions ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
- The December post points users to the npm migration roadmap in GitHub Community for planned improvements to staged and trusted publishing ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

{{< recommend >}}


## What Is Not Yet Confirmed

The sources do not list open questions.

