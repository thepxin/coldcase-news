# P-256 and Ed25519 to be disallowed for new signatures after December 31, 2027
type: open
then: On December 30, 2026, the National Institute of Standards and Technology stated that elliptic curves smaller than 384 bits, including P-256 and Ed25519, will be disallowed after December 31, 2027, except for legacy use ([National Institute of Standards and Technology](https://csrc.nist.gov/projects/crypto-transitions/timelines)).
now: Those curves are deprecated at present, and the institute recommends migrating off them now ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).
summary: The National Institute of Standards and Technology will disallow P-256 and Ed25519 for new signatures after December 31, 2027.
due: After December 31, 2027
due date: 2027-12-31

P-256 and Ed25519 will be disallowed after December 31, 2027, except for verifying signatures and recomputing keys for information that is already protected, the National Institute of Standards and Technology announced on December 30, 2026 ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)). Both belong to a group of elliptic curves smaller than 384 bits, which the institute now lists as deprecated ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)). It recommends migrating off these curves now ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).

The revised schedule supports a joint statement by federal agencies of the United States, which names the algorithms to move to post-quantum cryptography on an accelerated timeline ([Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography)). The National Security Agency and the Cybersecurity and Infrastructure Security Agency are among the bodies that issued it ([Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography)).

The institute states that two developments have made the migration more urgent: continued progress toward a cryptanalytically relevant quantum computer, and advances recently disclosed by laboratories in the United States that affect traditional public-key algorithms ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)). It has assessed the recent research and remains confident in the security of its own post-quantum standards ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| P-256 and Ed25519 for new signatures | Disallowed after December 31, 2027 | Deprecated | [National Institute of Standards and Technology](https://csrc.nist.gov/projects/crypto-transitions/timelines) |
| P-256 for the establishment of new keys | Disallowed after December 31, 2027 | Deprecated | [National Institute of Standards and Technology](https://csrc.nist.gov/projects/crypto-transitions/timelines) |
| RSA of 2048 bits or more, and the curves P-384 and P-521, for signing | Deprecated from 2029 | Acceptable | [National Institute of Standards and Technology](https://csrc.nist.gov/projects/crypto-transitions/timelines) |

## Timeline

- **2026-12-02**: The agencies issued an earlier joint statement, which the new one follows ([Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography)).
- **2026-12-30**: The institute published the revised schedule on a new web page ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).
- **2027-12-31**: The date after which the smaller curves are to be disallowed ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).

## Details (as Reported)

- The joint statement describes the Digital Signature Algorithm, deprecated Diffie-Hellman groups and pairing-based cryptography as the most vulnerable, and asks that they be mitigated immediately ([Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography)).
- Elliptic curve cryptography should be quickly transitioned, according to the same statement ([Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography)).
- High-value assets should come before others, where the algorithms and the exposure are the same ([Cybersecurity and Infrastructure Security Agency](https://www.cisa.gov/news-events/news/usg-follow-joint-statement-post-quantum-cryptography)).
- A deprecated algorithm may still be used but may present some level of security risk, by the institute's definition ([National Institute of Standards and Technology](https://csrc.nist.gov/projects/crypto-transitions/timelines)).
- The institute names ML-KEM, ML-DSA and SLH-DSA as the algorithms to which users should move ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).
- After December 31, 2032, quantum-vulnerable public-key algorithms are planned to be generally disallowed ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).
- The new dates supersede the earlier transition guidelines of the institute ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).

## What Is Not Yet Confirmed

The institute states that it will update the page as it assesses new research results and risks ([National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition)).
