---
title: "GitHub will require expiring user tokens for new apps starting January 5, 2027"
date: "2026-12-08T08:44:32Z"
description: "GitHub will require expiring user access tokens for newly registered GitHub Apps and OAuth apps on GitHub.com and GHE.com from January 5, 2027."
tags: ["Tech", "Platforms"]
desk: "tech"
case_id: "CC-0150"
verdict: ""
status: "open"
due: "January 5, 2027"
due_by: "2027-01-05"
then: "On December 4, 2026, GitHub announced that newly registered GitHub Apps and OAuth apps will support only expiring user access tokens starting January 5, 2027 ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/))."
now: "Expiring user tokens were already turned on by default for new apps, although developers could opt out during registration, according to GitHub ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/))."
verified: "2026-12-08"
toolkit: "privacy"
checked: "2026-12-08"
sourcing: "approved"
models: ["claude-haiku-5-5", "claude-sonnet-5-5"]
byline: "Rishit K."
origin: "editor"
edited: "editor"

sources:
  - outlet: "GitHub"
    tier: "A"
    kind: "official"
    date: "2026-12-04"
    title: "New GitHub Apps and OAuth apps require expiring user tokens"
    url: "https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/"
social:
  hook: "GitHub will require expiring user access tokens for newly registered GitHub Apps and OAuth apps on GitHub.com and GHE.com from January 5, 2027."
  x: "GitHub will require expiring user access tokens for newly registered GitHub Apps and OAuth apps on GitHub.com and GHE.com from January 5, 2027.\n\nOpen case: due January 5, 2027. We check every day.\n\nEvery line sourced: https://coldcasetech.com/posts/2026-12-08-github-expiring-user-tokens-new-apps/\n\n#GitHub #BigTech"
  instagram: "GitHub will require expiring user access tokens for newly registered GitHub Apps and OAuth apps on GitHub.com and GHE.com from January 5, 2027.\n\nOpen case: due January 5, 2027. We check every day.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #github #bigtech #technews #tech"
  tags: ["GitHub"]
snapshots:
  - date: "2026-12-08"
    url: "https://web.archive.org/web/20261206001355/https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/"
cover:
  image: "https://images.unsplash.com/photo-1510511459019-5dda7724fd87?auto=format&fit=crop&w=1200&q=80"
  alt: "GitHub will require expiring user tokens for new apps starting January 5, 2027"
  relative: false
draft: false
---

GitHub announced on December 4, 2026, that newly registered GitHub Apps and OAuth apps will support only expiring user access tokens starting January 5, 2027 ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

Expiring user tokens were already turned on by default for new apps, the company explained, but developers could opt out during registration and issue user tokens that never expired ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)). From January 5, 2027, the setting to opt out of user token expiration will no longer be available ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

In its announcement, the company stated that a non-expiring token stays valid until it is revoked, and that a leaked token can be used indefinitely ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

Under the new arrangement, user access tokens for new apps expire after eight hours ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)). An app then uses the refresh token it receives to get a new access token without asking the user to sign in again ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

The change applies to GitHub.com and GHE.com ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)). Tokens issued before January 5, 2027, are not affected, according to the company ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

Before registering a new app, developers are advised to make sure that their app or authentication software development kit supports the refresh token flow ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)). The company points developers to its documentation on refreshing user access tokens and on expiring access tokens for OAuth apps ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| Expiring user tokens | Required for new apps from January 5, 2027 | Turned on by default for new apps | [GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |
| Opt-out at registration | No longer available from January 5, 2027 | Developers could opt out | [GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |
| Token lifetime | Eight hours for user access tokens of new apps | Stated in the GitHub announcement of December 4, 2026 | [GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |
| Tokens issued before January 5, 2027 | Not affected | Not affected | [GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/) |

## Timeline

- **2026-12-04**: GitHub announced that new GitHub Apps and OAuth apps will require expiring user tokens ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).
- **2027-01-05**: Newly registered GitHub Apps and OAuth apps will support only expiring user access tokens from this date ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

## Details (as Reported)

- GitHub states that a non-expiring token stays valid until it is revoked, and that a leaked token can be used indefinitely ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).
- User access tokens for new apps expire after eight hours, according to the company ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).
- The change applies to GitHub.com and GHE.com, the company states ([GitHub](https://github.blog/changelog/2026-12-04-require-expiring-user-tokens-for-new-github-apps-and-oauth-apps-ga-ga/)).

{{< recommend >}}


## What Is Not Yet Confirmed

The sources do not list open questions.

