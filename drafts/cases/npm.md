# npm now targets February 28, 2027, not January 2027, to end bypass-token direct publishing
type: open
then: GitHub stated on July 31, 2026 that npm tokens configured to bypass two-factor authentication would lose direct publish, targeting January 2027 ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
now: GitHub stated on December 14, 2026 that npm is targeting February 28, 2027, to end direct publishing with tokens that bypass two-factor authentication ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).
summary: npm targets February 28, 2027, to end direct publishing with granular access tokens that bypass two-factor authentication, GitHub states.
due: February 28, 2027
due date: 2027-02-28

npm is targeting February 28, 2027, to end direct publishing with granular access tokens that bypass two-factor authentication, according to a GitHub changelog post dated December 14, 2026 ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)). When the change takes effect, npm will automatically expire all such tokens that have direct-publishing access, the post states ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

In a changelog post dated July 31, 2026, GitHub stated that these tokens would also lose direct publish and that npm was targeting January 2027 for that update ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)). Their publishing surface would reduce to reading private packages and staging a publish, which a maintainer approves with two-factor authentication, according to that post ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).

The December post directs anyone whose workflow uses one of these tokens to switch to trusted publishing to keep publishing directly from continuous integration ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)). Alternatively, a workflow can use a new bypass token for staged publishing, in which a maintainer approves each release with two-factor authentication ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)). Direct publishing with two-factor authentication remains available, the post adds ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

The July post also stated that tokens configured to bypass two-factor authentication can no longer perform sensitive account, organisation and package management actions, which now require an interactive challenge ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)). GitHub described that step as closing "one of the largest credential-based attack surfaces on the registry" ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)). Previously, an attacker could use a leaked bypass token to take over an account, mint new tokens and add a maintainer, according to the same post ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| End of direct publishing with bypass tokens | Targeted for February 28, 2027 | Scheduled | [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |
| Target stated in July | January 2027 | December post states February 28, 2027 | [GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/), [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |
| Existing bypass tokens with direct-publishing access | Expired automatically when the change takes effect | Scheduled | [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |
| Direct publishing with two-factor authentication | Remains available | Stated by GitHub | [GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/) |

## Timeline

- **2026-07-08**: npm announced the deprecation that the July 31 changelog post states it continues ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
- **2026-07-31**: GitHub stated that bypass tokens can no longer perform sensitive account actions and set a January 2027 target for ending their direct publishing ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
- **2026-12-14**: GitHub stated that npm is targeting February 28, 2027, for the change ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).
- **2027-02-28**: The date npm is targeting to end direct publishing with bypass tokens ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

## Details (as Reported)

- The July post states that the change affects only npm granular access tokens, not GitHub personal access tokens, GitHub App tokens or GITHUB_TOKEN in Actions ([GitHub](https://github.blog/changelog/2026-07-31-restricting-npm-bypass-2fa-granular-access-tokens/)).
- The December post points users to the npm migration roadmap in GitHub Community for planned improvements to staged and trusted publishing ([GitHub](https://github.blog/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/)).

## What Is Not Yet Confirmed

The sources do not list open questions.
