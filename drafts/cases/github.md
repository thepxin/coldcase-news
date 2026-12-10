# GitHub Dependabot self-hosted runners need Docker Engine 23.0.0 or higher from February 1, 2027
type: open
then: On December 8, 2026, GitHub announced that Dependabot updates on self-hosted runners using Docker will require Docker Engine 23.0.0 or higher starting February 1, 2027 ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).
now: The requirement is scheduled for February 1, 2027, and GitHub states that Dependabot self-hosted jobs on older Docker versions will fail once it takes effect ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).
summary: GitHub will require Docker Engine 23.0.0 or higher for Dependabot updates on self-hosted runners using Docker from February 1, 2027.
due: February 1, 2027
due date: 2027-02-01

GitHub will require Docker Engine 23.0.0 or higher for Dependabot updates on self-hosted runners that use Docker, starting February 1, 2027 ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)). The company announced the requirement in a changelog post published on December 8, 2026 ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)). Dependabot self-hosted jobs on older Docker versions will fail once the requirement takes effect ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).

The required version was released in February 2023, according to the post ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)). The requirement also reaches machines that pull Dependabot images by hand for an air-gapped instance, which must run Docker 23.0.0 or higher as well ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).

The company advises operators to check the Docker Engine version on their runners and to upgrade if needed ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)). Operators who use Actions Runner Controller in Docker-in-Docker mode are directed to check the version of their docker:dind image ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)). The default, unpinned tag of the controller's chart already meets the requirement ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).

For further detail, the post refers readers to the company's documentation on self-hosted runner requirements and on GitHub Enterprise Server runner requirements ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| Minimum Docker Engine | 23.0.0 or higher for Dependabot on self-hosted runners using Docker | Scheduled | [GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/) |
| Start date | February 1, 2027 | Scheduled | [GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/) |
| Air-gapped instances | Machines that pull Dependabot images by hand must run 23.0.0 or higher | Scheduled | [GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/) |
| Older Docker versions | Dependabot self-hosted jobs will fail | Scheduled | [GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/) |

## Timeline

- **2026-12-08**: GitHub announced the Docker Engine 23.0.0 requirement for Dependabot on self-hosted runners ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).

## Details (as Reported)

- The company asks users of Actions Runner Controller in Docker-in-Docker mode to check the version of their docker:dind image ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).
- The default, unpinned tag of the Actions Runner Controller chart already meets the requirement, according to the post ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).
- The post points readers to the company's self-hosted runner requirements and to the GitHub Enterprise Server runner requirements for more detail ([GitHub](https://github.blog/changelog/2026-12-08-dependabot-will-require-docker-v23-or-higher-ga/)).

## What Is Not Yet Confirmed

The sources do not list open questions.
