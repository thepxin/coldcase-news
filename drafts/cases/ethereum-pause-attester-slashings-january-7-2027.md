# Ethereum will pause automatic attester slashings on January 7, 2027, the Foundation states
type: open
then: On December 29, 2026, the Ethereum Foundation announced that automatic attester slashings on the main network will be paused temporarily from January 7, 2027 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
now: The Foundation asks operators to update their consensus clients before that time, and lists compatible releases for most of them ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
summary: The Ethereum Foundation states that Ethereum will temporarily pause automatic attester slashings on its main network from January 7, 2027.
due: January 7, 2027, at 06:27:35 Coordinated Universal Time
due date: 2027-01-07

Ethereum will temporarily pause automatic attester slashings on its main network on January 7, 2027, at 06:27:35 Coordinated Universal Time, the Ethereum Foundation announced on December 29, 2026 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). The change is known as EIP-8560 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). Those who run a node or a validator are asked to update their consensus client before that hour, and nobody else need do anything ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

An attester slashing is evidence that one or more validators signed votes that conflict ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). The Foundation describes the pause as a conservative safety measure while the network moves to post-quantum signatures ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). Its stated concern is that future artificial intelligence models could be used to forge a single aggregate signature and so cause slashings on a mass scale ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

The validators who update must represent a majority of the stake if the change is to work safely ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). Proposer slashings remain in effect throughout ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| Pause on the main network | January 7, 2027 | Scheduled at epoch 501,248 | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |
| Hoodi and Sepolia test networks | January 7, 2027 | Scheduled | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |
| Lighthouse, Lodestar, Teku, Nimbus and Prysm clients | Releases that support the change | Recommended releases listed | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |
| Grandine client | A release that supports the change | Pending | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |
| Return of automatic attester slashings | The first quarter of 2027 | Expected, after signatures are upgraded | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |

## Timeline

- **2026-12-29**: The Foundation announced the upgrade and last updated its table of client releases ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
- **2027-01-07**: The day on which the pause is scheduled to begin ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

## Details (as Reported)

- Core developers discussed the measure over their calls in December, and agreed to pause attester slashings where they had first considered limiting them ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
- Updated nodes will neither accept nor pass on automatic attester slashings, and will reject any block that contains one ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
- A node that is not updated can remain in step with the network, but its validator risks missing a block proposal ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
- The Foundation acknowledges that the pause removes an economic deterrent against conflicting votes ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
- Slashing can still be enforced manually through the governance process of Ethereum if needed ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
- Execution clients need no update for this change, unless they contain a consensus client of their own ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

## What Is Not Yet Confirmed

The release for the Grandine client was still marked as pending on December 29 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).
