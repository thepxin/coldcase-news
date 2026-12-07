# Microsoft reports exploitation of Exchange Server flaw CVE-2026-145693 in Outlook Web Access
type: report
then: Microsoft describes CVE-2026-42897 as the May 2026 vulnerability and states that the mitigation for CVE-2026-145693 is exactly the same as the one for it ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
now: On December 6, 2026, Microsoft disclosed CVE-2026-145693, a vulnerability affecting Exchange Outlook Web Access, and stated that exploitation has been detected ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
summary: Microsoft disclosed the exploited Exchange Server flaw CVE-2026-145693 in Outlook Web Access on December 6 and is working on a security update.

On December 6, 2026, Microsoft disclosed CVE-2026-145693, a vulnerability affecting Exchange Outlook Web Access, and its Exchange Server Team states in the announcement: "Exploitation has been detected" ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

According to the company, the vulnerability affects Exchange Server Subscription Edition at any update level ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)). Exchange Online is not affected ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)). Exchange 2016 and 2019 are out of support and are to be considered permanently vulnerable ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

The mitigation for CVE-2026-145693 is exactly the same as the one for CVE-2026-42897, which Microsoft describes as the May 2026 vulnerability ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)). Servers that still have the CVE-2026-42897 mitigation in place are already mitigated ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

Microsoft states that the mitigation is already published and is enabled automatically for customers who have the Exchange Emergency Mitigation Service enabled on Subscription Edition servers updated to the June 2026 version or newer ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)). The service was released in September 2021 and is enabled by default ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)). Servers on versions older than June 2026 will not be able to check for new mitigations through it ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

For disconnected or air-gapped environments, Microsoft directs administrators to the latest version of the Exchange on-premises Mitigation Tool, run from an elevated Exchange Management Shell ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)). The post states that the tool can be run for CVE-2026-42897, because the mitigation for CVE-2026-145693 is exactly the same ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

## Key Facts

| Item | Detail | Source |
|---|---|---|
| Vulnerability | CVE-2026-145693, affecting Exchange Outlook Web Access | [Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588) |
| Disclosed | December 6, 2026 | [Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588) |
| Status | Exploitation has been detected | [Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588) |
| Affected | Exchange Server Subscription Edition, any update level | [Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588) |
| Not affected | Exchange Online | [Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588) |
| Mitigation | Exactly the same as for CVE-2026-42897 | [Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588) |

## Timeline

- **2026-12-06**: Microsoft disclosed CVE-2026-145693 and published mitigation guidance from its Exchange Server Team ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

## Details (as Reported)

- With the mitigation in place, the Print Calendar feature of Outlook Web Access does not work, according to the Exchange Server Team ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
- Inline images might not display correctly in the recipient's Outlook Web Access reading pane ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
- The OWACalendar.Proxy health set might start showing as unhealthy once the mitigation is in effect ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
- Published calendars might not work, with error 500 ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
- The mitigation does not work with Internet Explorer or with Microsoft Edge using Internet Explorer Mode, and the post notes that Internet Explorer does not support Content Security Policy ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).

## What Is Not Yet Confirmed

Microsoft states that it is working on a security update for Exchange Server Subscription Edition and that it will release and announce that update ([Microsoft](https://techcommunity.microsoft.com/blog/exchange/addressing-the-exchange-server-december-2026-vulnerability-cve-2026-145693/4579588)).
