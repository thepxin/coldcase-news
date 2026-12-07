# GitHub confirms pull_request_target block begins December 2, the date it announced on November 2
type: closed
verdict: Delivered
then: On November 2, 2026, GitHub announced that, starting December 2, 2026, GitHub Actions would block pull_request_target events by default in all public repositories unless an applicable Actions event policy explicitly allowed them ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).
now: On December 2, 2026, GitHub announced that pull_request_target enforcement begins that day, with GitHub Actions blocking pull_request_target workflows by default in affected public repositories unless an applicable GitHub Actions event policy explicitly allows them ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)).
summary: GitHub states that pull_request_target enforcement in GitHub Actions begins on December 2, the date it announced on November 2.

GitHub announced on December 2, 2026, that its default block on pull_request_target workflows in GitHub Actions begins that day ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)). The post describes itself as a reminder of the change announced on November 2, and it states that the enforcement date has not changed ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)).

The November post set December 2, 2026, as the start of permanent enforcement ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)). It also recorded that enforcement had previously been scheduled for November 2, 2026 ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).

Before permanent enforcement, the company scheduled two brownouts in which it would enforce the default protection temporarily ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)). They were scheduled for November 9 and November 16, 2026, each from 16:00 to 18:00 Coordinated Universal Time ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)). During each window, workflow attempts blocked by the default rule in affected public repositories would create failed runs with an error annotation, and the workflows would not run, according to the November post ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).

From December 2, workflows triggered by pull_request_target are blocked by default unless an applicable GitHub Actions event policy explicitly allows them, the company announced ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)). An applicable event policy that is already configured still applies ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)). Private and internal repositories are not affected ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)).

## Promised vs. Delivered

| Item | Promised | Delivered | Source |
|---|---|---|---|
| Start of enforcement | December 2, 2026 | Begins December 2, 2026 | [GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2), [GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) |
| Default behaviour | Block pull_request_target events | Block pull_request_target workflows | [GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2), [GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) |
| Repositories named | All public repositories | Affected public repositories | [GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2), [GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) |
| Plans | GitHub Free, GitHub Team, GitHub Enterprise Cloud | GitHub Free, GitHub Team, GitHub Enterprise Cloud | [GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2), [GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) |
| Exception | An applicable event policy that allows it | An applicable event policy that allows it | [GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2), [GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/) |

## Timeline

- **2026-11-02**: GitHub announced that enforcement would start on December 2, 2026, and recorded that it had previously been scheduled for November 2, 2026 ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).
- **2026-11-09**: The first brownout was scheduled to run from 16:00 to 18:00 Coordinated Universal Time ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).
- **2026-11-16**: The second brownout was scheduled to run from 16:00 to 18:00 Coordinated Universal Time ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).
- **2026-12-02**: GitHub announced that enforcement begins that day ([GitHub](https://github.blog/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/)).

## Details (as Reported)

- The change applies to public repositories on GitHub Free, GitHub Team and GitHub Enterprise Cloud, according to the November post ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).
- The November post advised using Insights, before the first brownout on November 9, to see which workflow runs the rule would block ([GitHub](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2)).

## What Is Not Yet Confirmed

The sources do not list open questions.
