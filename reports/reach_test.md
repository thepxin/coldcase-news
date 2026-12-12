# Reach test: can the checker open each approved source?

Tested 12 Dec 2026, 16:42 UTC from GitHub's servers, exactly as the checker reads pages. **46 OK · 30 open (front page only) · 9 thin · 14 blocked** out of 99 sites.

- **✅ OK:** opened with readable text. Safe for your drafts.
- **🟢 OPENS:** the front page opened, but no article page from this site was known to test. Very likely fine; the first draft citing it is the real test.
- **⚠️ THIN:** opened, but almost no text came through (often a page built by script). Pair it with another source.
- **❌ BLOCKED:** did not open from GitHub's servers. For official sites, *Archive copy: yes* means the drafts' Internet Archive fallback can probably still read it.
- *Article* = a real article page: one we cited before, else one a held draft could not open (*failed before*), else the newest in its feed. *Front* = the site's front page. A site is judged on the article page when there is one.

| Result | Site | Lists | Article page | Front page | Archive copy |
|---|---|---|---|---|---|
| ❌ BLOCKED | AP News (apnews.com) | robot | no article known | BLOCKED |  |
| ❌ BLOCKED | CoinDesk (coindesk.com) | robot | no article known | BLOCKED |  |
| ❌ BLOCKED | Dark Reading (darkreading.com) | robot | BLOCKED (feed) | BLOCKED |  |
| ❌ BLOCKED | Fermilab (fnal.gov) | editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | India MeitY (meity.gov.in) | robot + editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | INTERPOL (interpol.int) | robot + editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | ISRO (isro.gov.in) | robot + editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | Reuters (reuters.com) | robot | no article known | BLOCKED |  |
| ❌ BLOCKED | Samsung (news.samsung.com) | robot + editor | BLOCKED (cited) | BLOCKED | yes |
| ❌ BLOCKED | Science (AAAS) (science.org) | editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | Solana Foundation (solana.com) | editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | Tesla (tesla.com) | robot + editor | no article known | BLOCKED | no |
| ❌ BLOCKED | US Department of Energy (energy.gov) | editor | no article known | BLOCKED | yes |
| ❌ BLOCKED | US NHTSA (nhtsa.gov) | robot + editor | BLOCKED (failed before) | BLOCKED | yes |
| ⚠️ THIN | Binance (binance.com) | editor | THIN (failed before) | THIN | yes |
| ⚠️ THIN | CERT-In (cert-in.org.in) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | CVE Program (cve.org) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | European Commission (ec.europa.eu) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | Europol (europol.europa.eu) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | NIST NVD (nvd.nist.gov) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | Qualcomm (qualcomm.com) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | Rockstar Games (rockstargames.com) | robot + editor | no article known | THIN | yes |
| ⚠️ THIN | SpaceX (spacex.com) | robot + editor | no article known | THIN | yes |
| 🟢 OPENS | Bitcoin Core (bitcoincore.org) | editor | no article known | OK |  |
| 🟢 OPENS | CERN (home.cern) | editor | no article known | OK |  |
| 🟢 OPENS | Circle (circle.com) | editor | no article known | OK |  |
| 🟢 OPENS | Coinbase (coinbase.com) | editor | no article known | OK |  |
| 🟢 OPENS | D-Wave Quantum (dwavesys.com) | editor | no article known | OK |  |
| 🟢 OPENS | ENISA (enisa.europa.eu) | robot + editor | no article known | OK |  |
| 🟢 OPENS | European Securities and Markets Authority (esma.europa.eu) | editor | no article known | OK |  |
| 🟢 OPENS | FBI (fbi.gov) | robot + editor | no article known | OK |  |
| 🟢 OPENS | Google Quantum AI (quantumai.google) | editor | no article known | OK |  |
| 🟢 OPENS | Have I Been Pwned (haveibeenpwned.com) | robot | no article known | OK |  |
| 🟢 OPENS | IBM (Quantum, Research, Newsroom) (ibm.com) | editor | no article known | OK |  |
| 🟢 OPENS | Intel (intel.com) | robot + editor | no article known | OK |  |
| 🟢 OPENS | Max Planck Society (mpg.de) | editor | no article known | OK |  |
| 🟢 OPENS | Nature (nature.com) | editor | no article known | OK |  |
| 🟢 OPENS | PsiQuantum (psiquantum.com) | editor | no article known | OK |  |
| 🟢 OPENS | Quantinuum (quantinuum.com) | editor | no article known | OK |  |
| 🟢 OPENS | QuEra Computing (quera.com) | editor | no article known | OK |  |
| 🟢 OPENS | Rigetti Computing (rigetti.com) | editor | no article known | OK |  |
| 🟢 OPENS | Ripple (ripple.com) | editor | no article known | OK |  |
| 🟢 OPENS | Tether (tether.io) | editor | no article known | OK |  |
| 🟢 OPENS | TRAI (trai.gov.in) | robot + editor | no article known | OK |  |
| 🟢 OPENS | UK National Crime Agency (nationalcrimeagency.gov.uk) | robot + editor | no article known | OK |  |
| 🟢 OPENS | US Commodity Futures Trading Commission (cftc.gov) | editor | no article known | OK |  |
| 🟢 OPENS | US FAA (faa.gov) | robot + editor | no article known | OK |  |
| 🟢 OPENS | US Financial Crimes Enforcement Network (fincen.gov) | editor | no article known | OK |  |
| 🟢 OPENS | US National Institute of Standards and Technology (nist.gov) | editor | no article known | OK |  |
| 🟢 OPENS | US National Institutes of Health (nih.gov) | editor | no article known | OK |  |
| 🟢 OPENS | US National Science Foundation (nsf.gov) | editor | no article known | OK |  |
| 🟢 OPENS | US Secret Service (secretservice.gov) | robot + editor | no article known | OK |  |
| 🟢 OPENS | US Treasury (treasury.gov) | robot + editor | no article known | OK |  |
| ✅ OK | 9to5Google (9to5google.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | 9to5Mac (9to5mac.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Amazon (aboutamazon.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | AMD (amd.com) | robot + editor | OK (feed) | BLOCKED |  |
| ✅ OK | Anthropic (anthropic.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Apple (apple.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Ars Technica (arstechnica.com) | robot | OK (cited) | OK |  |
| ✅ OK | AWS (aws.amazon.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | BleepingComputer (bleepingcomputer.com) | robot | OK (feed) | BLOCKED |  |
| ✅ OK | CISA (cisa.gov) | robot + editor | OK (feed) | OK |  |
| ✅ OK | Cloudflare (blog.cloudflare.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Electrek (electrek.co) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Engadget (engadget.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | ESA (esa.int) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Ethereum Foundation (ethereum.org) | editor | OK (cited) | OK |  |
| ✅ OK | GitHub (github.blog) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Google (blog.google) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Google Cloud (status.cloud.google.com) | robot + editor | OK (feed) | OK |  |
| ✅ OK | Google DeepMind (deepmind.google) | editor | OK (cited) | OK |  |
| ✅ OK | IEEE Spectrum (spectrum.ieee.org) | robot + editor | OK (cited) | OK |  |
| ✅ OK | IonQ (ionq.com) | editor | OK (cited) | OK |  |
| ✅ OK | Krebs on Security (krebsonsecurity.com) | robot | OK (feed) | OK |  |
| ✅ OK | Meta (about.fb.com) | robot + editor | OK (cited) | BLOCKED |  |
| ✅ OK | Microsoft (microsoft.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | MIT Technology Review (technologyreview.com) | robot | OK (feed) | OK |  |
| ✅ OK | NASA (nasa.gov) | robot + editor | OK (cited) | OK |  |
| ✅ OK | NVIDIA (nvidia.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | OpenAI (openai.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | PlayStation (Sony) (playstation.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | SecurityWeek (securityweek.com) | robot | OK (feed) | OK |  |
| ✅ OK | Stock Analysis (stockanalysis.com) | editor | OK (cited) | OK |  |
| ✅ OK | Take-Two Interactive (take2games.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | TechCrunch (techcrunch.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | The Record (therecord.media) | robot | OK (feed) | THIN |  |
| ✅ OK | The Register (theregister.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | The Verge (theverge.com) | robot | OK (cited) | OK |  |
| ✅ OK | Tom's Hardware (tomshardware.com) | robot + editor | OK (cited) | OK |  |
| ✅ OK | UK ICO (ico.org.uk) | robot + editor | OK (cited) | THIN |  |
| ✅ OK | UK NCSC (ncsc.gov.uk) | robot + editor | OK (feed) | OK |  |
| ✅ OK | UK Research and Innovation (ukri.org) | editor | OK (cited) | OK |  |
| ✅ OK | US Department of Justice (justice.gov) | robot + editor | OK (cited) | OK |  |
| ✅ OK | US FCC (fcc.gov) | robot + editor | OK (cited) | BLOCKED |  |
| ✅ OK | US FTC (ftc.gov) | robot + editor | OK (feed) | OK |  |
| ✅ OK | US SEC (sec.gov) | robot + editor | OK (cited) | OK |  |
| ✅ OK | Wired (wired.com) | robot | OK (cited) | OK |  |
| ✅ OK | Xbox (Microsoft) (xbox.com) | robot + editor | OK (cited) | OK |  |
