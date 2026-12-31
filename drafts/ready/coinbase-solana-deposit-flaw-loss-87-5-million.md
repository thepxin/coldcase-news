# Coinbase puts its December 25 loss at $87.5 million after a Solana deposit flaw
type: report
then: On December 25, 2026, an attacker used a flaw in how Coinbase processes Solana transactions, and its systems credited deposits that it never received ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
now: On December 29, 2026, Coinbase estimated the loss at $87.5 million of its own corporate funds ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
summary: Coinbase estimates that it lost $87.5 million of corporate funds on December 25, 2026 through a flaw in how it processes Solana deposits.

Coinbase lost an estimated $87.5 million of its corporate funds on December 25, 2026, through a flaw in how it processes Solana deposits, the company reported on December 29 ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)). It puts the sum at about 1 per cent of the $8.6 billion in cash and cash equivalents that it had reported as of September 30, 2026 ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)). No customer funds were affected, according to the company ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).

The false deposits were credited to accounts that the attacker controlled, and funds were then withdrawn ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)). Monitoring at Coinbase detected the discrepancy 8 minutes after the first of them ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)). The company paused its processing of Solana, blocked the accounts involved and deployed a fix the same day ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).

Coinbase explains that its software matched token balances by account address, but did not account for a change of ownership within a single transaction ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)). The attacker closed a token account and reopened it at the same address under a different wallet, and so kept the tokens ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Estimated loss | $87.5 million of corporate funds | [Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident) |
| Fake deposits attempted | 298, across 54 accounts | [Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident) |
| Fraudulent deposits kept from being credited | 42, worth $16.2 million | [Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident) |
| Fraudulent credits reversed | Approximately $11 million | [Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident) |
| Fake deposits rejected after the restart | Another 162 | [Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident) |

## Timeline

- **2025-05-28**: The date of the earliest test that Coinbase has found, which did not involve the company itself ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- **2026-12-25**: The attack took place, and Coinbase deployed its fix ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- **2026-12-29**: Coinbase published its account of the incident ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).

## Details (as Reported)

- The earliest tests that involved Coinbase took place in June 2026, according to its internal investigations ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- Later tests were sent to deposit addresses at several other exchanges, and the company states that public transaction data alone does not show whether any of them credited the deposits ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- Coinbase recovered a portion of the funds before they left its platform, and is tracing the rest ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- It has added an automatic safeguard that pauses Solana processing when there is a significant discrepancy ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- The Solana Foundation, Crypto-ISAC and other exchanges that inquired have been told of the flaw ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
- The company states that there was no unauthorized access to its systems ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).

## What Is Not Yet Confirmed

Coinbase describes the loss as an estimate, and is working with law enforcement to pursue the individuals responsible ([Coinbase](https://www.coinbase.com/blog/update-on-our-december-25-2026-incident)).
