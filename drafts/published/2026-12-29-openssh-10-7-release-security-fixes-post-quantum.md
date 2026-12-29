# OpenSSH 10.7 is released with an unprecedented number of bug fixes, the project states
type: report
then: OpenSSH 10.6 preceded the new version by 2.5 months, according to the project's release notes ([OpenSSH](https://www.openssh.org/releasenotes.html)).
now: On December 28, 2026, the project released OpenSSH 10.7, with what it describes as an unprecedented number of bug fixes, including some with security impact ([OpenSSH](https://www.openssh.org/releasenotes.html)).
summary: OpenSSH 10.7, released on December 28, 2026, carries what the project calls an unprecedented number of bug fixes, some with security impact.

The OpenSSH project released version 10.7 on December 28, 2026, with what it describes as an unprecedented number of bug fixes, including some with security impact ([OpenSSH](https://www.openssh.org/releasenotes.html)). More changes were committed in the 2.5 months between versions 10.6 and 10.7 than in the whole of 2025, the project states ([OpenSSH](https://www.openssh.org/releasenotes.html)).

One fix closes a memory flaw on the client side that the notes describe as remotely exploitable ([OpenSSH](https://www.openssh.org/releasenotes.html)). It arises when a connection is made to a trusted but hostile server, and only in a mode of session sharing that is not the default ([OpenSSH](https://www.openssh.org/releasenotes.html)).

The project sets three security issues apart from the others in its list ([OpenSSH](https://www.openssh.org/releasenotes.html)). The remaining ones have limited impact, are difficult to reach in practice or affect very rare combinations of configuration and circumstance, according to the notes ([OpenSSH](https://www.openssh.org/releasenotes.html)).

The release is also the project's initial response to growing uncertainty about classical cryptography ([OpenSSH](https://www.openssh.org/releasenotes.html)). Its stated aim is to ease the move to post-quantum cryptography as quickly as possible ([OpenSSH](https://www.openssh.org/releasenotes.html)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Version | OpenSSH 10.7 | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Release date | December 28, 2026 | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Previous version | OpenSSH 10.6 | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Planned for the next release | Finite field Diffie-Hellman key agreement disabled by default in the client | [OpenSSH](https://www.openssh.org/releasenotes.html) |
| Release schedule | More frequent releases for now | [OpenSSH](https://www.openssh.org/releasenotes.html) |

## Timeline

- **2026-12-28**: The project released OpenSSH 10.7 ([OpenSSH](https://www.openssh.org/releasenotes.html)).

## Details (as Reported)

- The project attributes the volume of fixes to reports from a large number of community members and to a scanner for open source software run by Anthropic ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- A second fix concerns Kerberos sign-ins, where an attacker placed between a server and its key distribution centre could attempt to substitute a ticket ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- That attacker would also need valid login credentials for the server, the notes state ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- The third concerns an optional library named LDNS, whose use has been downgraded to experimental ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- In the server, the next release will disable by default elliptic curve Diffie-Hellman for prime fields smaller than 384 bits, the project states ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- The project states that a future release will begin the process of removing support for compression ([OpenSSH](https://www.openssh.org/releasenotes.html)).
- It reports cases in which a security bug identified by artificial intelligence tools was later discovered independently by a different researcher ([OpenSSH](https://www.openssh.org/releasenotes.html)).

## What Is Not Yet Confirmed

The sources do not list open questions.
