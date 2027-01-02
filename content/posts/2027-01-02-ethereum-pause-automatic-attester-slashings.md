---
title: "Ethereum will pause automatic attester slashings on January 7, 2027, the Foundation states"
date: "2027-01-02T02:53:34Z"
description: "The Ethereum Foundation states that Ethereum will temporarily pause automatic attester slashings on its main network from January 7, 2027."
tags: ["Tech", "Crypto"]
desk: "tech"
case_id: "CC-0257"
verdict: ""
status: "open"
due: "January 7, 2027, at 06:27:35 Coordinated Universal Time"
due_by: "2027-01-07"
then: "On December 29, 2026, the Ethereum Foundation announced that automatic attester slashings on the main network will be paused temporarily from January 7, 2027 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727))."
now: "The Foundation asks operators to update their consensus clients before that time, and lists a recommended release for each client in its table ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727))."
verified: "2027-01-02"
toolkit: "crypto"
checked: "2027-01-02"
sourcing: "approved"
models: ["gemini-helium"]
byline: "Rishit K."
origin: "editor"
edited: "editor"
products: ["Ethereum"]
product_kind: "devices"

sources:
  - outlet: "Ethereum Foundation"
    tier: "A"
    kind: "official"
    date: "2026-12-29"
    title: "Consensus Layer upgrade for January 7, 2027: temporarily pausing automatic attester slashings"
    url: "https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727"
social:
  hook: "Ethereum will pause automatic attester slashings on January 7, 2027. The Foundation describes it as a conservative safety measure."
  x: "Ethereum will pause automatic attester slashings on January 7, 2027. The Foundation describes it as a conservative safety measure.\n\nOpen case: due January 7, 2027, at 06:27:35 Coordinated Universal Time. We check every day.\n\nEvery line sourced: https://coldcasetech.com/posts/2027-01-02-ethereum-pause-automatic-attester-slashings/"
  instagram: "Ethereum will pause automatic attester slashings on January 7, 2027. The Foundation describes it as a conservative safety measure.\n\nOpen case: due January 7, 2027, at 06:27:35 Coordinated Universal Time. We check every day.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #ethereum #foundation #crypto #technews #tech"
  tags: ["Ethereum", "Foundation"]
  replies: ["On December 29, 2026, the Ethereum Foundation announced EIP-8560 to temporarily pause automatic attester slashings while Ethereum moves to post-quantum signatures.", "The pause is scheduled for January 7, 2027, at 06:27:35 Coordinated Universal Time, and automatic attester slashings are expected to return in the first quarter of 2027.", "The Ethereum Foundation acknowledges that the pause removes an economic deterrent against conflicting votes. Will validators representing a majority of the stake update in time?"]
  reel: ["The Ethereum Foundation announced a pause on automatic attester slashings.", "The pause is scheduled for January 7, 2027, at epoch 501,248.", "Slashing can still be enforced manually through governance if needed."]
snapshots:
  - date: "2027-01-02"
    url: "https://web.archive.org/web/20270102025523/https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727"
cover:
  image: "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?auto=format&fit=crop&w=1200&q=80"
  alt: "Ethereum will pause automatic attester slashings on January 7, 2027, the Foundation states"
  relative: false
draft: false
---

Ethereum will temporarily pause automatic attester slashings on its main network on January 7, 2027, at 06:27:35 Coordinated Universal Time, the Ethereum Foundation announced on December 29, 2026 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). The change is known as EIP-8560 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). Those who run a node or a validator are asked to update their consensus client before that hour, and nobody else need do anything ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

An attester slashing is evidence that one or more validators signed votes that conflict ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). The Foundation describes the pause as a conservative safety measure while the network moves to post-quantum signatures ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). Its stated concern is that future artificial intelligence models could be used to forge a single aggregate signature and so cause slashings on a mass scale ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

The validators who update must represent a majority of the stake if the change is to work safely ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)). Proposer slashings remain in effect throughout ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| Pause on the main network | January 7, 2027 | Scheduled at epoch 501,248 | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |
| Lighthouse, Lodestar, Teku, Nimbus, Prysm, Grandine, Ethlambda and Silver clients | Releases that support the change | Recommended releases listed | [Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727) |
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

{{< recommend >}}


## What Is Not Yet Confirmed

The Foundation states that a separate announcement will follow for the releases of Glamsterdam, an upgrade scheduled for the main network on January 26, 2027 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/29/cl-upgrade-jan727)).

