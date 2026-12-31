# Credits & community

Acknowledgements, AI assistance and the community hall of fame.

[← README](../README.md)

---

## 🤖 Acknowledgements & AI Assistance

This project stands on the shoulders of the open-source networking community and modern development tools:
* **AI-Assisted Development:** Designed and built with the assistance of advanced AI coding tools (Google DeepMind / Antigravity Agentic AI) for rapid prototyping, architecture refinement, UI design, and bilingual localization, curated and maintained by **Enrico Flammini**.
* **[`343max/eero-client`](https://github.com/343max/eero-client):** The foundational pioneer library for reverse-engineering and exploring the private eero cloud REST API.
* **[Home Assistant Community](https://github.com/home-assistant/core):** For valuable historical insights into eero authentication flows, device tracker models, and API stability.
* **[AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) & [Pi-hole](https://github.com/pi-hole/pi-hole):** For inspiring clean local DNS resolution and client discovery patterns.

### 🏆 Community Hall of Fame & Special Thanks
A heartfelt thank you to the open-source contributors and community members whose testing, issue reports, and technical insights shaped this suite:
* **[@jpatchMC](https://github.com/jpatchMC):** Sync with several DNS servers and address cleanup (#17, #31), IPv6 addresses (#43, #57, #65), fully offline assets (#58), in-app logs (#59), custom DNS (#98), and gateway ports with several nodes (#182).
* **[@todddube](https://github.com/todddube):** Device cards and eero images (#107), maintenance screen (#139), public IP and double NAT (#140, #146), guest devices and widget (#155), eero settings, wiring and Thread (#157), Synology guide (#66, #141), Watchtower updates (#197), and full translations (#78, #79, #94, #97); also the Devices toolbar (#138), embedding with `FRAME_ANCESTORS` (#147), sign-in fixes (#75, #148), "NEW" badge clean-up (#76), and Echo toggle fixes (#149, #150).
* **[@Hatton920](https://github.com/Hatton920):** Network Health Score (#15), wired link speed (#14), offline node alerts (#34, #85), cleaner speed test history (#35), system theme (#86), settings on phones (#158), sign-in renewal (#198), and collapsible lists (#203).
* **[@carbones73](https://github.com/carbones73):** Security (6 advisories: cross-site requests, Wi-Fi passwords, API docs, session file permissions, DNS credentials, TLS checks), only real data with no invented values (#47, #48, #52, #56), 5 and 6 GHz bands told apart correctly (#50), main gateway (#49), and warnings when the eero cloud does not answer (#55).
* **[@markharrison](https://github.com/markharrison):** Amazon Echo devices that extend the network (#96, #135) and Home Assistant tracking through MQTT: offline state, last seen, new and removed devices (#92, #101, #103, #128).
* **[@stevehoek](https://github.com/stevehoek):** Switching between networks (#37), Daily Digest in English and without repeats (#38, #70), live signal quality (#110), embedding in other dashboards and maintenance screen (#116, #117), and the cause of the forced DNS problem (#153).
* **[@DannyFeliz](https://github.com/DannyFeliz):** Layout on phones and tablets (#46), frequency filters (#44), pages and filters kept in the address (#45), recently joined devices and NEW badge (#60), and sign-in window that works with 1Password (#142).
* **[@SecurityJon](https://github.com/SecurityJon):** Guest and home devices kept separate (#131), Pi-hole read-only passwords detected (#132), custom names in Top Bandwidth Hogs (#133), and hand-made Pi-hole records preserved (#134).
* **[@richlilly2004](https://github.com/richlilly2004):** Apprise notifications for Teams, Slack and 100+ services (#111), Pi-hole sync with special characters in names (#83), no alert flood at the first sign-in (#112), and Daily Digest time shown correctly (#113).
* **[@rvs007](https://github.com/rvs007):** Pushover notifications (#100), Unraid template (#120), swapped download and upload totals (#144), and Wi-Fi radio statistics proposal (#145).
* **[@WillFulmer](https://github.com/WillFulmer):** QR code for guest networks without a password (#63), clear delivery channels in the Daily Digest (#64), and database integrity checks (#74).
* **[@jonmacdonald](https://github.com/jonmacdonald):** Database lock errors (#62), main gateway behind a switch (#26), and easier updates on Synology (#121).
* **[@RowdyAtl](https://github.com/RowdyAtl):** Discovery of the inflated usage totals (#136) and correct 24-hour ranking in Top Bandwidth Hogs (#151).
* **[@Huyvux12](https://github.com/Huyvux12):** Traffic counters that no longer jump because of small eero corrections (#137).
* **[@mcaptur](https://github.com/mcaptur):** Speed tests above 2 Gbps no longer discarded (#154).
* **[@lnlyssg](https://github.com/lnlyssg):** eero settings, LED brightness and port forwards in one place (#152).
* **[@XprofQ](https://github.com/XprofQ):** Bufferbloat shown correctly (#71) and many language and layout fixes (#71, #84).
* **[@onefish2](https://github.com/onefish2):** Right address for hosts with several IPs and removal of old Pi-hole records (#72).
* **[@tekzer0](https://github.com/tekzer0):** Finding the network on every type of account (#69) and Home Assistant app request (#123).
* **[@mrtekkid](https://github.com/mrtekkid):** Much lower CPU use when old history is compacted (#73).
* **[@jimcampbell100](https://github.com/jimcampbell100):** Idea of managing several eero networks from one account (#22).
* **Bug Hunters & Testers:** Thanks to **@BaRaD5** (DNS queries #24, public IP #115, Proxmox #119), **@nextlevel2023** and **@davidpshaw** (Amazon sign-in #18, #93), **@le0-o0o** (IPv6 firewall and ntfy #90), **@phutmacher**, **@ncolon** and **@tef67** (main gateway in bridge mode #19, #105, #129), **@txrangersxx** (network not found #33), and u/djbills on Reddit (Docker tags).
