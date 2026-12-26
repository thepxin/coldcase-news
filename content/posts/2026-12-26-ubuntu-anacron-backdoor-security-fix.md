---
title: "Ubuntu fixes hidden Anacron backdoor in version 26.10 with a December 25 update"
date: "2026-12-26T14:45:21Z"
description: "Ubuntu has corrected a hidden backdoor in the Anacron package of Ubuntu 26.10 that a local attacker could possibly use to run code as an administrator."
tags: ["Tech", "Software"]
desk: "tech"
case_id: "CC-0236"
verdict: ""
status: "report"
then: "Ubuntu 26.10 carried Anacron package 2.3-50ubuntu1, which Ubuntu lists among the versions that contain a local code-execution backdoor ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651))."
now: "On December 25, 2026, Ubuntu published notice USN-9926-1, which names 2.3-50ubuntu1.1 as the corrected Anacron package for Ubuntu 26.10 ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1))."
verified: "2026-12-26"
toolkit: "general"
checked: "2026-12-26"
sourcing: "approved"
models: ["claude-haiku-5-5", "claude-sonnet-5-5"]
byline: "Rishit K."
origin: "editor"
edited: "editor"
products: ["Ubuntu 26.10"]
product_kind: "devices"

sources:
  - outlet: "Ubuntu"
    tier: "A"
    kind: "official"
    date: "2026-12-25"
    title: "USN-9926-1: Anacron vulnerability"
    url: "https://ubuntu.com/security/notices/USN-9926-1"
  - outlet: "Ubuntu"
    tier: "A"
    kind: "official"
    date: "2026-12-25"
    title: "CVE-2026-159651"
    url: "https://ubuntu.com/security/CVE-2026-159651"
social:
  hook: "Ubuntu has fixed a hidden Anacron backdoor in version 26.10. The corrected package is 2.3-50ubuntu1.1."
  x: "Ubuntu has fixed a hidden Anacron backdoor in version 26.10. The corrected package is 2.3-50ubuntu1.1.\n\nEvery line sourced: https://coldcasetech.com/posts/2026-12-26-ubuntu-anacron-backdoor-security-fix/\n\n#Ubuntu #Software"
  instagram: "Ubuntu has fixed a hidden Anacron backdoor in version 26.10. The corrected package is 2.3-50ubuntu1.1.\n\nUbuntu has corrected a hidden backdoor in the Anacron package of Ubuntu 26.10 that a local attacker could possibly use to run code as an administrator.\n\nFull story and every source: link in bio.\n\nColdCaseTech · An independent record of technology's promises\n\n#coldcasetech #ubuntu #software #technews #tech"
  tags: ["Ubuntu"]
  replies: ["Ubuntu published a security notice on December 25, 2026 for a hidden backdoor in the Anacron scheduling program.", "The corrected package for Ubuntu 26.10 is 2.3-50ubuntu1.1, and a standard system update will make the necessary changes.", "The severity score is 7.0, rated High. Has your system received the update yet?"]
  reel: ["Ubuntu publishes a security notice on December 25, 2026.", "The corrected package for Ubuntu 26.10 is 2.3-50ubuntu1.1.", "The affected versions run from 2.3-46 through 2.3-53."]
cover:
  image: "https://images.unsplash.com/photo-1544197150-b99a580bb7a8?auto=format&fit=crop&w=1200&q=80"
  alt: "Ubuntu fixes hidden Anacron backdoor in version 26.10 with a December 25 update"
  relative: false
draft: false
---

Ubuntu published a security notice on December 25, 2026 for a hidden backdoor in the Anacron scheduling program of Ubuntu 26.10 ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1)). A local attacker could possibly use the flaw to execute arbitrary code as an administrator, the notice states ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1)). The corrected package for that release is 2.3-50ubuntu1.1 ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1)).

The backdoor sat in code that verified job script hashes, according to the notice, which credits its discovery to Charlie Schaezlein ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1)). Ubuntu tracks the matter as CVE-2026-159651 and gives it a priority of High, with the single word "backdoor" entered as the reason ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)). The severity score is 7.0, also rated High ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).

The affected versions run from 2.3-46 through 2.3-53, and 2.3-53.1 is a fixed version, the vulnerability page states ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)). The backdoor can be exploited by a user able to create content in the /tmp directory that matches a specific SHA-256 hash ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)). The affected software executes by default, as root, in a current desktop release that is not a long-term support release ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).

Ubuntu records a mitigating factor ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)). Exploitation generally requires local access, and the matching content may realistically be known only by the author of the backdoor, the page states ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Identifier | CVE-2026-159651 | [Ubuntu](https://ubuntu.com/security/CVE-2026-159651) |
| Affected release | Ubuntu 26.10 | [Ubuntu](https://ubuntu.com/security/notices/USN-9926-1) |
| Corrected package | 2.3-50ubuntu1.1 | [Ubuntu](https://ubuntu.com/security/notices/USN-9926-1) |
| Affected versions | 2.3-46 through 2.3-53 | [Ubuntu](https://ubuntu.com/security/CVE-2026-159651) |
| Severity score | 7.0, rated High | [Ubuntu](https://ubuntu.com/security/CVE-2026-159651) |

## Timeline

- **2026-12-25**: Ubuntu published notice USN-9926-1 and its page for CVE-2026-159651 ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1)) ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).

## Details (as Reported)

- Ubuntu states that, in general, a standard system update will make all the necessary changes ([Ubuntu](https://ubuntu.com/security/notices/USN-9926-1)).
- Ubuntu 26.04 LTS, 24.04 LTS, 22.04 LTS, 20.04 LTS, 18.04 LTS, 16.04 LTS and 14.04 LTS are listed as not affected ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).
- The vulnerability page rates the attack complexity as high and the privileges required as low, with no user interaction needed ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).
- The same page rates the impact on confidentiality, integrity and availability as high ([Ubuntu](https://ubuntu.com/security/CVE-2026-159651)).

{{< recommend >}}


## What Is Not Yet Confirmed

The sources do not list open questions.

