# Not published yet: ethereum-heze-upgrade-0x00-validators-2027.md

Checked 02 Jan 2027, 14:43 UTC. Nothing was published.

## What to fix

- "- A deposit made before Heze is not exempt, and will be lost if it is still waiting in the queue when the upgrade activates ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators))." -> the source says: If the deposit queue is long at the time of the upgrade, a 0x00 deposit made before Heze can be processed after it, and will be lost. Top-ups to existing validators, including existing 0x00 validators, continue to work. Deposits that create 0x01 and 0x02 validators are unaffected.

## Then

Edit `ethereum-heze-upgrade-0x00-validators-2027.md` and save it (Commit changes). A changed draft is tried again in the next run.

**You opened the source and your line is right?** Add this line on its own under the headline, and the article goes out exactly as you wrote it:

```
checked: yes
```

This note is replaced or removed automatically. Lines you are unsure of can simply be deleted.
