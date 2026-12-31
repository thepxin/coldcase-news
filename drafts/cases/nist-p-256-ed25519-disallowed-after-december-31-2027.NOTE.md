# Not published yet: nist-p-256-ed25519-disallowed-after-december-31-2027.md

Checked 31 Dec 2026, 13:35 UTC. Nothing was published.

## What to fix

- "| RSA and elliptic curves of P-384 and larger | Deprecated after December 31, 2028 | Planned | [National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition) |" -> the source says: RSA Modulus>= 2048 bits: Through 2027current: Acceptable; Curve P-384, P-521: Through 2027current: Acceptable; Curve K-409, K-571, B-409, B-571: Through 2027current: Deprecated
- "| Quantum-vulnerable public-key algorithms | Generally disallowed after December 31, 2032 | Planned | [National Institute of Standards and Technology](https://csrc.nist.gov/News/2026/accelerating-cryptographic-algorithm-transition) |" -> the source says: Now: elliptic-curve cryptography on curves smaller than 384 bits, including P-256 and Ed25519, is deprecated. Finite-field Diffie-Hellman and MQV with FIPS 186-type parameters are disallowed. After December 31, 2032: quantum-vulnerable public-key algorithms are planned to be generally disallowed.

## Then

Edit `nist-p-256-ed25519-disallowed-after-december-31-2027.md` and save it (Commit changes). A changed draft is tried again in the next run.

**You opened the source and your line is right?** Add this line on its own under the headline, and the article goes out exactly as you wrote it:

```
checked: yes
```

This note is replaced or removed automatically. Lines you are unsure of can simply be deleted.
