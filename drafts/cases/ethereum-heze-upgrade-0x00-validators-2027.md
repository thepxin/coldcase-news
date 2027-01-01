# Ethereum will stop creating 0x00 validators with the Heze upgrade, expected in 2027
type: open
then: On December 31, 2026, the Ethereum Foundation announced that Ethereum will no longer create validators with 0x00 withdrawal credentials from the Heze network upgrade, expected in 2027 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
now: The protocol still accepts new validators of this kind, and the activation date of Heze on the main network has not been set ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
summary: Ethereum will no longer create validators with 0x00 withdrawal credentials from the Heze upgrade, which the Ethereum Foundation expects in 2027.
due: in 2027
due date: 2027-12-31

Ethereum will no longer create validators with 0x00 withdrawal credentials once its Heze network upgrade takes effect, which is expected in 2027, the Ethereum Foundation announced on December 31, 2026 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)). A deposit that attempts to create one will be skipped, and the ether in it will not be recoverable ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).

Withdrawal credentials determine who controls the balance of a validator ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)). Those of the 0x00 type are the original format, dating from the launch of the Beacon Chain in 2020 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)). Since April 2023 a validator has been able to convert them once, by signing with its withdrawal key ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).

The Foundation describes the change as the start of deprecating the current signatures on its consensus layer, as Ethereum moves to post-quantum signatures ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)). People who do not run validators or make deposits themselves are not affected ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).

## Promised vs. Status Now

| Item | Promised | Status now | Source |
|---|---|---|---|
| New validators with 0x00 credentials | No longer created from Heze | Still accepted | [Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators) |
| Heze on the main network | Expected in 2027 | Date not yet set | [Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators) |
| Conversion of 0x00 credentials | Expected to be removed in Izar, the upgrade after Heze | Still possible | [Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators) |
| Remaining 0x00 validators | Expected to be exited at Izar | 8,509 active as of December 10, 2026 | [Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators) |

## Timeline

- **2026-12-10**: Core developers scheduled the change, known as EIP-8365, for Heze ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- **2026-12-31**: The Foundation published its announcement ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).

## Details (as Reported)

- The remaining validators of this type hold about 317,300 ether together ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- Their number has fallen from roughly 600,000 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- In 2026, only 58 new validators were created with 0x00 credentials ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- Existing 0x00 validators are not changed by Heze, and will keep validating and earning rewards ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- At Izar, the ether of any validator still of this type is expected to be locked, and could not be withdrawn ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- A deposit made before Heze is not exempt, and will be lost if it is still waiting in the queue when the upgrade activates ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
- Deposits that create validators of the 0x01 and 0x02 types are unaffected ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).

## What Is Not Yet Confirmed

The dates of the Heze test network activations, of Heze on the main network and of Izar are all still to be announced ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)). In its table of dates, the Foundation lists Heze on the main network as expected in early 2027 ([Ethereum Foundation](https://blog.ethereum.org/2026/12/31/disallow-new-0x00-validators)).
